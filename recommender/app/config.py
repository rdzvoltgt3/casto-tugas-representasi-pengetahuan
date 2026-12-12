"""Runtime configuration (environment variables)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
DEFAULT_KB = APP_DIR.parent.parent / "ontology" / "src" / "ontology" / "artifacts" / "stco-inferred.ttl"


@dataclass(frozen=True)
class Settings:
    kb_path: Path = field(default_factory=lambda: Path(os.environ.get("STCO_KB_PATH", str(DEFAULT_KB))))
    # default Maghrib time used to compute hours until rehydration; user can override in chat/form
    magrib_default: str = field(default_factory=lambda: os.environ.get("MAGRIB_TIME", "18:00"))
    imsak_default: str = field(default_factory=lambda: os.environ.get("IMSAK_TIME", "04:30"))
    rate_limit_per_min: int = field(default_factory=lambda: int(os.environ.get("RATE_LIMIT_PER_MIN", "60")))
    session_ttl_s: int = field(default_factory=lambda: int(os.environ.get("SESSION_TTL_S", "3600")))


def get_settings() -> Settings:
    return Settings()
