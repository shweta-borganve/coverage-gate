from pathlib import Path

from src.parser import parse_lcov, parse_line_coverage

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "sample_lcov.info"


def test_parse_lcov_fixture_overall_and_file_coverage():
    metrics = parse_lcov(str(FIXTURE))

    assert metrics.total_coverage == 66.66666666666666
    assert metrics.file_coverage == {
        "src/calculator.py": 50.0,
        "src/validator.py": 100.0,
    }


def test_parse_lcov_fixture_line_coverage():
    result = parse_line_coverage(str(FIXTURE))

    assert result == {
        "src/calculator.py": {
            1: True,
            2: False,
            3: True,
            8: False,
        },
        "src/validator.py": {
            1: True,
            2: True,
        },
    }
