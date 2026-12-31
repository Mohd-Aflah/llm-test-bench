# Changelog

The notable changes to this project. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

No release has been tagged yet, so the entries are grouped by the date of the commits. The version in `pyproject.toml` has been 1.0.0 since the first commit.

## [Unreleased]

### Added

- Tests for the statistics, every marking rule, suite files, the summary of a run, the comparison of two runs and the command line.
- `CHANGELOG.md`, `CONTRIBUTING.md` and `SECURITY.md`.

### Fixed

- The likely range could end a hair below 0% or above 100% because of rounding. A run that passed 0 of 40 tasks was printed as "likely -0% to 9%".
- `bench compare` wrote a chance of luck below 0.5% as "0% of the time". It now writes two digits, such as 0.098%, and "below 0.01%" for less.
- A suite with a case that had a missing or misspelt field stopped with a Python error. It now says which case is wrong and which fields a case has.

## 2026-12-31

### Changed

- The project has its own look and new pictures.

## 2026-12-30

### Added

- A research paper about the project, linked from the documentation.

### Changed

- The site was rebuilt as an evaluation tool with its documentation inside.
- The site is uploaded and published in separate jobs.
- The generated documentation pages are left out of the search for repeated code.

## 2026-12-29

### Added

- The test engine, the office tasks and the dashboard.
- The measured results, the README and the documentation.
- A link to the project's own address.

### Changed

- The measurements were saved twice, after the first run and after the tasks were corrected.

### Fixed

- Tasks that marked right answers wrong were corrected.
