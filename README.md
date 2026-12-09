# Coverage Gate

A lightweight, local-first GitHub Action to check code coverage, enforce thresholds, and detect coverage regressions.

No dashboard, database, or external service required.

## Features

- Overall line coverage threshold enforcement.
- Changed-line coverage checks for pull requests.
- Component-specific coverage thresholds.
- Multiple coverage report support and merging.
- Duplicate source lines counted only once.
- Coverage regression detection against a baseline.
- Branch coverage reporting (not enforced).
- Pull request comments and GitHub Actions summaries.
- Coverage history using GitHub Actions artifacts.
- SVG coverage badge generation.
- Composite and Docker Action support.
- Workspace and symlink path safety checks.

## Supported Formats

| Format | Composite | Docker |
|---|---|---|
| Cobertura XML | Yes | Yes |
| JaCoCo XML | Yes | Yes |
| OpenCover XML | Yes | No |
| LCOV | Yes | Yes |
| coverage.py JSON | Yes | Yes |
| Go coverprofile | Yes | Yes |
| Istanbul / NYC JSON | Yes | No |

Multiple report paths can be provided as comma-separated values.

## Quick Start

```yaml
- name: Check coverage
  uses: shweta-borganve/coverage-gate@v1
  with:
    coverage-file: coverage.xml
    threshold: "80"
```

## Configuration

| Input | Default | Description |
|---|---|---|
| `coverage-file` | Required | Coverage report path(s) |
| `threshold` | `80` | Minimum overall coverage |
| `component-thresholds` | Empty | Per-file or directory thresholds |
| `changed-lines-threshold` | `0` | Minimum changed-line coverage |
| `warning-margin` | `5` | Coverage warning margin |
| `baseline-coverage` | Empty | Baseline for regression checks |
| `max-regression` | `5` | Maximum allowed regression |
| `github-token` | Empty | Token for PR comments |
| `enable-pr-comment` | `true` | Enable PR comments |
| `enable-coverage-trend` | `false` | Enable coverage history |
| `history-token` | Empty | Token for history retrieval; falls back to `github.token` |
| `enable-coverage-badge` | `false` | Generate SVG badge |
| `badge-output-path` | `coverage-badge.svg` | Badge output path |

### Outputs

- `coverage` – Overall coverage percentage.
- `threshold` – Configured threshold.
- `passed` – Overall check result.
- `changed-lines-coverage` – Changed-line coverage percentage.
- `changed-lines-passed` – `true`, `false`, or `skipped`.

## Permissions

```yaml
permissions:
  contents: read
  pull-requests: write # PR comments
  actions: read        # Coverage history
```

Only grant additional permissions when the corresponding feature is enabled.

## Runtime Support

| Component | Python |
|---|---|
| Composite Action | 3.11 |
| Docker Action (`docker/Dockerfile`) | 3.12 |
| Development / CI Docker image (root `Dockerfile`) | 3.15 |
| CI test matrix | 3.11, 3.12, 3.13 |

CI runs on GitHub-hosted Ubuntu 26.04 runners.

## Docker Action

```yaml
- name: Check coverage
  uses: shweta-borganve/coverage-gate/docker@v1
  with:
    coverage-file: coverage.xml
    threshold: "80"
```

Docker supports Cobertura, JaCoCo, LCOV, Go coverprofile, and coverage.py JSON. PR comments and coverage history are Composite Action features.

## Workflow Examples

Coverage Gate supports Python, Java, JavaScript/TypeScript, Go, and .NET workflows.

Generate the coverage report first, then pass its workspace-relative path to Coverage Gate.

See [Workflow Examples](docs/workflow-examples.md) for language-specific configurations.

**Security:** Examples should use current supported GitHub Actions versions. For production, pin third-party actions to verified full 40-character commit SHAs instead of relying only on version tags.

Example:

```yaml
- uses: actions/checkout@<FULL_COMMIT_SHA> # v7
```

## Releases

Releases are automated from `main` using **semantic-release** and Conventional Commits.

| Commit | Release |
|---|---|
| `fix:` | Patch |
| `feat:` | Minor |
| Breaking change | Major |

The release workflow:

1. Analyzes commits and determines the version.
2. Publishes the GitHub Release and generated notes.
3. Runs a post-release smoke test.
4. Updates the `v1` major tag using a GitHub App.

**GitHub App configuration:**
- Repository Contents permission: Read and write.
- `RELEASE_APP_CLIENT_ID` – Repository Actions variable.
- `RELEASE_APP_PRIVATE_KEY` – Repository Actions secret.
- Workflows permission is not required.

GitHub Releases are the official version history. A separate `CHANGELOG.md` is not maintained.

[View Releases](https://github.com/shweta-borganve/coverage-gate/releases)

## Development

```bash
pip install -r requirements-dev.txt
pytest -q
ruff check .
black --check .
isort --check-only src tests
```

Build the Docker Action:

```bash
docker build -f docker/Dockerfile -t coverage-gate:local .
```

## Community

- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Support](SUPPORT.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)

## Documentation

- [Compatibility](docs/compatibility.md)
- [Workflow Examples](docs/workflow-examples.md)
- [Docker Action](docker/README.md)
- [Release Guide](docs/RELEASING.md)
- [Roadmap](docs/ROADMAP.md)

## License

[MIT License](LICENSE)

**Repository:** https://github.com/shweta-borganve/coverage-gate
