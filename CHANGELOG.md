# Changelog

All notable changes to auto2john are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Community contribution, security, and conduct documentation.
- GitHub issue templates, pull request template, Dependabot, and CI matrix.
- HashVault ecosystem links and integration documentation.

## [0.1.0] - 2026-11-28

### Added

- Magic-byte and ZIP container detection for 57 converter profiles.
- Optional `python-magic` MIME fallback.
- Converter discovery from John run directories, PATH, explicit directories, and explicit
  tool paths.
- Safe atomic output writes with POSIX mode `0600`, symlink refusal, and overwrite
  protection.
- JSON output, dry-run mode, detection-only mode, profile listing, and tool availability
  reporting.
- Unit test suite with fake converter helpers.
