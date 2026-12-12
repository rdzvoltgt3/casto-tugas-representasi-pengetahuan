"""FastAPI backend: /api/recommend, /api/chat, /api/meta, /api/health and the single-page frontend.
Pure Python at runtime (rdflib over the materialised graph); Java reasoners are only used by the test pipeline."""
from __future__ import annotations

import time
from collections import defaultdict
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .config import APP_DIR, Settings, get_settings
from .dialog import DialogManager, SessionStore
from .engine import POLICIES
from .kb import get_kb
from .nlu import Parser
from .service import UserInput, recommend, validate_vocab


class ChatIn(BaseModel):
    session_id: str | None = Field(None, max_length=64)
    message: str = Field(..., min_length=1, max_length=1000)


class RateLimiter:
    def __init__(self, per_min: int):
        self.per_min, self.hits = per_min, defaultdict(list)

    def allow(self, key: str) -> bool:
        now = time.time()
        h = [t for t in self.hits[key] if now - t < 60]
        if len(h) >= self.per_min:
            self.hits[key] = h
            return False
        h.append(now); self.hits[key] = h
        return True


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    kb = get_kb(str(settings.kb_path))
    parser = Parser(kb)
    dm = DialogManager(kb, parser, settings.magrib_default)
    store = SessionStore(settings.session_ttl_s)
    limiter = RateLimiter(settings.rate_limit_per_min)
    app = FastAPI(title="CASTO Recommender", version="2.0.0")
    app.state.kb, app.state.dm, app.state.store, app.state.settings = kb, dm, store, settings

    @app.middleware("http")
    async def rate_limit(request: Request, call_next):
        if request.url.path in ("/api/chat", "/api/recommend"):
            ip = request.client.host if request.client else "anon"
            if not limiter.allow(ip):
                return JSONResponse({"detail": "Terlalu banyak permintaan, coba lagi sebentar."}, status_code=429)
        return await call_next(request)

    @app.get("/api/health")
    def health():
        return {"status": "ok", "kb_path": str(settings.kb_path.name), "kb_triples": kb.triples, "exercises": len(kb.exercises)}

    @app.get("/api/meta")
    def meta():
        voc = lambda d: [{"id": k, "label": v.label_id, "label_en": v.label_en} for k, v in d.items()]
        return {
            "equipment": [e for e in voc(kb.equipment) if e["id"] != "Equip_None"],
            "levels": voc(kb.levels), "goals": voc(kb.goals), "injuries": voc(kb.injuries),
            "places": [{"id": "kos", "label": "Kamar kos"}, {"id": "rumah", "label": "Rumah"}, {"id": "hotel", "label": "Kamar hotel"},
                       {"id": "gym", "label": "Gym"}, {"id": "luar", "label": "Luar ruang"}],
            "phys_presets": [{"id": k, "label": v.label_id, **v.extra} for k, v in kb.phys.items()],
            "env_presets": [{"id": k, "label": v.label_id, **v.extra} for k, v in kb.envs.items()],
            "policies": POLICIES, "magrib_default": settings.magrib_default,
        }

    @app.post("/api/recommend")
    def api_recommend(u: UserInput):
        errs = validate_vocab(kb, u)
        if errs:
            raise HTTPException(status_code=422, detail=errs)
        return recommend(kb, u, settings.magrib_default)

    @app.post("/api/chat")
    def api_chat(body: ChatIn):
        st = store.get(body.session_id)
        out = dm.handle(st, body.message)
        return {"session_id": st.id, "slots": st.slots, "asked": st.asked, **out}

    static = APP_DIR / "static"
    app.mount("/static", StaticFiles(directory=str(static)), name="static")

    @app.get("/")
    def index():
        return FileResponse(str(static / "index.html"))

    return app


app = create_app()
