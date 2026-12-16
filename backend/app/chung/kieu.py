"""Kiểu và tiện ích dùng chung cho dữ liệu vào ra (thiết kế backend 4.2, 4.3)."""
from __future__ import annotations

import unicodedata
from typing import Annotated, Any, Iterable

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field
from pydantic.alias_generators import to_camel


class MoHinh(BaseModel):
    """Dữ liệu gửi lên: trường Python snake_case, JSON camelCase, không nhận trường lạ."""
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


def camel(x: Any) -> Any:
    if isinstance(x, dict):
        return {to_camel(k) if isinstance(k, str) and "_" in k else k: camel(v) for k, v in x.items()}
    if isinstance(x, list):
        return [camel(v) for v in x]
    return x


def bo_dau(s: str | None) -> str:
    if not s:
        return ""
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def khop(tu_khoa: str | None, *gia_tri: Any) -> bool:
    if not tu_khoa:
        return True
    k = bo_dau(tu_khoa.strip())
    return any(k in bo_dau(str(v)) for v in gia_tri if v is not None)


def danh_sach(du_lieu: list, trang: int = 1, so_dong: int = 50, **them: Any) -> dict:
    so_dong = max(1, min(so_dong, 200))
    tong = len(du_lieu)
    dau = (max(trang, 1) - 1) * so_dong
    return {"duLieu": du_lieu[dau:dau + so_dong], "tongSo": tong, "trang": trang, "soDong": so_dong, **them}


def dem_theo(du_lieu: Iterable[dict], khoa: str) -> dict:
    kq: dict = {}
    for d in du_lieu:
        v = d.get(khoa)
        kq[v] = kq.get(v, 0) + 1
    return kq


def nguoi(id_: int | None, ho_ten: str | None) -> dict | None:
    return {"id": id_, "hoTen": ho_ten} if id_ is not None else None


def lam_tron(x: float | None, so_le: int = 3) -> float | None:
    return None if x is None else round(x + 0.0, so_le)


def _chuan_ma_lo(v):
    return v.strip().upper() if isinstance(v, str) else v


# Mã lô viết hoa, bỏ khoảng trắng thừa để một lô không thành hai mã (CHECK trên lo_hang, KT-25)
MaLo = Annotated[str, BeforeValidator(_chuan_ma_lo), Field(min_length=1, max_length=40)]
