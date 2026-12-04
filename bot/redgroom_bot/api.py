"""Мини-HTTP API (aiohttp, порт 8826): здоровье, цены и свободные окна - та же логика, что в боте.
Задел под визитку с живыми окнами и под автоответ в Instagram Direct."""
from __future__ import annotations

from datetime import date

from aiohttp import web

from .config import Config
from .db import Repo
from .slots import free_days, free_slots, minutes_for, price_for


def create_app(cfg: Config, repo: Repo) -> web.Application:
    app = web.Application()

    async def health(_req):
        return web.json_response({"ok": True, "breeds": len(cfg.raw["breeds"]), "services": len(cfg.raw["services"])})

    async def prices(req: web.Request):
        breed = req.query.get("breed")
        size = cfg.size_for(breed, req.query.get("size"))
        return web.json_response({
            "breed": breed if breed in cfg.breeds else None, "size": size, "currency": cfg.cur, "note": cfg.raw["price_note"],
            "services": [{"id": s["id"], "name": s["name"], "from": price_for(cfg, s["id"], size),
                          "minutes": minutes_for(cfg, s["id"], size)} for s in cfg.raw["services"]]})

    async def slots(req: web.Request):
        q = req.query
        service, size = q.get("service", "complex"), cfg.size_for(q.get("breed"), q.get("size"))
        if service not in cfg.services:
            return web.json_response({"error": "unknown service"}, status=400)
        mins = minutes_for(cfg, service, size)
        if q.get("date"):
            try:
                d = date.fromisoformat(q["date"])
            except ValueError:
                return web.json_response({"error": "bad date"}, status=400)
            return web.json_response({"date": d.isoformat(), "minutes": mins, "slots": free_slots(cfg, repo, d, mins)})
        return web.json_response({"minutes": mins, "days": [d.isoformat() for d in free_days(cfg, repo, mins)]})

    app.router.add_get("/api/health", health)
    app.router.add_get("/api/prices", prices)
    app.router.add_get("/api/slots", slots)
    return app
