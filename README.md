# Coverage Gate

A lightweight, local-first GitHub Action for enforcing coverage, detecting regressions, and tracking coverage changes without external services.

## Features

- Overall, changed-line, and component coverage enforcement
- Multiple coverage report parsing and merging
- Coverage regression detection and branch coverage reporting
- PR comments and GitHub Actions summaries
- Coverage history and SVG badges
- Composite and Docker Actions
- Workspace and symlink safety checks

## Quick Start

```yaml
- name: Check coverage
  uses: shweta-borganve/coverage-gate@main
  with:
    coverage-file: coverage.xml
    threshold: '80'
    github-token: ${{ secrets.GITHUB_TOKEN }}
```

Use `@v1` after the major-version tag points to the latest release.

## Supported Formats

| Format | Composite | Docker |
|---|:---:|:---:|
| Cobertura XML | Yes | Yes |
| JaCoCo XML | Yes | Yes |
| OpenCover XML | Yes | No |
| LCOV | Yes | Yes |
| coverage.py JSON | Yes | Yes |
| Go coverprofile | Yes | Yes |
| Istanbul / NYC JSON | Yes | No |

Multiple reports can be comma-separated. Duplicate source lines are merged and counted once.

## Configuration

| Input | Default | Description |
|---|---|---|
| `coverage-file` | Required | Report path(s), comma-separated |
| `threshold` | `80` | Overall coverage threshold (%) |
| `component-thresholds` | Empty | JSON file/directory thresholds |
| `changed-lines-threshold` | `0` | Changed-line threshold (%) |
| `warning-margin` | `5` | Warning margin (percentage points) |
| `baseline-coverage` | Empty | Regression baseline (%) |
| `max-regression` | `5` | Maximum allowed regression |
| `github-token` | Empty | Token for PR comments |
| `enable-pr-comment` | `true` | Enable PR comments |
| `enable-coverage-trend` | `false` | Enable coverage history |
| `history-token` | `github.token` | History artifact token |
| `enable-coverage-badge` | `false` | Generate SVG badge |
| `badge-output-path` | `coverage-badge.svg` | Badge output path |

Example optional settings:

```yaml
component-thresholds: |
  {
    "src/api/": 90,
    "src/database/": 85
  }
changed-lines-threshold: '90'
baseline-coverage: '85'
max-regression: '5'
enable-coverage-trend: 'true'
enable-coverage-badge: 'true'
badge-output-path: coverage-badge.svg
```

Changed-line enforcement applies to pull requests. Branch coverage is reported separately and is not currently enforced.

## Outputs

| Output | Description |
|---|---|
| `coverage` | Overall coverage (%) |
| `threshold` | Configured threshold |
| `passed` | Overall check result |
| `changed-lines-coverage` | Changed-line coverage (%) |
| `changed-lines-passed` | Changed-line check result |

## Permissions

Grant permissions only for enabled features:

```yaml
permissions:
  contents: read
  pull-requests: write  # PR comments
  actions: read         # Coverage history
```

`github-token` is required for PR comments. `history-token` defaults to `github.token`.

## Release Setup

The release workflow uses a GitHub App to update the `v1` tag after a new `v1.x.x` release.

- Required App permission: **Contents — Read and write**
- **Workflows permission is not required.**
- Install the App on the `coverage-gate` repository.
- Add repository Actions secrets:
  - `RELEASE_APP_ID`
  - `RELEASE_APP_PRIVATE_KEY`

The App token is generated only when the `v1` tag needs updating. Keep the private key secret.

## Docker Action

```yaml
- name: Check coverage
  uses: shweta-borganve/coverage-gate/docker@main
  with:
    coverage-file: coverage.xml
    threshold: '80'
```

Requires Docker on the runner. Supports five coverage formats, multiple reports, and component thresholds. See [Docker documentation](docker/README.md).

## Development

```bash
pip install -r requirements-dev.txt
pytest -q
ruff check .
black --check .
isort --check-only src tests
```

## Documentation

- [Compatibility](docs/compatibility.md)
- [Docker Action](docker/README.md)
- [Workflow Examples](docs/workflow-examples.md)
- [Roadmap](docs/ROADMAP.md)

## License

[MIT](LICENSE) · [GitHub Repository](https://github.com/shweta-borganve/coverage-gate)
