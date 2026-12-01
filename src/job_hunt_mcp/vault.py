from pathlib import Path
from typing import Any

import yaml

from job_hunt_mcp.models import Application


class NoteNotFoundError(Exception):
    """指定された会社のノートが見つからない"""

class OutsideVaultError(Exception):
    """許可された場所の外を読もうとしました"""

def parse_note(text: str) -> tuple[dict[str, Any], str]:
    """ノートをfrontmatterと本文に分ける"""
    if not text.startswith("---\n"):
        return {}, text
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return {}, text

    _, frontmatter, body = parts
    data = yaml.safe_load(frontmatter) or {}
    return data, body


class Vault:
    def __init__(self, root: Path) -> None:
        self.companies_dir = (root / "companies").resolve()

    def _note_path(self, name:str) -> Path:
        path = (self.companies_dir / f"{name}.md").resolve()
        if not path.is_relative_to(self.companies_dir):
            raise OutsideVaultError(name)
        return path

    def _load(self, path:Path) -> Application:
        data, _body = parse_note(path.read_text(encoding="utf-8"))
        return Application.model_validate(data)

    def get_application(self, name: str) -> Application:
        path = self._note_path(name)
        if not path.is_file():
            raise NoteNotFoundError(name)
        return self._load(path)

    def list_applications(self) -> list[Application]:
        return [self._load(path) for path in sorted(self.companies_dir.glob("*.md"))]
