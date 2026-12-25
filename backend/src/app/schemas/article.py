from datetime import datetime
from typing import Annotated, Literal

from pydantic import AwareDatetime, Field, StringConstraints, field_validator

from app.schemas.common import Required, Schema

Status = Literal["draft", "published"]
Tag = Annotated[str, StringConstraints(min_length=1, max_length=40)]


class CategoryOut(Schema):
    name: str
    slug: str


class CategoryWithCount(CategoryOut):
    published_count: int


class ArticleCreate(Schema):
    title: Required
    description: str = Field(default="", max_length=400)
    content: str = Field(default="", max_length=200_000)
    category: str | None = None
    tags: list[Tag] = Field(default=[], max_length=12)
    published_at: AwareDatetime | None = None

    @field_validator("tags")
    @classmethod
    def unique_tags(cls, tags: list[str]) -> list[str]:
        return list({tag.lower(): tag for tag in reversed(tags)}.values())[::-1]


class ArticleUpdate(ArticleCreate):
    """Only the fields present in the request are changed."""

    title: Required = "unset"


class ArticleSummary(Schema):
    id: str
    slug: str
    title: str
    description: str
    category: CategoryOut | None
    tags: list[str]
    status: Status
    published_at: datetime | None
    updated_at: datetime
    reading_minutes: int


class ArticleDetail(ArticleSummary):
    content: str
