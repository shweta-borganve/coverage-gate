import pytest

from src.parser import parse_line_coverage


def test_parse_line_coverage_rejects_malformed_cobertura_xml(tmp_path):
    coverage_file = tmp_path / "malformed.xml"
    coverage_file.write_text(
        "<coverage><class>",
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Invalid coverage XML file",
    ):
        parse_line_coverage(str(coverage_file))
