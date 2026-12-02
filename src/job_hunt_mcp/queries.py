from datetime import date, timedelta

from job_hunt_mcp.models import Application


def upcoming(apps: list[Application], today: date, days: int) -> list[Application]:
    """days日以内に「次にやること」の期日が来る、進行中の選考を期日順に返す"""
    limit = today + timedelta(days=days)
    targets = [
        app
        for app in apps
        if not app.status.is_closed
        and app.next_action_on is not None
        and app.next_action_on <= limit
    ]
    return sorted(targets, key=lambda app: app.next_action_on or date.max)


def stale(apps: list[Application], today: date, days: int) -> list[Application]:
    """days日以上更新されていない、進行中の選考を返す"""
    limit = today - timedelta(days=days)
    targets = [
        app
        for app in apps
        if not app.status.is_closed and (app.updated_on is None or app.updated_on <= limit)
    ]
    return targets
