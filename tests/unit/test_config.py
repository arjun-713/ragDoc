from pathlib import Path

import pytest

from ragdoctor.core.config import (
    build_audit_config,
    build_inspect_config,
    load_project_config,
)


def test_load_project_config_resolves_paths_relative_to_config_file() -> None:
    config = load_project_config(Path("tests/fixtures/ragdoctor.yml"))

    assert config.docs_path == Path("tests/fixtures/docs")
    assert config.questions_path == Path("tests/fixtures/questions.json")
    assert config.runs_path == Path("tests/fixtures/runs.json")
    assert config.chunk_size == 120
    assert config.chunk_overlap == 20


def test_load_project_config_allows_blank_optional_values(tmp_path) -> None:
    config_path = tmp_path / "ragdoctor.yml"
    config_path.write_text("# comment\n\noutput:\n", encoding="utf-8")

    config = load_project_config(config_path)

    assert config.output is None


def test_build_audit_config_uses_cli_values_over_config(tmp_path) -> None:
    config_path = tmp_path / "ragdoctor.yml"
    output_path = tmp_path / "report.json"
    config_path.write_text(
        "\n".join(
            [
                "docs_path: missing-docs",
                "questions_path: missing-questions.json",
                "chunk_size: 999",
                "chunk_overlap: 99",
                "output: report.json",
            ]
        ),
        encoding="utf-8",
    )

    config, output = build_audit_config(
        docs_path=Path("tests/fixtures/docs"),
        questions_path=Path("tests/fixtures/questions.json"),
        config_path=config_path,
        chunk_size=200,
        chunk_overlap=10,
    )

    assert config.docs_path == Path("tests/fixtures/docs")
    assert config.questions_path == Path("tests/fixtures/questions.json")
    assert config.runs_path is None
    assert config.chunk_size == 200
    assert config.chunk_overlap == 10
    assert output == output_path


def test_build_inspect_config_uses_config_docs_path() -> None:
    config, _ = build_inspect_config(
        docs_path=None,
        config_path=Path("tests/fixtures/ragdoctor.yml"),
    )

    assert config.docs_path == Path("tests/fixtures/docs")
    assert config.questions_path == Path("")
    assert config.chunk_size == 120
    assert config.chunk_overlap == 20


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("docs_path tests/fixtures/docs", "expected key: value"),
        (": tests/fixtures/docs", "missing key"),
    ],
)
def test_load_project_config_rejects_invalid_yaml_lines(
    tmp_path,
    content: str,
    message: str,
) -> None:
    config_path = tmp_path / "ragdoctor.yml"
    config_path.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError, match=message):
        load_project_config(config_path)


def test_build_audit_config_requires_docs_and_questions() -> None:
    with pytest.raises(ValueError, match="docs_path is required"):
        build_audit_config(docs_path=None, questions_path=None, config_path=None)

    with pytest.raises(ValueError, match="questions_path is required"):
        build_audit_config(
            docs_path=Path("tests/fixtures/docs"),
            questions_path=None,
            config_path=None,
        )


def test_build_config_validates_paths(tmp_path) -> None:
    file_path = tmp_path / "not-a-dir.txt"
    file_path.write_text("not a directory", encoding="utf-8")
    docs_path = tmp_path / "docs"
    docs_path.mkdir()

    with pytest.raises(ValueError, match="docs_path does not exist"):
        build_inspect_config(docs_path=tmp_path / "missing", config_path=None)

    with pytest.raises(ValueError, match="docs_path must be a directory"):
        build_inspect_config(docs_path=file_path, config_path=None)

    with pytest.raises(ValueError, match="questions_path does not exist"):
        build_audit_config(
            docs_path=docs_path,
            questions_path=tmp_path / "missing.json",
            config_path=None,
        )

    with pytest.raises(ValueError, match="questions_path must be a file"):
        build_audit_config(
            docs_path=docs_path,
            questions_path=docs_path,
            config_path=None,
        )

    with pytest.raises(ValueError, match="runs_path does not exist"):
        build_audit_config(
            docs_path=docs_path,
            questions_path=file_path,
            runs_path=tmp_path / "missing-runs.json",
            config_path=None,
        )

    with pytest.raises(ValueError, match="runs_path must be a file"):
        build_audit_config(
            docs_path=docs_path,
            questions_path=file_path,
            runs_path=docs_path,
            config_path=None,
        )
