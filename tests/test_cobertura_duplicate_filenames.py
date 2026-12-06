from pathlib import Path

from src.parser import parse_line_coverage

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "duplicate_filenames.xml"


def test_parse_line_coverage_merges_duplicate_cobertura_filenames():
    result = parse_line_coverage(
        str(FIXTURE),
        root_dir=Path(__file__).resolve().parents[1],
    )

    assert result == {
        "src/parser.py": {
            1: True,
            2: True,
            3: False,
            4: True,
            5: False,
        }
    }
