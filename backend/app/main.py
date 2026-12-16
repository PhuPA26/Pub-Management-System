"""Máy chủ FastAPI dùng chung (thiết kế backend 1, 2)."""
from __future__ import annotations

import importlib
import logging
import pkgutil
from contextlib import asynccontextmanager

from fastapi import FastAPI

import app as goi_app
from app.chung import cau_hinh, dong_ho, loi, viec_tu_dong
from app.chung.ket_noi import mo_ket_noi

log = logging.getLogger("backend")


def _nap_module(fastapi_app: FastAPI) -> None:
    """Tự nạp app/*/router.py và app/*/viec_tu_dong.py: thêm module mới không phải sửa file này."""
    for m in pkgutil.iter_modules(goi_app.__path__):
        if not m.ispkg or m.name == "chung":
            continue
        for phan in ("viec_tu_dong", "router"):
            try:
                mod = importlib.import_module(f"app.{m.name}.{phan}")
            except ModuleNotFoundError as e:
                if e.name == f"app.{m.name}.{phan}":
                    continue
                raise
            if phan == "router":
                fastapi_app.include_router(mod.router, prefix="/api")


@asynccontextmanager
async def _vong_doi(_: FastAPI):
    ch = cau_hinh.lay()
    logging.basicConfig(level=ch.muc_nhat_ky)
    conn = mo_ket_noi()
    try:
        dong_ho.dat_moc(conn, dong_ho.moc_tiep_tuc(conn, ch.gio_gia_lap))
        log.info("Đồng hồ hệ thống: %s", dong_ho.thong_tin(conn))
    finally:
        conn.close()
    bo_chay = viec_tu_dong.BoChay()
    if ch.bat_viec_tu_dong:
        bo_chay.bat_dau()
    yield
    bo_chay.dung()


def tao_app() -> FastAPI:
    fastapi_app = FastAPI(title="Quán nhậu Sông Quê – backend", version="0.1.0", lifespan=_vong_doi,
                          docs_url="/docs", openapi_url="/api/openapi.json")
    loi.dang_ky(fastapi_app)
    _nap_module(fastapi_app)
    return fastapi_app


app = tao_app()
