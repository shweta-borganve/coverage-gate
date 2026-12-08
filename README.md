# Coverage Gate

A lightweight, local-first GitHub Action to enforce code coverage, detect regressions, and track coverage changes without external services.

## Features

- Overall, changed-line, and component-specific coverage thresholds
- Multiple coverage report formats and report merging
- Coverage regression detection
- Branch coverage reporting
- Pull request comments and GitHub Actions summaries
- Coverage history tracking using GitHub Actions artifacts
- SVG coverage badge generation
- Composite and Docker Actions
- Workspace and symlink safety checks

## Quick Start

Add this step after generating your coverage report:

```yaml
- name: Check coverage
  uses: shweta-borganve/coverage-gate@v1
  with:
    coverage-file: coverage.xml
    threshold: "80"
```

The action checks whether overall line coverage meets the configured threshold.

To enable pull request comments, provide a GitHub token and grant `pull-requests: write` permission. See the Permissions section.

## Supported Coverage Formats

| Coverage format | Composite | Docker |
|---|:---:|:---:|
| Cobertura XML | Yes | Yes |
| JaCoCo XML | Yes | Yes |
| OpenCover XML | Yes | No |
| LCOV | Yes | Yes |
| coverage.py JSON | Yes | Yes |
| Go coverprofile | Yes | Yes |
| Istanbul / NYC JSON | Yes | No |

Multiple report paths can be provided as a comma-separated list. Duplicate source lines are merged and counted once.

## Configuration

| Input | Default | Purpose |
|---|---|---|
| `coverage-file` | Required | Coverage report path or comma-separated paths |
| `threshold` | `80` | Minimum overall line coverage (%) |
| `component-thresholds` | Empty | Per-file or directory thresholds (JSON) |
| `changed-lines-threshold` | `0` | Minimum changed-line coverage (%) |
| `warning-margin` | `5` | Warning margin in percentage points |
| `baseline-coverage` | Empty | Baseline coverage for regression checks (%) |
| `max-regression` | `5` | Maximum allowed regression in percentage points |
| `github-token` | Empty | GitHub token for pull request comments |
| `enable-pr-comment` | `true` | Enable or disable pull request comments |
| `enable-coverage-trend` | `false` | Enable coverage history tracking |
| `history-token` | Empty | Token for retrieving coverage history; falls back to `github.token` |
| `enable-coverage-badge` | `false` | Generate an SVG coverage badge |
| `badge-output-path` | `coverage-badge.svg` | Output path for the SVG badge |

### Enforcement Behaviour

- **Overall coverage:** Checks line coverage against the global threshold.
- **Component coverage:** Checks configured files and directories against their individual thresholds.
- **Changed-line coverage:** Checks coverage of changed lines in pull requests.
- **Branch coverage:** Reported separately when available; it is not currently enforced.
- **Regression detection:** Compares current coverage against the configured baseline and allowed regression.
- **Invalid reports:** Missing, malformed, or unsupported reports produce errors rather than silently passing.

## Outputs

| Output | Description |
|---|---|
| `coverage` | Overall coverage percentage |
| `threshold` | Configured overall threshold |
| `passed` | Whether all applicable configured coverage checks passed |
| `changed-lines-coverage` | Changed-line coverage percentage |
| `changed-lines-passed` | Result of changed-line coverage enforcement: true, false, or skipped |

## Permissions

Grant only the permissions needed by the enabled features.

```yaml
permissions:
  contents: read
  pull-requests: write  # Required for PR comments
  actions: read         # Required for retrieving coverage history
```

- `contents: read` is used for checking out repository code.
- `pull-requests: write` is required to create or update pull request comments.
- `actions: read` is required to retrieve previous coverage history artifacts.
- Supply `github-token` to enable pull request comments.
- `history-token` defaults to an empty input and falls back to `github.token` at runtime.

Basic coverage checking does not require the PR-comment or history-specific permissions.

## Runtime Support

| Environment | Version |
|---|---|
| Composite Action | Python 3.11 |
| Docker Action | Python 3.12 (`python:3.12-slim`) |
| CI test matrix | Python 3.11, 3.12, 3.13 |
| CI runner | GitHub-hosted Ubuntu 26.04 |

The Composite Action does not require Docker. The Docker Action requires Docker on the runner.

## Docker Action

Example:

```yaml
- name: Check coverage
  uses: shweta-borganve/coverage-gate/docker@v1
  with:
    coverage-file: coverage.xml
    threshold: "80"
```

The Docker Action supports:

- Cobertura XML, JaCoCo XML, LCOV, Go coverprofile, and coverage.py JSON.
- Multiple coverage reports.
- Component and changed-line thresholds.
- Regression checks.
- SVG coverage badges.

Pull request comments and coverage history tracking are available through the Composite Action, not the Docker Action.

See [Docker documentation](docker/README.md).

## Releases and Versioning

Releases are automated from the `main` branch using semantic-release and Conventional Commits.

| Commit type | Release |
|---|---|
| `fix:` | Patch release |
| `feat:` | Minor release |
| Breaking change | Major release |

The release workflow publishes GitHub releases and updates the `v1` major-version tag to the latest compatible v1 release.

Use `@v1` for the latest compatible v1 release or pin a specific version, such as `@v1.12.3`.

### GitHub App Setup

The release workflow uses a GitHub App to update the major-version tag.

Configure:

- Repository Contents permission: Read and write.
- Install the GitHub App on the repository.
- Add the `RELEASE_APP_CLIENT_ID` repository Actions variable.
- Add the `RELEASE_APP_PRIVATE_KEY` repository Actions secret.

Workflows permission is not required.

## Development

Install development dependencies and run the checks:

```bash
pip install -r requirements-dev.txt
pytest -q
ruff check .
black --check .
isort --check-only src tests
```

## Documentation

- [Compatibility](docs/compatibility.md)
- [Workflow Examples](docs/workflow-examples.md)
- [Docker Action](docker/README.md)
- [Roadmap](docs/ROADMAP.md)

## License

[MIT License](LICENSE)

[GitHub Repository](https://github.com/shweta-borganve/coverage-gate)
