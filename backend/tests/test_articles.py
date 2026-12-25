from datetime import UTC, datetime, timedelta

ADMIN_URL = "/api/v1/admin/articles"
PUBLIC_URL = "/api/v1/articles"
POST = {
    "title": "Hybrid Retrieval",
    "description": "Summary",
    "content": "Body text",
    "category": "rag-systems",
    "tags": ["BM25", "bm25", "RAG"],
}


def create(admin, **overrides):
    response = admin.post(ADMIN_URL, json={**POST, **overrides})
    assert response.status_code == 201, response.text
    return response.json()


def publish(admin, article):
    return admin.post(f"{ADMIN_URL}/{article['id']}/publish")


def test_seed_has_one_public_post_and_three_drafts(admin):
    assert admin.get(PUBLIC_URL).json()["total"] == 1
    assert admin.get(ADMIN_URL, params={"status": "draft"}).json()["total"] == 3


def test_draft_publish_unpublish_cycle(admin):
    article = create(admin)
    url = f"{PUBLIC_URL}/{article['slug']}"
    assert article["tags"] == ["BM25", "RAG"]
    assert admin.get(url).status_code == 404
    assert publish(admin, article).json()["status"] == "published"
    assert admin.get(url).json()["category"]["name"] == "RAG Systems"
    admin.post(f"{ADMIN_URL}/{article['id']}/unpublish")
    assert admin.get(url).status_code == 404


def test_incomplete_post_cannot_be_published(admin):
    response = publish(admin, create(admin, content="", description=""))
    assert response.status_code == 422
    assert response.json()["detail"] == "Before publishing, add: summary excerpt, body."


def test_published_post_cannot_be_emptied(admin):
    article = create(admin)
    publish(admin, article)
    url = f"{ADMIN_URL}/{article['id']}"
    assert admin.patch(url, json={"content": ""}).status_code == 422
    assert admin.patch(url, json={"published_at": None}).status_code == 422


def test_future_post_stays_hidden(admin):
    later = (datetime.now(UTC) + timedelta(days=2)).isoformat()
    article = create(admin, published_at=later)
    assert publish(admin, article).status_code == 200
    assert admin.get(f"{PUBLIC_URL}/{article['slug']}").status_code == 404


def test_slug_is_unique_and_frozen_after_publishing(admin):
    first, second = create(admin), create(admin)
    assert (first["slug"], second["slug"]) == ("hybrid-retrieval", "hybrid-retrieval-2")
    url = f"{ADMIN_URL}/{first['id']}"
    assert admin.patch(url, json={"title": "New name"}).json()["slug"] == "new-name"
    publish(admin, first)
    updated = admin.patch(url, json={"title": "Other name"}).json()
    assert (updated["title"], updated["slug"]) == ("Other name", "new-name")


def test_partial_update_keeps_other_fields(admin):
    article = create(admin)
    updated = admin.patch(f"{ADMIN_URL}/{article['id']}", json={"content": "New"}).json()
    assert (updated["title"], updated["content"]) == (article["title"], "New")


def test_search_treats_input_as_text(admin):
    assert admin.get(PUBLIC_URL, params={"q": "chunking"}).json()["total"] == 1
    assert admin.get(PUBLIC_URL, params={"q": ".*"}).json()["total"] == 0
    assert admin.get(PUBLIC_URL, params={"tag": "python"}).json()["total"] == 1
    assert admin.get(PUBLIC_URL, params={"category": "generative-ai"}).json()["total"] == 0


def test_related_excludes_self(admin):
    article = create(admin)
    publish(admin, article)
    slugs = [a["slug"] for a in admin.get(f"{PUBLIC_URL}/{article['slug']}/related").json()]
    assert slugs == ["chunking-nepali-construction-pdfs-for-rag"]


def test_delete_and_bad_ids(admin):
    article = create(admin)
    url = f"{ADMIN_URL}/{article['id']}"
    assert admin.delete(url).status_code == 204
    assert admin.get(url).status_code == 404
    assert admin.get(f"{ADMIN_URL}/not-an-id").status_code == 404


def test_unknown_category_rejected(admin):
    assert admin.post(ADMIN_URL, json={**POST, "category": "nope"}).status_code == 422
