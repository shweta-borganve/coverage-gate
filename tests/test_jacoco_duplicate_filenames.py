import pytest

from src.parser import parse_line_coverage


def test_parse_line_coverage_rejects_duplicate_normalized_jacoco_filenames(
    tmp_path,
):
    source_file = tmp_path / "src/com/example/Foo.java"
    source_file.parent.mkdir(parents=True)
    source_file.write_text("class Foo {}\n", encoding="utf-8")

    coverage_file = tmp_path / "jacoco.xml"
    coverage_file.write_text(
        """
        <report>
            <counter type="LINE" missed="1" covered="1"/>
            <package name="src/com/example">
                <sourcefile name="Foo.java">
                    <line nr="1" mi="0" ci="1"/>
                </sourcefile>
            </package>
            <package name="src/com/other/../example">
                <sourcefile name="Foo.java">
                    <line nr="1" mi="1" ci="0"/>
                </sourcefile>
            </package>
        </report>
        """,
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Duplicate normalized filename in JaCoCo report",
    ):
        parse_line_coverage(
            str(coverage_file),
            root_dir=tmp_path,
        )
