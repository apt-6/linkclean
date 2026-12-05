# Changelog

All notable changes are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-06

### Added

- `clean_url()` library function returning the cleaned URL and a change list.
- CLI with `--explain`, `--json`, `--check`, `--keep`, `--extra`,
  `--no-tracking` and `--no-secrets`.
- Removal of common tracking parameters (`utm_*`, `fbclid`, `gclid`, and more).
- Redaction of secret query values and `user:password@host` credentials.
- Stdin input, one URL per line.
