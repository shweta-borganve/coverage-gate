import pytest

from src.parser import parse_line_coverage


@pytest.mark.parametrize(
    "line_entries",
    [
        (
            '<line number="1" hits="0"/>',
            '<line number="1" hits="1"/>',
        ),
        (
            '<line number="1" hits="1"/>',
            '<line number="1" hits="0"/>',
        ),
    ],
)
def test_parse_line_coverage_merges_duplicate_lines_independent_of_order(
    tmp_path,
    line_entries,
):
    coverage_file = tmp_path / "duplicate-lines.xml"
    coverage_file.write_text(
        '<coverage line-rate="1.0">'
        '<class filename="src/parser.py"><lines>'
        f"{line_entries[0]}{line_entries[1]}"
        "</lines></class></coverage>",
        encoding="utf-8",
    )

    result = parse_line_coverage(str(coverage_file))

    assert result == {
        "src/parser.py": {
            1: True,
        }
    }
