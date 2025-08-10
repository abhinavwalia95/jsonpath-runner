# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-08-10

### Added
- Initial release of JSONPath Runner
- Core workflow execution engine
- State implementations:
  - Task State for executing Python functions
  - Choice State for conditional branching
  - Wait State for delays
  - Pass State for data transformation
  - Succeed and Fail States
- JSONPath-based input/output processing
- Activity history logging:
  - JSON format execution history
  - Readable stdout logging
  - One file per execution
- AWS Step Functions compatibility:
  - State machine definition format
  - Path processing (InputPath, ResultPath, OutputPath)
  - Choice state conditions
- Comprehensive documentation:
  - Getting started guides
  - State type references
  - Developer guides
  - AWS-style documentation site

### Changed
- N/A (initial release)

### Deprecated
- N/A (initial release)

### Removed
- N/A (initial release)

### Fixed
- N/A (initial release)

### Security
- N/A (initial release)