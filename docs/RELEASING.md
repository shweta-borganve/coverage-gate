# Releasing

Coverage Gate uses [semantic-release](https://github.com/semantic-release/semantic-release) to automate GitHub releases.

## Release process

1. Merge changes into `main`.
2. A push to `main` starts `.github/workflows/release.yml`.
3. `semantic-release` analyzes Conventional Commits and determines the next version.
4. It creates the version tag and publishes a GitHub Release with generated notes.
5. The workflow runs a local smoke test using `uses: ./`. This tests the repository checkout, not the published action.
6. The test verifies that the action reports coverage as `85.0`.
7. If the local smoke test succeeds, the workflow checks whether the floating `v1` tag needs updating and updates it to the latest `v1.x.y` release.

## Published-action verification

The workflow's `uses: ./` test does not verify the published `@v1` action.

To verify a published release, use a separate test workflow or consumer repository that references the published version, for example:

`shweta-borganve/coverage-gate@v1`

Check that the action runs successfully and produces the expected outputs. This verification runs independently and does not gate the `v1` tag update.

## Commit messages

Use Conventional Commits:

- `fix:` — patch release
- `feat:` — minor release
- Breaking changes — major release
- Documentation, tests, and maintenance changes normally do not trigger a release.

For breaking changes, include `BREAKING CHANGE:` in the commit message or use the appropriate Conventional Commit syntax.

## Recovery

- **Release failure:** Check the failed GitHub Actions step and fix the underlying issue. Correct the problem and push a suitable commit to `main` to retry the workflow. Check GitHub Releases and tags before retrying to avoid creating an unintended release.
- **Local release-workflow smoke-test failure:** The GitHub Release may already exist because publishing happens first. The failed local smoke test prevents subsequent steps, including the `v1` tag update. Investigate the failure, verify the published `v1.x.y` version separately, and update `v1` only after confirming the release is safe. Do not assume the release was rolled back.
- **Published-action smoke-test failure:** This separate verification failure does not skip or prevent the `v1` tag update. Investigate the failure and verify the published version separately. Do not assume the release was rolled back.
- **Hotfix:** Fix the issue, add or update tests, and merge a `fix:` commit into `main`. Check the resulting patch release and verify the published action before relying on it.

## GitHub configuration

The release workflow requires:

- `GITHUB_TOKEN` — provided by GitHub Actions with `contents: write`.
- `RELEASE_APP_CLIENT_ID` — repository or organization variable.
- `RELEASE_APP_PRIVATE_KEY` — repository or organization secret.

The GitHub App needs **Contents: read and write** access to the `coverage-gate` repository. Its token updates the floating `v1` tag.

## Version history

GitHub Releases are the source of truth for published versions and release notes. A separate `CHANGELOG.md` is not maintained.
