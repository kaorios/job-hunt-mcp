from datetime import date
from enum import StrEnum

from pydantic import BaseModel, HttpUrl


class Status(StrEnum):
    RESEARCH = "調査"
    SCREENING = "書類選考"
    INTERVIEW_1 = "面接1"
    INTERVIEW_2 = "面接2"
    INTERVIEW_3_PLUS = "面接3"
    FINAL = "最終"
    OFFER = "内定"
    DECLINED = "辞退"
    REJECTED = "お祈り"

    @property
    def is_closed(self) -> bool:
        """選考が終わっている状態かどうか"""
        return self in {Status.DECLINED, Status.REJECTED}


class Application(BaseModel):
    status: Status
    company: str
    job_url: HttpUrl
    company_url: HttpUrl | None = None
    applied_on: date | None = None
    resume: str | None = None
    next_action: str | None = None
    next_action_on: date | None = None
    updated_on: date | None = None
