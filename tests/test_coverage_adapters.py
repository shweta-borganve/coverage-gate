import pytest

from src import jacoco_adapter, opencover_adapter
from src.parser import CoverageMetrics


@pytest.mark.parametrize(
    ("adapter", "xml_parser", "branch_parser", "function_name"),
    [
        (
            jacoco_adapter,
            "parse_jacoco_xml",
            "parse_jacoco_branch_counts",
            "parse_jacoco",
        ),
        (
            opencover_adapter,
            "parse_opencover_xml",
            "parse_opencover_branch_counts",
            "parse_opencover",
        ),
    ],
)
def test_adapter_returns_coverage_metrics_with_branch_counts(
    monkeypatch,
    adapter,
    xml_parser,
    branch_parser,
    function_name,
):
    monkeypatch.setattr(
        adapter,
        xml_parser,
        lambda file_path: (
            75.0,
            {
                "src/example.py": {1: True, 2: False},
                "src/empty.py": {},
            },
        ),
    )
    monkeypatch.setattr(
        adapter,
        branch_parser,
        lambda file_path: (3, 4),
    )

    result = getattr(adapter, function_name)("coverage.xml")

    assert isinstance(result, CoverageMetrics)
    assert result.total_coverage == 75.0
    assert result.file_coverage == {"src/example.py": 50.0}
    assert result.covered_branches == 3
    assert result.valid_branches == 4
    assert result.branch_coverage == 75.0


@pytest.mark.parametrize(
    ("adapter", "xml_parser", "branch_parser", "function_name"),
    [
        (
            jacoco_adapter,
            "parse_jacoco_xml",
            "parse_jacoco_branch_counts",
            "parse_jacoco",
        ),
        (
            opencover_adapter,
            "parse_opencover_xml",
            "parse_opencover_branch_counts",
            "parse_opencover",
        ),
    ],
)
def test_adapter_handles_missing_branch_counts(
    monkeypatch,
    adapter,
    xml_parser,
    branch_parser,
    function_name,
):
    monkeypatch.setattr(
        adapter,
        xml_parser,
        lambda file_path: (100.0, {"src/example.py": {1: True}}),
    )
    monkeypatch.setattr(
        adapter,
        branch_parser,
        lambda file_path: None,
    )

    result = getattr(adapter, function_name)("coverage.xml")

    assert result.total_coverage == 100.0
    assert result.file_coverage == {"src/example.py": 100.0}
    assert result.covered_branches is None
    assert result.valid_branches is None
    assert result.branch_coverage is None
