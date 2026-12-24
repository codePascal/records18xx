# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [unreleased] - yyyy-mm-dd

### Added

### Changed

- The release workflow only prepares the draft, publishing it is a manual step.

### Removed

### Fixed

## [2.0.0] - 2026-12-24

### Added

- Transcripts of 1846 and 1882.
- More transcripts of 1817, 1830 and 1889.
- Index and checksum of the database with each release.
- Check of the database before a release, e.g., for misnamed or empty files.
- Workflows to run the tests and to publish a release.

### Changed

- The database is published via GitHub Releases.

### Removed

- `database.tar.gz` from the repository.

### Fixed

- `update_stats.py` works from any folder, with or without leading `./` in the
  tarball, and removes badges of games that are no longer in the database.
- Database structure in README.md.

## [1.0.0] - 2025-11-11

### Added

- First version of records18xx.



