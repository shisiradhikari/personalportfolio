"""Entrypoint for Vercel, set in vercel.json. Docker uses app.main directly."""

import os
import shutil
from pathlib import Path

# Only /tmp is writable on Vercel, and it is temporary: uploaded images do not persist there.
os.environ.setdefault("MEDIA_DIR", "/tmp/media")
# Vercel always serves the site over HTTPS.
os.environ.setdefault("COOKIE_SECURE", "true")

from app.core.config import get_settings  # noqa: E402
from app.main import create_app  # noqa: E402

app = create_app()

# Every new instance starts with an empty /tmp, but seeding copies images only once per database.
shutil.copytree(
    Path(__file__).parent / "seed" / "media", get_settings().media_dir, dirs_exist_ok=True
)
