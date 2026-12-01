from datetime import date

from job_hunt_mcp.queries import stale, upcoming

from job_hunt_mcp.models import Application

TODAY = date(2026, 12, 1)

def make_app(company: str, **fields: object) -> Application:
    return Application.model_validate({
        "company": company,
        "job_url": "https://example.com/jobs/1",
        "status": "書類選考",
        **fields,
    })

def test_upcoming_includes_overdue_and_sorts_by_date() -> None:
    apps = [
            make_app("Later", next_action_on=date(2026, 12, 6)),
            make_app("Overdue", next_action_on=date(2026, 11, 29)),
            make_app("TooFar", next_action_on=date(2026, 12, 20)),
            make_app("NoDate"),
        ]
    result = upcoming(apps, today=TODAY, days=7)
    assert [a.company for a in result] == ["Overdue", "Later"]

def test_upcoming_excludes_closed() -> None:
    apps = [make_app("Closed", status="お祈り", next_action_on=TODAY)]
    assert upcoming(apps, today=TODAY, days=7) == []

def test_stale_finds_old_and_never_updated() -> None:
    apps = [
            make_app("Fresh", updated_on=date(2026, 11, 28)),
            make_app("Old", updated_on=date(2026, 11, 1)),
            make_app("Never"),
            make_app("ClosedOld", status="辞退", updated_on=date(2026, 10, 1)),
        ]
    result = stale(apps, today = TODAY, days=14)
    assert [a.company for a in result] == ["Old", "Never"]
