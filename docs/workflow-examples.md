# GitHub Actions Workflow Examples

Examples for Python, Java, JavaScript/TypeScript, Go, and .NET using Coverage Gate.

The examples use current major versions of GitHub Actions. For production, pin actions to verified full commit SHAs instead of relying only on version tags.

## 1. Python — Cobertura XML

**Report:** `coverage.xml`

```yaml
name: Python Coverage

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read
  pull-requests: write

jobs:
  coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-python@v7
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install pytest pytest-cov
          if [ -f requirements.txt ]; then pip install -r requirements.txt; fi

      - name: Run tests and generate coverage
        run: pytest --cov --cov-report=xml:coverage.xml

      - name: Check coverage
        uses: shweta-borganve/coverage-gate@v1
        with:
          coverage-file: coverage.xml
          threshold: "80"
          github-token: ${{ secrets.GITHUB_TOKEN }}
```

## 2. Java — JaCoCo XML

**Report:** `target/site/jacoco/jacoco.xml`

Add the JaCoCo plugin inside `build/plugins` in `pom.xml`:

```xml
<plugin>
  <groupId>org.jacoco</groupId>
  <artifactId>jacoco-maven-plugin</artifactId>
  <version>0.8.12</version>
  <executions>
    <execution>
      <goals>
        <goal>prepare-agent</goal>
      </goals>
    </execution>
    <execution>
      <id>report</id>
      <phase>verify</phase>
      <goals>
        <goal>report</goal>
      </goals>
    </execution>
  </executions>
</plugin>
```

```yaml
name: Java Coverage

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read
  pull-requests: write

jobs:
  coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-java@v6
        with:
          distribution: temurin
          java-version: "17"
          cache: maven

      - name: Build, test, and generate report
        run: mvn -B verify

      - name: Check coverage
        uses: shweta-borganve/coverage-gate@v1
        with:
          coverage-file: target/site/jacoco/jacoco.xml
          threshold: "80"
          github-token: ${{ secrets.GITHUB_TOKEN }}
```

## 3. JavaScript / TypeScript — LCOV

**Report:** `coverage/lcov.info`

Configure Jest:

```javascript
module.exports = {
  collectCoverage: true,
  coverageReporters: ["text", "lcov"],
};
```

```yaml
name: JavaScript Coverage

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read
  pull-requests: write

jobs:
  coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-node@v7
        with:
          node-version: "20"
          cache: npm

      - name: Install dependencies
        run: npm ci

      - name: Run tests and generate coverage
        run: npx jest --coverage --coverageReporters=text --coverageReporters=lcov

      - name: Check coverage
        uses: shweta-borganve/coverage-gate@v1
        with:
          coverage-file: coverage/lcov.info
          threshold: "80"
          github-token: ${{ secrets.GITHUB_TOKEN }}
```

## 4. Go — Coverprofile

**Report:** `coverage.out`

```yaml
name: Go Coverage

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read
  pull-requests: write

jobs:
  coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-go@v7
        with:
          go-version: "1.23"

      - name: Run tests and generate coverage
        run: go test ./... -coverprofile=coverage.out

      - name: Check coverage
        uses: shweta-borganve/coverage-gate@v1
        with:
          coverage-file: coverage.out
          threshold: "80"
          github-token: ${{ secrets.GITHUB_TOKEN }}
```

## 5. .NET — OpenCover XML

**Report:** `TestResults/Coverage/coverage.opencover.xml`

Install Coverlet MSBuild:

```bash
dotnet add path/to/Your.Tests.csproj package coverlet.msbuild
```

Replace the example project path with your actual test project path.

```yaml
name: .NET Coverage

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read
  pull-requests: write

jobs:
  coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-dotnet@v6
        with:
          dotnet-version: "8.0.x"

      - name: Restore dependencies
        run: dotnet restore path/to/Your.Tests.csproj

      - name: Run tests and generate report
        run: |
          mkdir -p TestResults/Coverage
          dotnet test path/to/Your.Tests.csproj --no-restore \
            /p:CollectCoverage=true \
            /p:CoverletOutputFormat=opencover \
            /p:CoverletOutput=TestResults/Coverage/

      - name: Check coverage
        uses: shweta-borganve/coverage-gate@v1
        with:
          coverage-file: TestResults/Coverage/coverage.opencover.xml
          threshold: "80"
          github-token: ${{ secrets.GITHUB_TOKEN }}
```

## Security and Permissions

- Pin third-party GitHub Actions to verified full 40-character commit SHAs.
- Keep the release version in a comment for readability.
- Update pinned SHAs through reviewed dependency updates.

Example:

```yaml
- uses: actions/checkout@<FULL_COMMIT_SHA> # v7
```

Replace the placeholder with the verified SHA from the official action repository.

The examples use:

| Permission | Purpose |
|---|---|
| `contents: read` | Repository checkout |
| `pull-requests: write` | Pull request comments |

Remove `pull-requests: write` and `github-token` if PR comments are disabled.

## Notes

- Generate the coverage report before running Coverage Gate.
- Report paths are relative to the repository workspace.
- Thresholds apply to line coverage.
- Branch coverage is reported separately, not enforced.
- Changed-line coverage applies to pull requests.
- Docker does not support OpenCover XML or Istanbul / NYC JSON. Use the Composite Action for these formats.
- These are workflow templates. Adjust SDK versions, commands, and paths for your project.
- The JavaScript example uses Jest.
