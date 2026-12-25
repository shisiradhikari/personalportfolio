"""GitHub activity for the About page. Needs a token: GitHub's GraphQL API has no public access."""

import logging
import time
from datetime import UTC, datetime
from typing import Any

import httpx

from app.core.config import Settings
from app.schemas.misc import GithubOut

log = logging.getLogger(__name__)

WEEKS_SHOWN = 26
CACHE_SECONDS = 3600
RETRY_SECONDS = 300
LEVELS = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
    pinnedItems(first: 4, types: REPOSITORY) {
      nodes { ... on Repository { name url description primaryLanguage { name } } }
    }
  }
}
"""


def parse_activity(username: str, user: dict[str, Any], year: int) -> GithubOut:
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    all_days = [day for week in weeks for day in week["contributionDays"]]
    shown = [day for week in weeks[-WEEKS_SHOWN:] for day in week["contributionDays"]]
    return GithubOut(
        username=username,
        year=year,
        total_this_year=sum(
            d["contributionCount"] for d in all_days if d["date"].startswith(str(year))
        ),
        days=[
            {
                "date": d["date"],
                "count": d["contributionCount"],
                "level": LEVELS.get(d["contributionLevel"], 0),
            }
            for d in shown
        ],
        repositories=[
            {
                "name": r["name"],
                "url": r["url"],
                "description": r["description"],
                "language": (r["primaryLanguage"] or {}).get("name"),
            }
            for r in user["pinnedItems"]["nodes"]
        ],
    )


class GithubService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._cached: GithubOut | None = None
        self._next_fetch = 0.0

    async def activity(self) -> GithubOut | None:
        """Latest activity, or None when GitHub is not configured or never answered."""
        username, token = self.settings.github_username, self.settings.github_token
        if not username or not token:
            return None
        if time.monotonic() < self._next_fetch:
            return self._cached
        # Set before awaiting, so simultaneous visitors do not all call GitHub.
        self._next_fetch = time.monotonic() + RETRY_SECONDS
        try:
            async with httpx.AsyncClient(timeout=8) as client:
                response = await client.post(
                    "https://api.github.com/graphql",
                    json={"query": QUERY, "variables": {"login": username}},
                    headers={"Authorization": f"Bearer {token.get_secret_value()}"},
                )
            response.raise_for_status()
            user = (response.json().get("data") or {}).get("user")
            if user is None:
                raise ValueError("GitHub returned no such user")
            self._cached = parse_activity(username, user, datetime.now(UTC).year)
            self._next_fetch = time.monotonic() + CACHE_SECONDS
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            log.warning("GitHub activity unavailable: %s", exc)
        return self._cached
