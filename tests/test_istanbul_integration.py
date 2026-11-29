import json

import pytest

from src.main import _parse_coverage_report
from src.parser import CoverageMetrics, parse_line_coverage


def test_main_detects_istanbul_json_report():
    result = _parse_coverage_report("tests/fixtures/sample_istanbul.json")

    assert isinstance(result, CoverageMetrics)
    assert result.total_coverage == pytest.approx(60.0)
    assert result.file_coverage == {
        "/project/src/app.js": pytest.approx(200 / 3),
        "/project/src/utils.js": pytest.approx(50.0),
    }


def test_parse_line_coverage_supports_istanbul_json(tmp_path):
    source_dir = tmp_path / "src"
    source_dir.mkdir()
    source_file = source_dir / "app.js"
    source_file.write_text(
        "const first = 1;\nconst second = 2;\n",
        encoding="utf-8",
    )

    report = {
        str(source_file): {
            "statementMap": {
                "0": {"start": {"line": 1, "column": 0}},
                "1": {"start": {"line": 2, "column": 0}},
            },
            "s": {"0": 3, "1": 0},
        }
    }

    coverage_file = tmp_path / "coverage-final.json"
    coverage_file.write_text(json.dumps(report), encoding="utf-8")

    result = parse_line_coverage(
        str(coverage_file),
        root_dir=tmp_path,
    )

    assert result == {
        "src/app.js": {
            1: True,
            2: False,
        }
    }


from src.istanbul_parser import (
    parse_istanbul_branch_counts,
    parse_istanbul_json,
)


def _write_istanbul_report(tmp_path, report, filename="istanbul.json"):
    coverage_file = tmp_path / filename
    coverage_file.write_text(json.dumps(report), encoding="utf-8")
    return str(coverage_file)


def test_istanbul_parser_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="Coverage file not found"):
        parse_istanbul_json(str(tmp_path / "missing.json"))


def test_istanbul_parser_rejects_empty_file(tmp_path):
    coverage_file = tmp_path / "empty.json"
    coverage_file.write_text("  ", encoding="utf-8")

    with pytest.raises(ValueError, match="Empty Istanbul"):
        parse_istanbul_json(str(coverage_file))


def test_istanbul_parser_rejects_malformed_json(tmp_path):
    coverage_file = tmp_path / "malformed.json"
    coverage_file.write_text("{invalid", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid Istanbul"):
        parse_istanbul_json(str(coverage_file))


@pytest.mark.parametrize("report", [{}, [], None, "invalid"])
def test_istanbul_parser_rejects_invalid_top_level_json(tmp_path, report):
    coverage_file = _write_istanbul_report(tmp_path, report)

    with pytest.raises(ValueError, match="expected a non-empty JSON object"):
        parse_istanbul_json(coverage_file)


@pytest.mark.parametrize("filename", ["", "   "])
def test_istanbul_parser_rejects_empty_filename(tmp_path, filename):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            filename: {
                "statementMap": {"0": {"start": {"line": 1}}},
                "s": {"0": 1},
            }
        },
    )

    with pytest.raises(ValueError, match="Invalid filename"):
        parse_istanbul_json(coverage_file)


def test_istanbul_parser_rejects_non_object_file_data(tmp_path):
    coverage_file = _write_istanbul_report(tmp_path, {"src/app.js": []})

    with pytest.raises(TypeError, match="Invalid Istanbul"):
        parse_istanbul_json(coverage_file)


@pytest.mark.parametrize("statement_map", [None, [], "invalid"])
def test_istanbul_parser_rejects_invalid_statement_map(tmp_path, statement_map):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {"src/app.js": {"statementMap": statement_map, "s": {"0": 1}}},
    )

    with pytest.raises(TypeError, match="statementMap"):
        parse_istanbul_json(coverage_file)


@pytest.mark.parametrize("statement_counts", [None, [], "invalid"])
def test_istanbul_parser_rejects_invalid_statement_counts(tmp_path, statement_counts):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "statementMap": {"0": {"start": {"line": 1}}},
                "s": statement_counts,
            }
        },
    )

    with pytest.raises(TypeError, match="statement counts"):
        parse_istanbul_json(coverage_file)


def test_istanbul_parser_rejects_empty_statement_map(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {"src/app.js": {"statementMap": {}, "s": {}}},
    )

    with pytest.raises(ValueError, match="Missing statement coverage data"):
        parse_istanbul_json(coverage_file)


def test_istanbul_parser_rejects_inconsistent_statement_ids(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "statementMap": {"0": {"start": {"line": 1}}},
                "s": {"1": 1},
            }
        },
    )

    with pytest.raises(ValueError, match="Inconsistent statement IDs"):
        parse_istanbul_json(coverage_file)


def test_istanbul_parser_rejects_invalid_statement_location(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {"src/app.js": {"statementMap": {"0": None}, "s": {"0": 1}}},
    )

    with pytest.raises(TypeError, match="Invalid statement location"):
        parse_istanbul_json(coverage_file)


@pytest.mark.parametrize("start", [None, [], "invalid"])
def test_istanbul_parser_rejects_invalid_statement_start(tmp_path, start):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "statementMap": {"0": {"start": start}},
                "s": {"0": 1},
            }
        },
    )

    with pytest.raises(TypeError, match="statement start location"):
        parse_istanbul_json(coverage_file)


@pytest.mark.parametrize("line", [True, False, "1", 0, -1])
def test_istanbul_parser_rejects_invalid_statement_line(tmp_path, line):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "statementMap": {"0": {"start": {"line": line}}},
                "s": {"0": 1},
            }
        },
    )

    with pytest.raises(ValueError, match="Invalid statement line number"):
        parse_istanbul_json(coverage_file)


@pytest.mark.parametrize("count", [True, False, "1", -1])
def test_istanbul_parser_rejects_invalid_statement_count(tmp_path, count):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "statementMap": {"0": {"start": {"line": 1}}},
                "s": {"0": count},
            }
        },
    )

    with pytest.raises(ValueError, match="Invalid statement execution count"):
        parse_istanbul_json(coverage_file)


def test_istanbul_parser_merges_statements_on_same_line(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "statementMap": {
                    "0": {"start": {"line": 1}},
                    "1": {"start": {"line": 1}},
                    "2": {"start": {"line": 2}},
                },
                "s": {"0": 0, "1": 1, "2": 0},
            }
        },
    )

    coverage, files = parse_istanbul_json(coverage_file)

    assert coverage == pytest.approx(50.0)
    assert files == {"src/app.js": {1: True, 2: False}}


def test_istanbul_branch_parser_returns_none_without_branch_data(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "statementMap": {"0": {"start": {"line": 1}}},
                "s": {"0": 1},
            }
        },
    )

    assert parse_istanbul_branch_counts(coverage_file) is None


def test_istanbul_branch_parser_rejects_empty_filename(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {"": {"branchMap": {}, "b": {}}},
    )

    with pytest.raises(ValueError, match="Invalid filename"):
        parse_istanbul_branch_counts(coverage_file)


def test_istanbul_branch_parser_rejects_non_object_file_data(tmp_path):
    coverage_file = _write_istanbul_report(tmp_path, {"src/app.js": []})

    with pytest.raises(TypeError, match="Invalid Istanbul"):
        parse_istanbul_branch_counts(coverage_file)


@pytest.mark.parametrize(
    "file_data",
    [
        {"branchMap": {}},
        {"b": {}},
        {"branchMap": [], "b": {}},
        {"branchMap": {}, "b": []},
    ],
)
def test_istanbul_branch_parser_rejects_invalid_branch_data(tmp_path, file_data):
    coverage_file = _write_istanbul_report(tmp_path, {"src/app.js": file_data})

    with pytest.raises(TypeError, match="branch coverage data"):
        parse_istanbul_branch_counts(coverage_file)


def test_istanbul_branch_parser_rejects_inconsistent_branch_ids(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {"src/app.js": {"branchMap": {"0": {}}, "b": {"1": [1]}}},
    )

    with pytest.raises(ValueError, match="Inconsistent branch IDs"):
        parse_istanbul_branch_counts(coverage_file)


def test_istanbul_branch_parser_returns_none_for_empty_branch_map(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {"src/app.js": {"branchMap": {}, "b": {}}},
    )

    assert parse_istanbul_branch_counts(coverage_file) is None


def test_istanbul_branch_parser_rejects_invalid_branch_metadata(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {"src/app.js": {"branchMap": {"0": None}, "b": {"0": [1]}}},
    )

    with pytest.raises(TypeError, match="Invalid branch metadata"):
        parse_istanbul_branch_counts(coverage_file)


@pytest.mark.parametrize("locations", [None, {}, "invalid"])
def test_istanbul_branch_parser_rejects_invalid_locations(tmp_path, locations):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "branchMap": {"0": {"locations": locations}},
                "b": {"0": [1]},
            }
        },
    )

    with pytest.raises(TypeError, match="branch locations"):
        parse_istanbul_branch_counts(coverage_file)


@pytest.mark.parametrize("counts", [None, {}, "invalid"])
def test_istanbul_branch_parser_rejects_invalid_counts_list(tmp_path, counts):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "branchMap": {"0": {"locations": [{}]}},
                "b": {"0": counts},
            }
        },
    )

    with pytest.raises(TypeError, match="branch execution counts"):
        parse_istanbul_branch_counts(coverage_file)


def test_istanbul_branch_parser_rejects_mismatched_path_counts(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "branchMap": {"0": {"locations": [{}, {}]}},
                "b": {"0": [1]},
            }
        },
    )

    with pytest.raises(ValueError, match="Inconsistent branch path counts"):
        parse_istanbul_branch_counts(coverage_file)


@pytest.mark.parametrize("count", [True, False, "1", -1])
def test_istanbul_branch_parser_rejects_invalid_branch_count(tmp_path, count):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "branchMap": {"0": {"locations": [{}]}},
                "b": {"0": [count]},
            }
        },
    )

    with pytest.raises(ValueError, match="Invalid branch execution count"):
        parse_istanbul_branch_counts(coverage_file)


def test_istanbul_branch_parser_counts_covered_and_uncovered_paths(tmp_path):
    coverage_file = _write_istanbul_report(
        tmp_path,
        {
            "src/app.js": {
                "branchMap": {
                    "0": {"locations": [{}, {}]},
                    "1": {"locations": [{}]},
                },
                "b": {"0": [1, 0], "1": [3]},
            }
        },
    )

    assert parse_istanbul_branch_counts(coverage_file) == (2, 3)
