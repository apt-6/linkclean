<div align="center">
  <img src="assets/banner.svg" alt="linkclean — strip tracking and secrets from URLs" width="100%">
</div>

# linkclean

[![tests](https://github.com/apt-6/linkclean/actions/workflows/tests.yml/badge.svg)](https://github.com/apt-6/linkclean/actions/workflows/tests.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![runtime deps: 0](https://img.shields.io/badge/runtime%20deps-0-54e3a1)](pyproject.toml)
[![release](https://img.shields.io/github/v/release/apt-6/linkclean?color=d9a441)](https://github.com/apt-6/linkclean/releases)
[![in the browser](https://img.shields.io/badge/in--browser-linkclean-54e3a1)](https://apt-6.github.io/tools/#linkclean)

**Remove tracking parameters and redact secrets from a URL before you paste it anywhere.**

`linkclean` takes a link, strips campaign/tracking parameters, masks credentials
and sensitive query values, and prints a clean URL. It runs locally, has **zero
runtime dependencies**, and never fetches the URL.

> **No install?** Use linkclean in your browser:
> **[apt-6.github.io/tools/#linkclean](https://apt-6.github.io/tools/#linkclean)**

```text
$ linkclean "https://example.com/article?utm_source=news&fbclid=abc&q=privacy"
https://example.com/article?q=privacy
```

## Why

Links carry more than the page they point to: ad IDs, click IDs, session tokens,
reset codes and sometimes `user:password@`. `linkclean` gives you a safe version
to share without hand-editing query strings.

## Install

```bash
git clone https://github.com/apt-6/linkclean.git
cd linkclean
python3 -m pip install .
```

Or run from source:

```bash
PYTHONPATH=src python3 -m linkclean "https://example.com/?utm_source=x"
```

Requires Python 3.9+.

## Usage

```bash
linkclean "URL"                 # print the cleaned URL
linkclean "URL" --explain       # show what was removed/redacted
linkclean "URL" --json          # machine-readable result
linkclean "URL" --check         # exit 1 if anything would change
linkclean "URL" --keep ref      # never touch this parameter
linkclean "URL" --extra promo   # treat an extra parameter as tracking
linkclean "URL" --no-secrets    # only remove tracking parameters
linkclean "URL" --no-tracking   # only redact secrets
cat urls.txt | linkclean        # read one URL per line from stdin
```

### Examples

```text
$ linkclean "https://shop.example/item?utm_campaign=sale&gclid=123&color=red"
https://shop.example/item?color=red

$ linkclean "https://api.example/cb?code=abc123&state=xyz" --explain
https://api.example/cb?code=[REDACTED]&state=xyz
  - redacted code

$ linkclean "https://user:hunter2@example.com/private" 
https://user:[REDACTED]@example.com/private
```

## What it removes

**Tracking parameters** (default): `utm_*`, `fbclid`, `gclid`, `dclid`,
`gbraid`, `wbraid`, `msclkid`, `twclid`, `igshid`, `mc_cid`, `mc_eid`,
`_hsenc`, `_hsmi`, `yclid`, `mkt_tok`, `srsltid`, `spm`, `scm` and more.

**Secrets** (default): values of `token`, `access_token`, `api_key`, `apikey`,
`key`, `secret`, `client_secret`, `password`, `passwd`, `pwd`, `auth`,
`session`, `sessionid`, `sig`, `signature`, `jwt` and `code`, plus the password
in `user:password@host`.

Use `--keep NAME` for any parameter that must survive, and `--extra NAME` to add
your own tracking parameters.

## Safety notes

- `linkclean` does not visit the URL; it only rewrites text.
- Redaction is irreversible in the output.
- `--keep` wins over both tracking removal and secret redaction.
- Query strings are re-encoded, so equivalent encodings may look slightly
  different (`%20` vs `+`).

## Development

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests -v
```

## Security

See [SECURITY.md](SECURITY.md). Please do not open a public issue containing
real tokens or personal data.

## Related

Part of [apt-6](https://github.com/apt-6), local-first tools for people who handle
sensitive data:

| Project | Reach for it when |
| --- | --- |
| [masklog](https://github.com/apt-6/masklog) | the secret is in a whole log file, not a single URL |
| [phishlens](https://github.com/apt-6/phishlens) | you need to judge whether a URL is hostile, not just clean it |
| [tools](https://github.com/apt-6/tools) | you would rather not install anything |
| [atlas](https://github.com/apt-6/atlas) | you are looking for research resources |

If it saved you from pasting a token into a ticket: **[★ star apt-6/linkclean](https://github.com/apt-6/linkclean)**.

## License

[MIT](LICENSE)
