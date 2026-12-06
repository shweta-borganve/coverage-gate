import pytest

from src.parser import parse_line_coverage


def test_parse_line_coverage_rejects_missing_xml_report(tmp_path):
    coverage_file = tmp_path / "missing.xml"

    with pytest.raises(
        FileNotFoundError,
        match="Coverage file not found",
    ):
        parse_line_coverage(str(coverage_file))
