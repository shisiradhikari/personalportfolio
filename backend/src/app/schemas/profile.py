from datetime import datetime

from pydantic import EmailStr, Field

from app.schemas.common import ImageUrl, Long, Required, Schema, Short, WebUrl


class Link(Schema):
    label: Required
    url: WebUrl


class Experience(Schema):
    title: Required
    duration: Short = ""
    summary: Long = ""


class Education(Schema):
    degree: Required
    institution: Short = ""
    status: Short = ""


class Project(Schema):
    title: Required
    role: Short = ""
    tech: list[Required] = Field(default=[], max_length=20)
    repo_url: WebUrl | None = None
    description: Long = ""
    image_url: ImageUrl | None = None
    image_caption: Short = ""


class SkillGroup(Schema):
    name: Required
    items: list[Required] = Field(default=[], max_length=40)


class ProfileIn(Schema):
    name: Required
    role: Short = ""
    affiliation: Short = ""
    summary: Long = ""
    portrait_url: ImageUrl | None = None
    phone: Short = ""
    email: EmailStr | None = None
    links: list[Link] = Field(default=[], max_length=20)
    experience: list[Experience] = Field(default=[], max_length=30)
    education: list[Education] = Field(default=[], max_length=30)
    projects_intro: Short = ""
    projects: list[Project] = Field(default=[], max_length=30)
    skills: list[SkillGroup] = Field(default=[], max_length=20)
    soft_skills: list[Required] = Field(default=[], max_length=20)


class ProfileOut(ProfileIn):
    updated_at: datetime
