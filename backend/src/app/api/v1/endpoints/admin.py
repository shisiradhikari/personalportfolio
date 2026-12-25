from datetime import UTC, datetime

from fastapi import APIRouter, Depends, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.core.exceptions import NotFound
from app.dependencies.common import (
    AppSettings,
    Articles,
    Db,
    PageNumber,
    PageSize,
    SearchText,
    require_admin,
)
from app.repositories.articles import ArticleRepository
from app.repositories.content import ProfileRepository, SubscriptionRepository
from app.schemas.article import (
    ArticleCreate,
    ArticleDetail,
    ArticleSummary,
    ArticleUpdate,
    Status,
)
from app.schemas.common import Page
from app.schemas.misc import DashboardOut, MediaOut, SubscriberOut
from app.schemas.profile import ProfileIn, ProfileOut
from app.services.articles import parse_id
from app.services.media import MAX_BYTES, save_image

# The dependency sits on the router, so no admin route can be left unprotected by mistake.
router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/dashboard")
async def dashboard(db: Db) -> DashboardOut:
    month = datetime.now(UTC).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    articles, subscriptions = ArticleRepository(db), SubscriptionRepository(db)
    projects = (await ProfileRepository(db).get() or {}).get("projects", [])
    return DashboardOut(
        published_posts=await articles.count({"status": "published"}),
        published_this_month=await articles.count(
            {"status": "published", "published_at": {"$gte": month}}
        ),
        draft_posts=await articles.count({"status": "draft"}),
        projects=len(projects),
        first_project=projects[0]["title"] if projects else None,
        subscribers=await subscriptions.count(),
        subscribers_this_month=await subscriptions.count(month),
    )


@router.get("/articles")
async def list_articles(
    articles: Articles,
    page: PageNumber = 1,
    page_size: PageSize = 20,
    q: SearchText = None,
    status: Status | None = None,
) -> Page[ArticleSummary]:
    return await articles.list_all(page, page_size, q, status)


@router.post("/articles", status_code=201)
async def create_article(data: ArticleCreate, articles: Articles) -> ArticleDetail:
    return await articles.create(data)


@router.get("/articles/{article_id}")
async def get_article(article_id: str, articles: Articles) -> ArticleDetail:
    return await articles.get(article_id)


@router.patch("/articles/{article_id}")
async def update_article(article_id: str, data: ArticleUpdate, articles: Articles) -> ArticleDetail:
    return await articles.update(article_id, data)


@router.post("/articles/{article_id}/publish")
async def publish_article(article_id: str, articles: Articles) -> ArticleDetail:
    return await articles.publish(article_id)


@router.post("/articles/{article_id}/unpublish")
async def unpublish_article(article_id: str, articles: Articles) -> ArticleDetail:
    return await articles.unpublish(article_id)


@router.delete("/articles/{article_id}", status_code=204)
async def delete_article(article_id: str, articles: Articles) -> None:
    await articles.delete(article_id)


@router.put("/profile")
async def save_profile(data: ProfileIn, db: Db) -> ProfileOut:
    doc = {**data.model_dump(), "updated_at": datetime.now(UTC)}
    return ProfileOut(**await ProfileRepository(db).save(doc))


@router.get("/subscribers")
async def list_subscribers(db: Db) -> list[SubscriberOut]:
    return [SubscriberOut(id=str(s["_id"]), **s) for s in await SubscriptionRepository(db).list()]


@router.delete("/subscribers/{subscriber_id}", status_code=204)
async def delete_subscriber(subscriber_id: str, db: Db) -> None:
    if not await SubscriptionRepository(db).delete(parse_id(subscriber_id)):
        raise NotFound("Subscriber not found")


@router.post("/media", status_code=201)
async def upload_media(file: UploadFile, settings: AppSettings) -> MediaOut:
    data = await file.read(MAX_BYTES + 1)
    return MediaOut(url=await run_in_threadpool(save_image, data, settings.media_dir))
