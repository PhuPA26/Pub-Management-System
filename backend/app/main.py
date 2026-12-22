"""Máy chủ FastAPI dùng chung (thiết kế backend 1, 2)."""
from __future__ import annotations

import importlib
import logging
import pkgutil
from contextlib import asynccontextmanager

from fastapi import FastAPI

import app as goi_app
from app.chung import bo_sung_csdl, cau_hinh, dong_ho, loi, viec_tu_dong
from app.chung.ket_noi import KHO_KET_NOI, mo_ket_noi

log = logging.getLogger("backend")
# Kết nối mở sẵn lúc bật máy chủ, cỡ 3 MB mỗi cái. Đủ cho 30 máy gửi món cùng lúc ngay từ lượt đầu (NFR-06); cần thêm thì
# mở thêm và giữ lại, nhiều nhất bằng số luồng của máy chủ.
SO_KET_NOI_SAN = 32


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
        if bo_sung_csdl.con_thieu(conn):
            raise RuntimeError(f"CSDL {ch.duong_dan_csdl} tạo từ bản trước. Chạy: python tao_csdl.py --nang-cap (giữ dữ liệu, tự sao lưu)")
        dong_ho.dat_moc(conn, dong_ho.moc_tiep_tuc(conn, ch.gio_gia_lap))
        log.info("Đồng hồ hệ thống: %s", dong_ho.thong_tin(conn))
    finally:
        conn.close()
    KHO_KET_NOI.mo(SO_KET_NOI_SAN)
    bo_chay = viec_tu_dong.BoChay()
    if ch.bat_viec_tu_dong:
        bo_chay.bat_dau()
    try:
        yield
    finally:
        bo_chay.dung()
        KHO_KET_NOI.dong()


def tao_app() -> FastAPI:
    fastapi_app = FastAPI(title="Quán nhậu Sông Quê – backend", version="0.1.0", lifespan=_vong_doi,
                          docs_url="/docs", openapi_url="/api/openapi.json")
    loi.dang_ky(fastapi_app)
    _nap_module(fastapi_app)
    return fastapi_app


app = tao_app()
