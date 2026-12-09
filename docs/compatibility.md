# Coverage Gate Compatibility

## Supported Environments

| Environment | Support |
|---|---|
| Composite Action | Python 3.11 |
| Docker Action | Python 3.12 (`docker/Dockerfile`, `python:3.12-slim`) |
| Development and CI test Docker image | Python 3.15 (`Dockerfile`, `python:3.15-slim`) |
| CI test matrix | Python 3.11, 3.12, 3.13 |
| CI runner | GitHub-hosted Ubuntu 26.04 |

The Composite Action does not require Docker. The Docker Action requires Docker on the runner.

The root `Dockerfile` builds a development and CI test image. It is separate from the Docker Action image, which is built using `docker/Dockerfile`.

Both Actions are built and tested in CI.

## Supported Coverage Formats

| Format | File type | Composite | Docker |
|---|---|:---:|:---:|
| Cobertura | XML | Yes | Yes |
| JaCoCo | XML | Yes | Yes |
| OpenCover | XML | Yes | No |
| LCOV | Text | Yes | Yes |
| coverage.py | JSON | Yes | Yes |
| Go coverprofile | Text | Yes | Yes |
| Istanbul / NYC | JSON | Yes | No |

XML namespaces are supported when identifying supported XML report roots.

## Multiple Report Merging

- Supply multiple report paths as a comma-separated list.
- Each report is parsed using its supported format.
- Coverage data is merged before calculating overall coverage.
- Duplicate file and line entries are merged and counted once.
- A line is considered covered if any valid report marks it as covered.
- Changed-line coverage uses the merged line-coverage data.
- Report paths must point to valid supported reports.

## Coverage Metrics and Enforcement

### Overall and per-file coverage

- Coverage is calculated using covered and total executable lines.
- A positive hit count means a line is covered; zero hits means uncovered.
- Global thresholds and regression checks use line coverage.
- Duplicate entries for the same file and line are merged.

For example, 85 covered lines out of 100 executable lines represents 85% coverage.

### Component coverage

- Configure minimum coverage for repository-relative files or directories using `component-thresholds`.
- Each configured component is checked against its minimum percentage.
- Component paths must resolve within the repository workspace.

### Changed-line coverage

- Uses line-level coverage data and the relevant source-code diff.
- Source filenames are normalized to repository-relative paths when resolvable.
- Unresolvable paths are not guessed to be repository files.
- Enforcement applies to pull requests.
- If pull request comparison data is unavailable, the action reports the limitation rather than silently treating missing data as a pass.

### Branch coverage

- Reported separately when branch data is available.
- Does not replace overall line coverage.
- Is not currently enforced.

### Regression detection

- Uses the configured baseline coverage.
- The maximum allowed regression is configurable.
- Regression checks are separate from changed-line coverage.

## Missing and Invalid Reports

The action must report clear errors for:

- Missing report files.
- Malformed XML or JSON.
- Unsupported XML root elements.
- Invalid or incomplete report structures.
- Invalid line numbers, hit counts, or inconsistent coverage data.
- Empty or unsupported reports.

Invalid reports must never silently cause a coverage check to pass. Error messages should help identify the report or data that failed.

## Source Path Safety

- Per-file coverage uses filenames provided by the report.
- Changed-line analysis resolves source filenames against the repository workspace when possible.
- Cobertura source entries may help resolve filenames.
- LCOV, Go, JSON, JaCoCo, and OpenCover paths are normalized where supported by their parsers.
- Resolved repository files use repository-relative paths.
- Paths outside the working directory must not be treated as repository files.
- Unsafe paths and symlinks must not allow workspace escape.
- Path handling must be tested before its supported behavior is broadened.

## Compatibility and Testing

- Existing report-format behavior must remain compatible as features are added.
- Supported formats must have valid and invalid automated test fixtures.
- Parser tests should cover malformed input, duplicate lines, missing attributes, and invalid numeric values.
- Multiple-report merging must preserve correct coverage semantics.
- Changes must pass the test suite and applicable code-quality checks.
- New formats must define their input, metric semantics, validation, error handling, and tests before release.

## Future Extensions

Potential improvements include:

- Branch coverage enforcement.
- Additional report formats.
- Broader operating-system and execution-environment testing.

Each extension must define its supported input, metric semantics, validation behavior, error handling, and automated tests before release.
