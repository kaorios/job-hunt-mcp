import os
from datetime import date
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from job_hunt_mcp import queries
from job_hunt_mcp.models import Application
from job_hunt_mcp.vault import (
    DuplicateCompanyError,
    InvalidNoteError,
    MissingApplicationError,
    NoteNotFoundError,
    Vault,
    VaultNotFoundError,
)

mcp = MCPServer("job-hunt")


def get_vault() -> Vault:
    root = os.environ.get("JOB_HUNT_VAULT")
    if not root:
        raise ToolError("環境変数 JOB_HUNT_VAULTにObsidianのフォルダの場所を設定してください")
    try:
        return Vault(Path(root).expanduser())
    except VaultNotFoundError as e:
        raise ToolError(str(e)) from e


def load_applications() -> list[Application]:
    try:
        return get_vault().list_applications()
    except InvalidNoteError as e:
        raise ToolError(str(e)) from e
    except MissingApplicationError as e:
        raise ToolError(str(e)) from e


@mcp.tool()
def list_applications(include_closed: bool = False) -> list[Application]:
    """応募している会社の一覧を返す。include_closed=Trueのときは、辞退・お祈りの会社も含める"""
    try:
        apps = load_applications()
    except DuplicateCompanyError as e:
        raise ToolError(f"同じ会社名のノートが複数あります: {e}") from e
    if include_closed:
        return apps
    return [app for app in apps if not app.status.is_closed]


@mcp.tool()
def get_application(company: str) -> Application:
    """会社名を指定して、1社分の選考情報を返す"""
    try:
        return get_vault().find_application(company)
    except NoteNotFoundError as e:
        raise ToolError(f"「{company}」という会社のノートが見つかりません") from e
    except InvalidNoteError as e:
        raise ToolError(str(e)) from e


@mcp.tool()
def upcoming_deadlines(days: int = 7) -> list[Application]:
    """days日以内に「次にやること」の期日か来る選考を、期限の近い順に返す。期限切れのものも含む"""
    return queries.upcoming(list_applications(), today=date.today(), days=days)


@mcp.tool()
def stale_applications(days: int = 14) -> list[Application]:
    """days日以上更新されていない、進行中の選考を返す。"""
    return queries.stale(list_applications(), today=date.today(), days=days)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
