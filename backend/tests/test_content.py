import io

from fastapi.testclient import TestClient
from PIL import Image

from app.core.text import slugify
from app.main import create_app
from app.services.github import parse_activity

PROFILE = "/api/v1/profile"
SUBSCRIBE = "/api/v1/newsletter/subscriptions"


def test_health(client):
    assert client.get("/api/v1/health").status_code == 200


def test_profile_round_trip(admin):
    profile = admin.get(PROFILE).json()
    profile["skills"].append({"name": "Cloud", "items": ["Docker"]})
    assert admin.put("/api/v1/admin/profile", json=profile).status_code == 200
    assert admin.get(PROFILE).json()["skills"][-1]["items"] == ["Docker"]


def test_profile_rejects_script_links(admin):
    profile = admin.get(PROFILE).json()
    profile["links"] = [{"label": "x", "url": "javascript:alert(1)"}]
    assert admin.put("/api/v1/admin/profile", json=profile).status_code == 422


def test_restart_does_not_restore_deleted_posts(admin, settings):
    for article in admin.get("/api/v1/admin/articles").json()["items"]:
        admin.delete(f"/api/v1/admin/articles/{article['id']}")
    with TestClient(create_app(settings)) as restarted:
        assert restarted.get("/api/v1/articles").json()["total"] == 0


def test_subscribe_is_idempotent_and_listed(admin):
    body = {"email": "Reader@Example.com", "source": "About Page"}
    assert admin.post(SUBSCRIBE, json=body).json() == admin.post(SUBSCRIBE, json=body).json()
    subscribers = admin.get("/api/v1/admin/subscribers").json()
    assert [s["email"] for s in subscribers] == ["reader@example.com"]
    assert admin.get("/api/v1/admin/dashboard").json()["subscribers_this_month"] == 1
    assert admin.delete(f"/api/v1/admin/subscribers/{subscribers[0]['id']}").status_code == 204


def test_subscribe_validates_and_limits(client):
    body = {"email": "bad", "source": "About Page"}
    assert client.post(SUBSCRIBE, json=body).status_code == 422
    codes = [
        client.post(SUBSCRIBE, json={**body, "email": f"r{i}@example.com"}).status_code
        for i in range(6)
    ]
    assert codes[-1] == 429


def test_image_upload(admin):
    buffer = io.BytesIO()
    Image.new("RGB", (3000, 1000), "red").save(buffer, "PNG")
    url = admin.post("/api/v1/admin/media", files={"file": buffer.getvalue()}).json()["url"]
    image = Image.open(io.BytesIO(admin.get(url).content))
    assert (image.format, image.size) == ("WEBP", (1600, 533))


def test_upload_rejects_non_images(admin):
    files = {"file": ("x.png", b"<script>alert(1)</script>")}
    assert admin.post("/api/v1/admin/media", files=files).status_code == 422


def test_github_is_empty_without_token(client):
    assert client.get("/api/v1/github").json() is None


def test_github_parsing():
    def day(date, count):
        return {"date": date, "contributionCount": count, "contributionLevel": "FIRST_QUARTILE"}

    weeks = [{"contributionDays": [day("2025-12-31", 5), day("2026-01-01", 2)]}] * 30
    user = {
        "contributionsCollection": {"contributionCalendar": {"weeks": weeks}},
        "pinnedItems": {
            "nodes": [{"name": "r", "url": "u", "description": None, "primaryLanguage": None}]
        },
    }
    result = parse_activity("someone", user, 2026)
    assert (result.total_this_year, len(result.days), result.days[0].level) == (60, 52, 1)


def test_slugify():
    assert slugify("AI & Networking: Part 2!") == "ai-networking-part-2"
    assert slugify("नेपाली भाषा") == "नेपाली-भाषा"
    assert slugify("!!!") == ""
