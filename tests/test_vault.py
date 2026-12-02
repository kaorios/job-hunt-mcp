from pathlib import Path

import pytest

from job_hunt_mcp.models import Status
from job_hunt_mcp.vault import (
    DuplicateCompanyError,
    InvalidNoteError,
    MissingApplicationError,
    NoteNotFoundError,
    OutsideVaultError,
    Vault,
    VaultNotFoundError,
)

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
    acme = tmp_path / "companies" / "acme"
    acme.mkdir(parents=True)
    (acme / "application.md").write_text(NOTE, encoding="utf-8")

    secret = tmp_path / "private" / "secret"
    secret.mkdir(parents=True)
    (secret / "application.md").write_text(NOTE, encoding="utf-8")
    return Vault(tmp_path)


def test_get_application_reads_frontmatter(vault: Vault) -> None:
    app = vault.get_application("Acme")
    assert app.company == "Acme"
    assert app.status is Status.SCREENING
    assert str(app.applied_on) == "2026-11-20"


def test_list_applications_returns_all_notes(vault: Vault) -> None:
    apps = vault.list_applications()
    assert [a.company for a in apps] == ["Acme"]


@pytest.mark.parametrize(
    "name",
    [
        "../private/secret",
        "/etc/passwd",
        "sub/../../private/secret",
    ],
)
def test_rejects_path_outside_companies(vault: Vault, name: str) -> None:
    with pytest.raises(OutsideVaultError):
        vault.get_application(name)


def test_missing_note_raises(vault: Vault) -> None:
    with pytest.raises(NoteNotFoundError):
        vault.get_application("Nope")


def test_list_applications_fails_on_invalid_note(vault: Vault, tmp_path: Path) -> None:
    broken_dir = tmp_path / "companies" / "broken"
    broken_dir.mkdir()
    broken = NOTE.replace("Acme", "Broken").replace("書類選考", "面談1")
    (broken_dir / "application.md").write_text(broken, encoding="utf-8")

    with pytest.raises(InvalidNoteError, match="broken"):
        vault.list_applications()


def test_find_application_by_company_ignores_case(vault: Vault) -> None:
    app = vault.find_application("acme")
    assert app.company == "Acme"


def test_find_application_missing_raises(vault: Vault) -> None:
    with pytest.raises(NoteNotFoundError):
        vault.find_application("Nope")


def test_missing_companies_dir_raises(tmp_path: Path) -> None:
    with pytest.raises(VaultNotFoundError, match="companies"):
        Vault(tmp_path)


def test_list_applications_fails_on_duplicate_company(vault: Vault, tmp_path: Path) -> None:
    duplicated_url = tmp_path / "companies" / "duplicated"
    duplicated_url.mkdir()
    (duplicated_url / "application.md").write_text(NOTE, encoding="utf-8")

    with pytest.raises(DuplicateCompanyError, match="acme"):
        vault.list_applications()


def test_folder_without_application_md_raises(vault: Vault, tmp_path: Path) -> None:
    (tmp_path / "companies" / "beta").mkdir()

    with pytest.raises(MissingApplicationError, match="beta"):
        vault.list_applications()


def test_hidden_folders_are_ignored(vault: Vault, tmp_path: Path) -> None:
    (tmp_path / "companies" / ".git").mkdir()

    assert [a.company for a in vault.list_applications()] == ["Acme"]
