from datetime import date, datetime
from typing import Literal

from pydantic import EmailStr, Field

from app.schemas.common import Schema


class LoginIn(Schema):
    email: EmailStr
    password: str = Field(min_length=1, max_length=200)


class UserOut(Schema):
    email: str
    display_name: str


class SessionOut(Schema):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserOut


Source = Literal["About Page", "Posts Archive", "Post Detail"]


class SubscribeIn(Schema):
    email: EmailStr
    source: Source


class Message(Schema):
    message: str


class SubscriberOut(Schema):
    id: str
    email: str
    source: str
    subscribed_at: datetime


class DashboardOut(Schema):
    published_posts: int
    published_this_month: int
    draft_posts: int
    projects: int
    first_project: str | None
    subscribers: int
    subscribers_this_month: int


class MediaOut(Schema):
    url: str


class ContributionDay(Schema):
    date: date
    count: int
    level: int


class Repository(Schema):
    name: str
    url: str
    description: str | None
    language: str | None


class GithubOut(Schema):
    username: str
    year: int
    total_this_year: int
    days: list[ContributionDay]
    repositories: list[Repository]
