from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.core.exceptions import InvalidInput, NotFound
from app.core.text import reading_minutes, slugify
from app.db.mongo import Database
from app.repositories.articles import ArticleRepository, public_filter
from app.repositories.content import CategoryRepository
from app.schemas.article import (
    ArticleCreate,
    ArticleDetail,
    ArticleSummary,
    ArticleUpdate,
    CategoryOut,
    CategoryWithCount,
    Status,
)
from app.schemas.common import Page

Doc = dict[str, Any]


def parse_id(value: str) -> ObjectId:
    if not ObjectId.is_valid(value):
        raise NotFound("Not found")
    return ObjectId(value)


class ArticleService:
    def __init__(self, db: Database):
        self.articles = ArticleRepository(db)
        self.categories = CategoryRepository(db)

    # --- public ---

    async def list_public(
        self, page: int, page_size: int, q: str | None, category: str | None, tag: str | None
    ) -> Page[ArticleSummary]:
        docs, total = await self.articles.search(
            public_filter(datetime.now(UTC)),
            q=q,
            category=category,
            tag=tag,
            skip=(page - 1) * page_size,
            limit=page_size,
        )
        return Page(items=await self._summaries(docs), total=total, page=page, page_size=page_size)

    async def get_public(self, slug: str) -> ArticleDetail:
        return await self._detail(await self._public_doc(slug))

    async def related(self, slug: str) -> list[ArticleSummary]:
        doc = await self._public_doc(slug)
        return await self._summaries(await self.articles.related(doc, datetime.now(UTC), 2))

    async def list_categories(self) -> list[CategoryWithCount]:
        counts = await self.articles.count_by_category(datetime.now(UTC))
        return [
            CategoryWithCount(
                name=c["name"], slug=c["slug"], published_count=counts.get(c["slug"], 0)
            )
            for c in await self.categories.list()
        ]

    # --- admin ---

    async def list_all(
        self, page: int, page_size: int, q: str | None, status: Status | None
    ) -> Page[ArticleSummary]:
        docs, total = await self.articles.search(
            {"status": status} if status else {},
            q=q,
            skip=(page - 1) * page_size,
            limit=page_size,
            sort="created_at",
        )
        return Page(items=await self._summaries(docs), total=total, page=page, page_size=page_size)

    async def get(self, article_id: str) -> ArticleDetail:
        return await self._detail(await self._doc(article_id))

    async def create(self, data: ArticleCreate) -> ArticleDetail:
        await self._check_category(data.category)
        now = datetime.now(UTC)
        doc = {
            **data.model_dump(),
            "slug": await self._unique_slug(data.title),
            "status": "draft",
            "ever_published": False,
            "created_at": now,
            "updated_at": now,
        }
        try:
            return await self._detail(await self.articles.insert(doc))
        except DuplicateKeyError:
            raise InvalidInput("Another post just took this title. Please save again.") from None

    async def update(self, article_id: str, data: ArticleUpdate) -> ArticleDetail:
        doc = await self._doc(article_id)
        changes = data.model_dump(exclude_unset=True)
        if "category" in changes:
            await self._check_category(changes["category"])
        merged = {**doc, **changes}
        if doc["status"] == "published":
            self._check_publishable(merged)
            if not merged["published_at"]:
                raise InvalidInput("A published post needs a publish date.")
        # Once a post has been public, its URL stays the same even if the title changes.
        if merged["title"] != doc["title"] and not doc["ever_published"]:
            changes["slug"] = await self._unique_slug(merged["title"], doc["_id"])
        return await self._save(doc["_id"], changes)

    async def publish(self, article_id: str) -> ArticleDetail:
        doc = await self._doc(article_id)
        self._check_publishable(doc)
        return await self._save(
            doc["_id"],
            {
                "status": "published",
                "ever_published": True,
                "published_at": doc["published_at"] or datetime.now(UTC),
            },
        )

    async def unpublish(self, article_id: str) -> ArticleDetail:
        return await self._save(parse_id(article_id), {"status": "draft"})

    async def delete(self, article_id: str) -> None:
        if not await self.articles.delete(parse_id(article_id)):
            raise NotFound("Post not found")

    # --- helpers ---

    async def _save(self, article_id: ObjectId, changes: Doc) -> ArticleDetail:
        doc = await self.articles.update(article_id, {**changes, "updated_at": datetime.now(UTC)})
        if doc is None:
            raise NotFound("Post not found")
        return await self._detail(doc)

    async def _doc(self, article_id: str) -> Doc:
        doc = await self.articles.get(parse_id(article_id))
        if doc is None:
            raise NotFound("Post not found")
        return doc

    async def _public_doc(self, slug: str) -> Doc:
        doc = await self.articles.find_public(slug, datetime.now(UTC))
        if doc is None:
            raise NotFound("Post not found")
        return doc

    async def _check_category(self, slug: str | None) -> None:
        if slug and not await self.categories.exists(slug):
            raise InvalidInput("Unknown category.")

    @staticmethod
    def _check_publishable(doc: Doc) -> None:
        labels = {"description": "summary excerpt", "category": "category", "content": "body"}
        missing = [label for field, label in labels.items() if not doc[field]]
        if missing:
            raise InvalidInput(f"Before publishing, add: {', '.join(missing)}.")

    async def _unique_slug(self, title: str, exclude: ObjectId | None = None) -> str:
        base = slugify(title) or "post"
        slug, n = base, 2
        while await self.articles.slug_taken(slug, exclude):
            slug, n = f"{base}-{n}", n + 1
        return slug

    async def _category_map(self) -> dict[str, CategoryOut]:
        return {
            c["slug"]: CategoryOut(name=c["name"], slug=c["slug"])
            for c in await self.categories.list()
        }

    @staticmethod
    def _fields(doc: Doc, categories: dict[str, CategoryOut]) -> Doc:
        return {
            **doc,
            "id": str(doc["_id"]),
            "category": categories.get(doc["category"]),
            "reading_minutes": reading_minutes(doc["content"]),
        }

    async def _summaries(self, docs: list[Doc]) -> list[ArticleSummary]:
        categories = await self._category_map()
        return [ArticleSummary(**self._fields(doc, categories)) for doc in docs]

    async def _detail(self, doc: Doc) -> ArticleDetail:
        return ArticleDetail(**self._fields(doc, await self._category_map()))
