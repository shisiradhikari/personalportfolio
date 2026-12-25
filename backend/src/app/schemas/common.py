from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints


class Schema(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


# Restricting the scheme keeps "javascript:" links off the public page.
WebUrl = Annotated[str, StringConstraints(pattern=r"^https?://\S+$", max_length=500)]
ImageUrl = Annotated[str, StringConstraints(pattern=r"^(/media/|https?://)\S+$", max_length=500)]
Short = Annotated[str, StringConstraints(max_length=200)]
Required = Annotated[str, StringConstraints(min_length=1, max_length=200)]
Long = Annotated[str, StringConstraints(max_length=2000)]


class Page[T](BaseModel):
    items: list[T]
    total: int
    page: int
    page_size: int
