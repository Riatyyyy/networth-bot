"""Settings from environment variables (a .env file in the project root is read too)."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

DEFAULT_AVATAR = "https://mc-heads.net/avatar/{uuid}/100"


def load_dotenv(path: Path) -> None:
    """Minimal .env reader: KEY=VALUE lines, # comments, never overrides real environment variables."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Config:
    discord_token: str
    hypixel_key: str
    price_api_url: Optional[str] = None  # optional: without it, only bazaar goods get a price
    price_api_key: Optional[str] = None
    guild_id: Optional[int] = None
    price_concurrency: int = 1
    avatar_template: str = DEFAULT_AVATAR

    def avatar_url(self, uuid: str) -> Optional[str]:
        return self.avatar_template.format(uuid=uuid) if self.avatar_template else None


def _required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise SystemExit(f"Missing setting {name} (see .env.example)")
    return value


def _optional(name: str) -> Optional[str]:
    return os.environ.get(name, "").strip() or None


def load(require_discord: bool = True) -> Config:
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    guild = _optional("GUILD_ID")
    return Config(
        discord_token=_required("DISCORD_TOKEN") if require_discord else os.environ.get("DISCORD_TOKEN", ""),
        hypixel_key=_required("HYPIXEL_API_KEY"),
        price_api_url=_optional("PRICE_API_URL"),
        price_api_key=_optional("PRICE_API_KEY"),
        guild_id=int(guild) if guild else None,
        price_concurrency=max(1, int(os.environ.get("PRICE_API_CONCURRENCY", "1"))),
        avatar_template=os.environ.get("AVATAR_URL", DEFAULT_AVATAR).strip(),
    )
