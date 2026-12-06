from src.parser import parse_line_coverage


def test_parse_line_coverage_preserves_missing_cobertura_source_path(tmp_path):
    coverage_file = tmp_path / "coverage.xml"
    coverage_file.write_text(
        '<coverage line-rate="1.0">'
        '<class filename="src/missing.py">'
        '<lines><line number="1" hits="1"/></lines>'
        "</class></coverage>",
        encoding="utf-8",
    )

    result = parse_line_coverage(
        str(coverage_file),
        root_dir=tmp_path,
    )

    assert result == {
        "src/missing.py": {
            1: True,
        }
    }
