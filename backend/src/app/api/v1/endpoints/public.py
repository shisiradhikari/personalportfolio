from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request

from app.core.exceptions import NotFound
from app.core.rate_limit import subscribe_limit
from app.dependencies.common import Articles, Db, PageNumber, PageSize, SearchText
from app.repositories.content import ProfileRepository, SubscriptionRepository
from app.schemas.article import ArticleDetail, ArticleSummary, CategoryWithCount
from app.schemas.common import Page
from app.schemas.misc import GithubOut, Message, SubscribeIn
from app.schemas.profile import ProfileOut

router = APIRouter(tags=["public"])


@router.get("/health")
async def health(db: Db) -> Message:
    await db.command("ping")
    return Message(message="ok")


@router.get("/profile")
async def get_profile(db: Db) -> ProfileOut:
    profile = await ProfileRepository(db).get()
    if profile is None:
        raise NotFound("Profile not set up yet")
    return ProfileOut(**profile)


@router.get("/github")
async def github_activity(request: Request) -> GithubOut | None:
    return await request.app.state.github.activity()


@router.get("/categories")
async def list_categories(articles: Articles) -> list[CategoryWithCount]:
    return await articles.list_categories()


@router.get("/articles")
async def list_articles(
    articles: Articles,
    page: PageNumber = 1,
    page_size: PageSize = 10,
    q: SearchText = None,
    category: SearchText = None,
    tag: SearchText = None,
) -> Page[ArticleSummary]:
    return await articles.list_public(page, page_size, q, category, tag)


@router.get("/articles/{slug}")
async def get_article(slug: str, articles: Articles) -> ArticleDetail:
    return await articles.get_public(slug)


@router.get("/articles/{slug}/related")
async def related_articles(slug: str, articles: Articles) -> list[ArticleSummary]:
    return await articles.related(slug)


@router.post("/newsletter/subscriptions", dependencies=[Depends(subscribe_limit)])
async def subscribe(data: SubscribeIn, db: Db) -> Message:
    await SubscriptionRepository(db).add(data.email.lower(), data.source, datetime.now(UTC))
    # Same answer for new and existing emails, so the form cannot be used to look people up.
    return Message(message="Subscribed. You will receive future AI & RAG research notes.")
