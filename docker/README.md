# Coverage Gate — Docker Action

A Docker-based GitHub Action that checks code coverage, detects regressions, and enforces coverage thresholds.

## Requirements

- A GitHub Actions runner with Docker installed and a working Docker daemon.
- Coverage reports available inside the consumer repository workspace.
- Docker Action runtime: Python 3.12 (`python:3.12-slim`).

## Quick Start

Add this step after generating your coverage report:

```yaml
- name: Check coverage
  uses: shweta-borganve/coverage-gate/docker@v1
  with:
    coverage-file: coverage.xml
    threshold: "80"
```

## Supported Coverage Formats

| Format | Example report |
|---|---|
| Cobertura XML | `coverage.xml` |
| JaCoCo XML | `jacoco.xml` |
| LCOV | `coverage.info` |
| Go coverprofile | `coverage.out` |
| coverage.py JSON | `coverage.json` |

OpenCover XML and Istanbul / NYC JSON are supported by the Composite Action, not the Docker Action.

See [Compatibility](../docs/compatibility.md) for the complete format comparison.

## Multiple Reports

Provide comma-separated report paths:

```yaml
- name: Check combined coverage
  uses: shweta-borganve/coverage-gate/docker@v1
  with:
    coverage-file: "coverage.xml,coverage.info"
    threshold: "80"
```

Coverage data from the reports is merged before calculating coverage.

- Duplicate source lines are counted once.
- If any valid report marks a duplicate line as covered, that line is counted as covered.

## Inputs

| Input | Default | Description |
|---|---|---|
| `coverage-file` | Required | One or more comma-separated coverage report paths |
| `threshold` | `80` | Minimum overall line coverage percentage |
| `changed-lines-threshold` | `0` | Minimum changed-line coverage percentage |
| `component-thresholds` | Empty | JSON mapping repository-relative files or directories to minimum coverage percentages |
| `warning-margin` | `5` | Warning margin in percentage points |
| `baseline-coverage` | Empty | Baseline coverage for regression checks |
| `max-regression` | `5` | Maximum allowed coverage regression in percentage points |
| `enable-coverage-badge` | `false` | Generate an SVG coverage badge |
| `badge-output-path` | `coverage-badge.svg` | Badge output path relative to the workspace |

## Outputs

| Output | Description |
|---|---|
| `coverage` | Measured overall coverage percentage |
| `changed-lines-coverage` | Changed-line coverage percentage |
| `changed-lines-passed` | Changed-line check result |
| `passed` | Overall coverage check result |

## Configuration Examples

### Component Thresholds

Configure minimum coverage percentages for specific files or directories:

```yaml
- name: Check component coverage
  uses: shweta-borganve/coverage-gate/docker@v1
  with:
    coverage-file: coverage.xml
    threshold: "80"
    component-thresholds: |
      {
        "src/api/": 90,
        "src/database/": 85
      }
```

### Changed-Line Coverage

Set a minimum coverage percentage for changed lines:

```yaml
- name: Check changed-line coverage
  uses: shweta-borganve/coverage-gate/docker@v1
  with:
    coverage-file: coverage.xml
    threshold: "80"
    changed-lines-threshold: "90"
```

Changed-line enforcement applies to pull requests.

### Regression Detection

Compare current coverage against a configured baseline:

```yaml
- name: Check coverage regression
  uses: shweta-borganve/coverage-gate/docker@v1
  with:
    coverage-file: coverage.xml
    threshold: "80"
    baseline-coverage: "85"
    max-regression: "5"
```

### Coverage Badge

Generate an SVG coverage badge:

```yaml
- name: Generate coverage badge
  uses: shweta-borganve/coverage-gate/docker@v1
  with:
    coverage-file: coverage.xml
    enable-coverage-badge: "true"
    badge-output-path: coverage-badge.svg
```

The generated badge is written to the configured path in the repository workspace.

## Limitations

The Docker Action does not currently provide:

- Pull request coverage comments.
- Coverage history tracking through GitHub Actions artifacts.
- OpenCover XML support.
- Istanbul / NYC JSON support.

Use the Composite Action if you need these features.

The Docker Action supports overall, component, changed-line, and regression checks, along with SVG badge generation.

## Related Documentation

- [Main README](../README.md)
- [Compatibility](../docs/compatibility.md)
- [Workflow Examples](../docs/workflow-examples.md)
- [MIT License](../LICENSE)
