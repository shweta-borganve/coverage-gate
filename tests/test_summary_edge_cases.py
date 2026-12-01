from types import SimpleNamespace

import pytest

from src.changed_coverage import ChangedCoverageReport
from src.enforcer import EnforcementResult
from src.summary import generate_summary


def make_result(**overrides):
    values = {
        "passed": True,
        "warning": False,
        "regression": False,
        "coverage": 90.0,
        "threshold": 80.0,
        "baseline_coverage": 85.0,
        "regression_amount": 0.0,
        "message": "Coverage passed",
    }
    values.update(overrides)
    return EnforcementResult(**values)


def test_summary_reports_no_regression():
    summary = generate_summary(make_result())

    assert "**Regression:** No — within the allowed limit" in summary


@pytest.mark.parametrize(
    ("trend_data", "expected"),
    [
        (
            {
                "direction": "unavailable",
                "message": "History could not be loaded.",
            },
            "History could not be loaded.",
        ),
        (
            {
                "direction": "no-history",
                "history": [90.0],
            },
            "**Current coverage:** 90.0%",
        ),
        (
            {
                "direction": "improved",
                "previous_coverage": 85.0,
                "history": [85.0, 90.0],
                "change": 5.0,
                "records_count": 2,
            },
            "**Status:** Improved",
        ),
        (
            {
                "direction": "declined",
                "previous_coverage": 95.0,
                "history": [95.0, 90.0],
                "change": -5.0,
                "records_count": 2,
            },
            "**Status:** Declined",
        ),
        (
            {
                "direction": "unchanged",
                "previous_coverage": 90.0,
                "history": [90.0, 90.0],
                "change": 0.0,
                "records_count": 2,
            },
            "**Status:** Unchanged",
        ),
        (
            {
                "direction": "unexpected",
                "previous_coverage": 90.0,
                "history": [90.0, 90.0],
                "change": 0.0,
                "records_count": 2,
            },
            "**Status:** Unavailable",
        ),
    ],
)
def test_summary_reports_coverage_trend(trend_data, expected):
    summary = generate_summary(make_result(), trend_data=trend_data)

    assert "### Coverage Trend" in summary
    assert expected in summary


def test_summary_uses_default_trend_details():
    summary = generate_summary(
        make_result(),
        trend_data={"direction": "unavailable"},
    )

    assert "No details available." in summary


@pytest.mark.parametrize(
    ("coverage", "passed", "expected_coverage", "expected_status"),
    [
        (None, False, "Not available", "FAIL"),
        (75.0, False, "75.0%", "FAIL"),
        (95.0, True, "95.0%", "PASS"),
    ],
)
def test_summary_reports_component_coverage(
    coverage,
    passed,
    expected_coverage,
    expected_status,
):
    component = SimpleNamespace(
        component="src/api/",
        coverage=coverage,
        passed=passed,
        threshold=90.0,
        covered_lines=19,
        total_lines=20,
        message="Component coverage result",
    )

    summary = generate_summary(
        make_result(),
        component_results=[component],
    )

    assert "### Component Coverage" in summary
    assert expected_coverage in summary
    assert expected_status in summary
    assert "Component coverage result" in summary


def test_failed_component_changes_overall_summary_status():
    component = SimpleNamespace(
        component="src/api/",
        coverage=75.0,
        passed=False,
        threshold=90.0,
        covered_lines=15,
        total_lines=20,
        message="Component threshold not met",
    )

    summary = generate_summary(
        make_result(),
        component_results=[component],
    )

    assert "**Status:** FAIL" in summary


def test_summary_formats_special_characters_in_filenames():
    summary = generate_summary(
        make_result(),
        file_coverage={
            "src/a|b`c.py\nnext\rline": 80.0,
            "src\\folder\\file.py": 90.0,
        },
    )

    assert "src/a&#124;b\\`c.py&#10;next&#13;line" in summary
    assert "src\\\\folder\\\\file.py" in summary


def test_summary_reports_changed_coverage_without_percentage():
    changed_coverage = ChangedCoverageReport(
        available=True,
        files=[],
        message="No changed executable lines.",
        coverage_percentage=None,
        covered_changed_lines=0,
        total_changed_lines=0,
    )

    summary = generate_summary(
        make_result(),
        changed_coverage=changed_coverage,
    )

    assert "### Changed-Code Coverage" in summary
    assert "| No changed lines | 0 | 0 | 0 | None |" in summary
    assert "Aggregate changed-line coverage" not in summary


def test_summary_reports_changed_coverage_percentage_without_files():
    changed_coverage = ChangedCoverageReport(
        available=True,
        files=[],
        message="Changed-code coverage report generated.",
        coverage_percentage=75.0,
        covered_changed_lines=3,
        total_changed_lines=4,
    )

    summary = generate_summary(
        make_result(),
        changed_coverage=changed_coverage,
    )

    assert "**Aggregate changed-line coverage:** 75.0% (3/4 lines)" in summary
    assert "| No changed lines | 0 | 0 | 0 | None |" in summary
