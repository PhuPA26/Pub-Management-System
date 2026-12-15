"""F1.4 Kho – gom các router con (main.py nạp biến `router`)."""
from __future__ import annotations

import importlib

from fastapi import APIRouter

router = APIRouter()
for _ten in ("router_danh_muc", "router_nhap", "router_xuat", "router_kiem_ke", "router_tra_cuu"):
    try:
        router.include_router(importlib.import_module(f"app.kho.{_ten}").router)
    except ModuleNotFoundError as e:
        if e.name != f"app.kho.{_ten}":
            raise
