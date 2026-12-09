# Releasing

Coverage Gate releases are automated through GitHub Actions and
[semantic-release](https://github.com/semantic-release/semantic-release).

## Release process

1. Merge changes into `main`.
2. A push to `main` starts `.github/workflows/release.yml`.
3. `semantic-release` analyzes commit messages and determines the next version.
4. It creates the version tag and publishes a GitHub Release with generated notes.
5. The workflow runs a smoke test against the released action.
6. If the floating `v1` tag does not already point to the latest `v1.x.y` release, the workflow updates it.

The smoke test runs after publishing. It checks the sample coverage report
and verifies that the action outputs `85.0`.

## Commit messages

Use Conventional Commits so semantic-release can determine the release type:

- `fix:` — patch release
- `feat:` — minor release
- Breaking changes — major release
- Documentation, tests, and maintenance changes normally do not trigger a release.

For breaking changes, include `BREAKING CHANGE:` in the commit message
or use the appropriate Conventional Commit syntax.

## GitHub configuration

The release workflow requires:

- `GITHUB_TOKEN` — provided by GitHub Actions with `contents: write`.
- `RELEASE_APP_CLIENT_ID` — repository or organization variable.
- `RELEASE_APP_PRIVATE_KEY` — repository or organization secret.

The GitHub App must have **Contents: read and write** access to the
`coverage-gate` repository. Its token is used to update the `v1` tag.

## Version history

GitHub Releases are the source of truth for published versions and release
notes. A separate `CHANGELOG.md` is not maintained.
