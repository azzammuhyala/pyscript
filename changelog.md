# Change Logs

## [1.17.0.dev1] - 27/12/2026

### Added
- Convert certain HTML5 tags into ANSI sequences in the `ansi` module.
- Implement detection for code pasted via the clipboard for terminals that do not support the bracketed paste mode
  protocol.
- Ignore the environment via `sys.flags.ignore_environment` (Python `sys`).
- _etc._

### Fixed
- Addition and improvement of type hints.
- UI changes in the terminal editor (using Unicode characters).
- Fixes to how the `NO_COLOR` flag is determined.
- Fixed several bugs.
- _etc._

## Removed
- `pys_sys.flags` (replaced with Python's `sys.flags`).
- The `tokenize.untokenize` function.
- _etc._