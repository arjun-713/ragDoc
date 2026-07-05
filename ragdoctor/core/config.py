from pathlib import Path
from typing import Any

from pydantic import BaseModel

from ragdoctor.core.models import AuditConfig


class ProjectConfig(BaseModel):
    docs_path: Path | None = None
    questions_path: Path | None = None
    runs_path: Path | None = None
    chunk_size: int | None = None
    chunk_overlap: int | None = None
    output: Path | None = None


def load_project_config(path: Path) -> ProjectConfig:
    raw_config = _parse_flat_yaml(path.read_text(encoding="utf-8"))
    config = ProjectConfig.model_validate(raw_config)
    return _resolve_paths(config, path.parent)


def build_audit_config(
    *,
    docs_path: Path | None,
    questions_path: Path | None,
    config_path: Path | None,
    runs_path: Path | None = None,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> tuple[AuditConfig, Path | None]:
    project_config = load_project_config(config_path) if config_path else ProjectConfig()
    resolved_docs_path = docs_path or project_config.docs_path
    resolved_questions_path = questions_path or project_config.questions_path
    resolved_runs_path = runs_path or project_config.runs_path

    if resolved_docs_path is None:
        raise ValueError("docs_path is required")
    if resolved_questions_path is None:
        raise ValueError("questions_path is required")
    _validate_docs_path(resolved_docs_path)
    _validate_questions_path(resolved_questions_path)
    if resolved_runs_path is not None:
        _validate_runs_path(resolved_runs_path)

    return (
        AuditConfig(
            docs_path=resolved_docs_path,
            questions_path=resolved_questions_path,
            runs_path=resolved_runs_path,
            chunk_size=chunk_size or project_config.chunk_size or 800,
            chunk_overlap=(
                chunk_overlap if chunk_overlap is not None else project_config.chunk_overlap or 100
            ),
        ),
        project_config.output,
    )


def build_inspect_config(
    *,
    docs_path: Path | None,
    config_path: Path | None,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> tuple[AuditConfig, Path | None]:
    project_config = load_project_config(config_path) if config_path else ProjectConfig()
    resolved_docs_path = docs_path or project_config.docs_path

    if resolved_docs_path is None:
        raise ValueError("docs_path is required")
    _validate_docs_path(resolved_docs_path)

    return (
        AuditConfig(
            docs_path=resolved_docs_path,
            questions_path=Path(""),
            chunk_size=chunk_size or project_config.chunk_size or 800,
            chunk_overlap=(
                chunk_overlap if chunk_overlap is not None else project_config.chunk_overlap or 100
            ),
        ),
        project_config.output,
    )


def _parse_flat_yaml(text: str) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"Invalid config line {line_number}: expected key: value")
        key, raw_value = line.split(":", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"Invalid config line {line_number}: missing key")
        values[key] = _parse_scalar(raw_value.strip())
    return values


def _parse_scalar(value: str) -> str | int | None:
    if value == "":
        return None
    unquoted = value.strip("\"'")
    if unquoted.isdigit():
        return int(unquoted)
    return unquoted


def _resolve_paths(config: ProjectConfig, base_path: Path) -> ProjectConfig:
    return ProjectConfig(
        docs_path=_resolve_optional_path(config.docs_path, base_path),
        questions_path=_resolve_optional_path(config.questions_path, base_path),
        runs_path=_resolve_optional_path(config.runs_path, base_path),
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        output=_resolve_optional_path(config.output, base_path),
    )


def _resolve_optional_path(path: Path | None, base_path: Path) -> Path | None:
    if path is None or path.is_absolute():
        return path
    return base_path / path


def _validate_docs_path(path: Path) -> None:
    if not path.exists():
        raise ValueError(f"docs_path does not exist: {path}")
    if not path.is_dir():
        raise ValueError(f"docs_path must be a directory: {path}")


def _validate_questions_path(path: Path) -> None:
    if not path.exists():
        raise ValueError(f"questions_path does not exist: {path}")
    if not path.is_file():
        raise ValueError(f"questions_path must be a file: {path}")


def _validate_runs_path(path: Path) -> None:
    if not path.exists():
        raise ValueError(f"runs_path does not exist: {path}")
    if not path.is_file():
        raise ValueError(f"runs_path must be a file: {path}")
