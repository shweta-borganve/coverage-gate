from pathlib import Path

from src.opencover_parser import (
    parse_opencover_branch_counts,
    parse_opencover_xml,
)

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "sample_opencover.xml"


def test_parse_realistic_opencover_fixture_line_coverage():
    total_coverage, file_lines = parse_opencover_xml(str(FIXTURE))

    assert total_coverage == 75.0
    assert file_lines == {
        "src/Calculator.cs": {
            10: True,
            11: False,
            12: True,
        },
        "src/Validator.cs": {
            20: True,
        },
    }


def test_parse_realistic_opencover_fixture_branch_coverage():
    assert parse_opencover_branch_counts(str(FIXTURE)) == (2, 3)
