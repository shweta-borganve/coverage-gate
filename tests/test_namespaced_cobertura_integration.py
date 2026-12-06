import pytest

from src.changed_coverage import generate_changed_coverage_report
from src.parser import parse_cobertura, parse_line_coverage


def test_namespaced_cobertura_supports_all_coverage_calculations(tmp_path):
    coverage_file = tmp_path / "namespaced-cobertura.xml"

    coverage_file.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
        <coverage xmlns="https://example.com/cobertura"
                  line-rate="0.60">
            <packages>
                <package name="src">
                    <classes>
                        <class filename="src/parser.py" line-rate="0.6667">
                            <lines>
                                <line number="10" hits="1"/>
                                <line number="11" hits="0"/>
                                <line number="12" hits="1"/>
                            </lines>
                        </class>
                        <class filename="src/main.py" line-rate="0.50">
                            <lines>
                                <line number="20" hits="1"/>
                                <line number="21" hits="0"/>
                            </lines>
                        </class>
                    </classes>
                </package>
            </packages>
        </coverage>
        """,
        encoding="utf-8",
    )

    # Check overall and per-file coverage.
    metrics = parse_cobertura(str(coverage_file))

    assert metrics.total_coverage == 60.0
    assert metrics.file_coverage == {
        "src/parser.py": pytest.approx(200 / 3),
        "src/main.py": 50.0,
    }

    # Parse the same namespaced report into line-level coverage.
    line_coverage = parse_line_coverage(str(coverage_file))

    assert line_coverage == {
        "src/parser.py": {
            10: True,
            11: False,
            12: True,
        },
        "src/main.py": {
            20: True,
            21: False,
        },
    }

    # Check changed-line coverage using lines from the same report.
    changed_report = generate_changed_coverage_report(
        {
            "src/parser.py": {10, 11},
            "src/main.py": {20},
        },
        line_coverage,
    )

    assert changed_report.available is True
    assert changed_report.total_changed_lines == 3
    assert changed_report.covered_changed_lines == 2
    assert changed_report.coverage_percentage == pytest.approx(200 / 3)
