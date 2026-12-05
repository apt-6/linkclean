"""Core URL cleaning logic.

Everything here is pure text processing. The URL is never fetched.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Sequence, Tuple
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

REDACTED = "[REDACTED]"

#: Query parameters used for advertising and analytics.
DEFAULT_TRACKING = frozenset(
    {
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "utm_id",
        "utm_name",
        "utm_cid",
        "utm_reader",
        "utm_brand",
        "utm_social",
        "utm_social-type",
        "fbclid",
        "gclid",
        "dclid",
        "gbraid",
        "wbraid",
        "gclsrc",
        "msclkid",
        "twclid",
        "igshid",
        "mc_cid",
        "mc_eid",
        "_hsenc",
        "_hsmi",
        "hsctatracking",
        "vero_id",
        "yclid",
        "_openstat",
        "mkt_tok",
        "trk",
        "trk_contact",
        "oly_anon_id",
        "oly_enc_id",
        "rb_clickid",
        "s_cid",
        "spm",
        "scm",
        "wickedid",
        "sc_cid",
        "cmpid",
        "campaignid",
        "adid",
        "ad_id",
        "clickid",
        "srsltid",
        "ds_rl",
    }
)

#: Query parameters whose values are treated as secrets.
DEFAULT_SECRET = frozenset(
    {
        "token",
        "access_token",
        "refresh_token",
        "id_token",
        "api_key",
        "apikey",
        "key",
        "secret",
        "client_secret",
        "password",
        "passwd",
        "pwd",
        "auth",
        "authorization",
        "session",
        "sessionid",
        "session_id",
        "sid",
        "sig",
        "signature",
        "jwt",
        "code",
        "sso",
        "ticket",
    }
)


@dataclass(frozen=True)
class Change:
    """A single modification, safe to log (never contains the secret value)."""

    kind: str
    name: str
    new: str = ""


@dataclass(frozen=True)
class Result:
    url: str
    changes: Tuple[Change, ...] = ()

    @property
    def changed(self) -> bool:
        return bool(self.changes)


def _redact_userinfo(netloc: str, changes: List[Change]) -> str:
    if "@" not in netloc:
        return netloc
    userinfo, host = netloc.rsplit("@", 1)
    if ":" not in userinfo:
        return netloc
    user, _password = userinfo.split(":", 1)
    changes.append(Change("userinfo", "password", REDACTED))
    return f"{user}:{REDACTED}@{host}"


def clean_url(
    url: str,
    *,
    remove_tracking: bool = True,
    redact_secrets: bool = True,
    keep: Sequence[str] = (),
    extra_tracking: Sequence[str] = (),
) -> Result:
    """Return a cleaned URL and the list of changes.

    ``keep`` entries always win: a kept parameter is neither removed nor redacted.
    """

    parts = urlsplit(url)
    changes: List[Change] = []
    netloc = _redact_userinfo(parts.netloc, changes)

    keep_set = {name.lower() for name in keep}
    tracking = DEFAULT_TRACKING | {name.lower() for name in extra_tracking}

    params: List[Tuple[str, str]] = []
    for name, value in parse_qsl(parts.query, keep_blank_values=True):
        lower = name.lower()
        if lower in keep_set:
            params.append((name, value))
        elif remove_tracking and lower in tracking:
            changes.append(Change("tracking", name))
        elif redact_secrets and lower in DEFAULT_SECRET and value:
            changes.append(Change("secret", name, REDACTED))
            params.append((name, REDACTED))
        else:
            params.append((name, value))

    query = urlencode(params, safe="[]") if params else ""
    cleaned = urlunsplit((parts.scheme, netloc, parts.path, query, parts.fragment))
    return Result(cleaned, tuple(changes))
