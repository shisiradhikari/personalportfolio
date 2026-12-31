"""Entrypoint for Vercel, set in pyproject.toml. Docker uses app.main directly."""

import os

# Only /tmp is writable on Vercel, and it is temporary: uploaded images do not persist there.
os.environ.setdefault("MEDIA_DIR", "/tmp/media")

from app.main import create_app  # noqa: E402

app = create_app()
