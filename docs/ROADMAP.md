# Coverage Gate Roadmap

## Goal

Build a free, local-first, fork-safe GitHub Action that checks code coverage without requiring an external service.

Keep the implementation lightweight, maintain backward compatibility, and make every improvement independently useful and testable.

## Principles

- Preserve existing inputs and behavior unless a change is documented.
- Keep GitHub permissions minimal.
- Treat pull requests from forks as untrusted.
- Prefer explicit configuration over ambiguous auto-detection.
- Measure coverage thresholds and regressions in percentage points.
- Keep documentation, tests, and supported behavior consistent.

## Current Capabilities

The following features are implemented:

- Overall line coverage thresholds.
- Component-specific coverage thresholds.
- Changed-line coverage enforcement for pull requests (when changed-line data is available).
- Coverage regression detection using a configured baseline.
- Multiple coverage report formats and report merging.
- Branch coverage reporting without branch enforcement.
- GitHub Actions job summaries.
- Optional pull request coverage comments.
- Optional coverage history tracking using GitHub Actions artifacts.
- SVG coverage badge generation.
- Composite and Docker Actions.
- Workspace and symlink safety checks.

Supported report formats:

- Cobertura XML
- JaCoCo XML
- OpenCover XML
- LCOV
- coverage.py JSON
- Go coverprofile
- Istanbul / NYC JSON

The Docker Action supports a smaller subset of these formats. See [Compatibility](compatibility.md).

## Future Improvements

### 1. Fork-safe reporting

- Run the coverage gate with read-only permissions in `pull_request` workflows.
- Upload a small, validated coverage result artifact.
- Use a separate privileged `workflow_run` reporter when a pull request comment is required.
- Never check out or execute fork code in the privileged reporter.
- Validate the workflow run, pull request, commit SHA, and artifact schema.

**Completion criteria:**
- Fork pull requests work without repository secrets.
- Invalid or mismatched artifacts are rejected.
- Repeated runs update a single pull request comment.
- Example workflows use minimal permissions.

### 2. Trusted coverage baselines

- Define reliable baseline storage and retrieval.
- Decide how baselines are associated with branches and commits.
- Define retention and missing-baseline behavior.
- Restrict who can update trusted baselines.
- Keep manual `baseline-coverage` configuration supported.

Do not use GitHub Actions cache as permanent coverage history storage.

### 3. Security hardening

- Review dependencies and container base images.
- Evaluate running the Docker Action as a non-root user.
- Continue testing path and symlink protections.
- Review GitHub workflow permissions.
- Document security assumptions and limitations accurately.

### 4. Broader compatibility testing

- Expand operating-system and runner compatibility testing.
- Test supported report formats against real-world repositories.
- Keep valid and invalid parser fixtures.
- Test Composite and Docker behavior independently.

### 5. Opt-in report discovery

- Consider supporting `coverage-file: auto`.
- Proceed only when exactly one supported report is found.
- Fail clearly when no report or multiple reports are found.
- Keep explicit report paths supported and preferred.

**Completion criteria:**
- Tests cover zero, one, and multiple matching reports.
- Explicit paths override automatic discovery.

## Out of Scope

- Guessing between multiple coverage reports.
- Claiming zero-day or cryptographic isolation without a defined threat model.
- Complexity or churn-weighted risk scores before existing coverage reporting demonstrates a clear need.
- Adding external services, databases, or dashboards without a strong project requirement.

## Contributing

Contributions should preserve backward compatibility, include automated tests, update relevant documentation, and pass the project's CI and code-quality checks.
