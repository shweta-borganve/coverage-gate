import json

import pytest

from src.parser import (
    CoverageMetrics,
    _parse_json_line_data,
    parse_cobertura,
    parse_coverage_json,
    parse_lcov,
)


def test_branch_coverage_returns_none_when_no_valid_branches():
    metrics = CoverageMetrics(
        total_coverage=80.0,
        covered_branches=0,
        valid_branches=0,
    )

    assert metrics.branch_coverage is None


def test_parse_lcov_rejects_summary_before_detailed_record(tmp_path):
    coverage_file = tmp_path / "coverage.info"
    coverage_file.write_text(
        """TN:summary
SF:src/main.py
LF:2
LH:1
end_of_record
TN:detailed
SF:src/main.py
DA:1,1
DA:2,0
LF:2
LH:1
end_of_record
""",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Ambiguous LCOV records"):
        parse_lcov(coverage_file)


def test_parse_lcov_rejects_incorrect_detailed_hit_count(tmp_path):
    coverage_file = tmp_path / "coverage.info"
    coverage_file.write_text(
        """SF:src/main.py
DA:1,1
DA:2,0
LF:2
LH:0
end_of_record
""",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid line coverage counts"):
        parse_lcov(coverage_file)


@pytest.mark.parametrize(
    "file_data",
    [
        [],
        "invalid",
        None,
    ],
)
def test_parse_coverage_json_rejects_invalid_file_data(tmp_path, file_data):
    coverage_file = tmp_path / "coverage.json"
    coverage_file.write_text(
        json.dumps(
            {
                "totals": {"covered_lines": 1, "num_statements": 1},
                "files": {"src/main.py": file_data},
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(TypeError, match="invalid file data"):
        parse_coverage_json(str(coverage_file))


@pytest.mark.parametrize(
    ("executed_lines", "missing_lines"),
    [
        (None, []),
        ([], None),
        ("1", []),
        ([], "2"),
    ],
)
def test_parse_coverage_json_rejects_non_list_line_data(
    tmp_path,
    executed_lines,
    missing_lines,
):
    coverage_file = tmp_path / "coverage.json"
    coverage_file.write_text(
        json.dumps(
            {
                "totals": {"covered_lines": 1, "num_statements": 1},
                "files": {
                    "src/main.py": {
                        "executed_lines": executed_lines,
                        "missing_lines": missing_lines,
                        "summary": {"covered_lines": 1, "num_statements": 1},
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(TypeError, match="missing line data"):
        parse_coverage_json(str(coverage_file))


def test_parse_coverage_json_rejects_file_coverage_above_statement_count(
    tmp_path,
):
    coverage_file = tmp_path / "coverage.json"
    coverage_file.write_text(
        json.dumps(
            {
                "totals": {"covered_lines": 1, "num_statements": 1},
                "files": {
                    "src/main.py": {
                        "executed_lines": [1],
                        "missing_lines": [],
                        "summary": {"covered_lines": 2, "num_statements": 1},
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid line coverage counts"):
        parse_coverage_json(str(coverage_file))


def test_parse_json_line_data_rejects_report_without_any_line_data():
    report = {
        "files": {
            "src/main.py": {
                "executed_lines": [],
                "missing_lines": [],
                "summary": {"covered_lines": 0, "num_statements": 0},
            }
        }
    }

    with pytest.raises(ValueError, match="Missing line coverage data"):
        _parse_json_line_data(report)


def test_parse_cobertura_skips_invalid_line_entries(tmp_path):
    coverage_file = tmp_path / "coverage.xml"
    coverage_file.write_text(
        """<coverage line-rate="0.5">
  <packages>
    <package>
      <classes>
        <class filename="src/main.py">
          <lines>
            <line hits="1"/>
            <line number="2"/>
            <line number="invalid" hits="1"/>
            <line number="3" hits="invalid"/>
            <line number="0" hits="1"/>
            <line number="4" hits="-1"/>
            <line number="5" hits="1"/>
          </lines>
        </class>
        <class>
          <lines>
            <line number="1" hits="1"/>
          </lines>
        </class>
      </classes>
    </package>
  </packages>
</coverage>
""",
        encoding="utf-8",
    )

    metrics = parse_cobertura(str(coverage_file))

    assert metrics.file_coverage == {"src/main.py": 100.0}
