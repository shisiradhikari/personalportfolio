"""First-run content taken from the UI design. Existing data is never touched."""

import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.core.text import slugify
from app.db.mongo import Database
from app.repositories.content import PROFILE_ID
from app.schemas.profile import ProfileIn

HERE = Path(__file__).parent

CATEGORIES = [
    ("RAG Systems", "rag-systems"),
    ("Generative AI", "generative-ai"),
    ("Networking & Security", "networking-security"),
    ("CSIT Research", "csit-research"),
]

PROFILE = {
    "name": "Shisir Adhikari",
    "role": "AI Intern · BSc. CSIT Student",
    "affiliation": "Ambition Guru College, Rajarshi Janak University (RJU)",
    "summary": (
        "An AI enthusiast and continuous learner with a deep interest in the intersection of AI, "
        "networking, and cybersecurity. Currently focused on AI research and development, seeking "
        "to leverage technical skills in machine learning and RAG systems to solve complex "
        "real-world problems."
    ),
    "portrait_url": "/media/portrait.webp",
    "phone": "",
    "email": "adhikarishishir52@gmail.com",
    "links": [
        {"label": "LinkedIn", "url": "https://linkedin.com/in/shisir-adhikari-005656295/"},
        {"label": "GitHub", "url": "https://github.com/shisiradhikari"},
    ],
    "experience": [
        {
            "title": "NexAI — AI Intern",
            "duration": "October 2025 – February 2026 (4 Months)",
            "summary": (
                "Assisted in AI research and development, focusing on generative AI models and "
                "system implementation."
            ),
        }
    ],
    "education": [
        {
            "degree": (
                "Bachelor of Science in Computer Science and Information Technology (BSc. CSIT)"
            ),
            "institution": "Ambition Guru College, Rajarshi Janak University (RJU)",
            "status": "Ongoing",
        }
    ],
    "projects_intro": (
        "Applied Retrieval-Augmented Generation architecture and domain-specific "
        "knowledge querying."
    ),
    "projects": [
        {
            "title": "RAG Chat with Nepali Construction",
            "role": "Lead Developer",
            "tech": ["Python", "LangChain", "RAG", "Google GenAI"],
            "repo_url": "https://github.com/shisiradhikari/rag-nepali-construction",
            "description": (
                "Developed a Retrieval-Augmented Generation (RAG) system specialized in querying "
                "and interacting with Nepali construction industry data."
            ),
            "image_url": "/media/rag-pipeline.webp",
            "image_caption": (
                "Figure 1 — Document ingestion, semantic retrieval, and grounded synthesis for "
                "Nepali construction industry records."
            ),
        }
    ],
    "skills": [
        {
            "name": "AI / ML",
            "items": [
                "Machine Learning",
                "Deep Learning",
                "Generative AI",
                "PyTorch",
                "TensorFlow",
            ],
        },
        {
            "name": "Frameworks & Tools",
            "items": ["FastAPI", "LangChain", "RAG Systems", "Google GenAI", "Java Spring Boot"],
        },
        {"name": "Languages", "items": ["Python", "C", "C++", "Java"]},
    ],
    "soft_skills": [
        "Time Management & Multi-tasking",
        "Problem-Solving & Analytical Thinking",
        "Communication & Interpersonal Skills",
    ],
}

# Only the first post has a full text in the design, so the others start as drafts.
ARTICLES: list[dict[str, Any]] = [
    {
        "title": "Chunking Nepali Construction PDFs for RAG",
        "description": (
            "Building a domain-specific Retrieval-Augmented Generation pipeline requires "
            "preserving table boundaries and technical specifications across bilingual "
            "construction records using Python, LangChain, and Google GenAI."
        ),
        "category": "rag-systems",
        "tags": ["Python", "LangChain", "Google GenAI"],
        "published_at": datetime(2026, 12, 18, 6, tzinfo=UTC),
        "file": "chunking.md",
    },
    {
        "title": "Evaluating Generative AI Pipelines at NexAI",
        "description": (
            "Practical lessons from four months of AI research and system implementation—balancing "
            "prompt stability, latency budgets, and groundedness checks in production generative "
            "workflows."
        ),
        "category": "generative-ai",
        "tags": ["Generative AI", "PyTorch"],
    },
    {
        "title": "AI at the Intersection of Networking & Cybersecurity",
        "description": (
            "Why lightweight machine learning classifiers and structured network telemetry work "
            "better together when identifying anomalous traffic patterns without overwhelming "
            "analysts."
        ),
        "category": "networking-security",
        "tags": ["Machine Learning", "Cybersecurity"],
    },
    {
        "title": "Serving PyTorch & LangChain Models with FastAPI",
        "description": (
            "Clean backend patterns for wrapping retrieval chains and inference endpoints in "
            "FastAPI with predictable request validation and streaming responses."
        ),
        "category": "rag-systems",
        "tags": ["FastAPI", "TensorFlow"],
    },
]


async def seed_content(db: Database, media_dir: Path) -> None:
    now = datetime.now(UTC)
    if await db.categories.find_one() is None:
        await db.categories.insert_many(
            [{"name": n, "slug": s, "order": i} for i, (n, s) in enumerate(CATEGORIES)]
        )
    # The profile marks a seeded database: deleting every post must not bring these back.
    if await db.profile.find_one() is not None:
        return
    for image in (HERE / "media").iterdir():
        shutil.copy(image, media_dir / image.name)
    if await db.articles.find_one() is None:
        await db.articles.insert_many([_article(a, now) for a in reversed(ARTICLES)])
    profile = ProfileIn.model_validate(PROFILE).model_dump()
    await db.profile.insert_one({"_id": PROFILE_ID, **profile, "updated_at": now})


def _article(data: dict[str, Any], now: datetime) -> dict[str, Any]:
    published = "file" in data
    return {
        "title": data["title"],
        "slug": slugify(data["title"]),
        "description": data["description"],
        "content": (HERE / data["file"]).read_text("utf-8").strip() if published else "",
        "category": data["category"],
        "tags": data["tags"],
        "status": "published" if published else "draft",
        "ever_published": published,
        "published_at": data.get("published_at"),
        "created_at": now,
        "updated_at": now,
    }
