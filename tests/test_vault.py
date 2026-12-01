from pathlib import Path

import pytest

from job_hunt_mcp.models import Status
from job_hunt_mcp.vault import NoteNotFoundError, OutsideVaultError, Vault

NOTE = """---
company: Acme
job_url: https://acme.example/jobs/123
status: 書類選考
applied_on: 2026-11-20
---

## メモ
本文
"""


@pytest.fixture
def vault(tmp_path: Path) -> Vault:
    companies = tmp_path / "companies"
    companies.mkdir()
    (companies / "Acme.md").write_text(NOTE, encoding="utf-8")
    private = tmp_path / "private"
    private.mkdir()
    (private / "secret.md").write_text("秘密", encoding="utf-8")
    return Vault(tmp_path)


def test_get_application_reads_frontmatter(vault: Vault) -> None:
    app = vault.get_application("Acme")
    assert app.company == "Acme"
    assert app.status is Status.SCREENING
    assert str(app.applied_on) == "2026-11-20"


def test_list_applications_returns_all_notes(vault: Vault) -> None:
    apps = vault.list_applications()
    assert [a.company for a in apps] == ["Acme"]


def test_rejects_path_outside_companies(vault: Vault) -> None:
    with pytest.raises(OutsideVaultError):
        vault.get_application("../private/secret")


def test_missing_note_raises(vault: Vault) -> None:
    with pytest.raises(NoteNotFoundError):
        vault.get_application("Nope")
