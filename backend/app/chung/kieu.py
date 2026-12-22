"""Kiểu và tiện ích dùng chung cho dữ liệu vào ra (thiết kế backend 4.2, 4.3)."""
from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime
from typing import Annotated, Any, Iterable

from fastapi import Query
from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel


class MoHinh(BaseModel):
    """Dữ liệu gửi lên: trường Python snake_case, JSON camelCase, không nhận trường lạ.

    Chuỗi được bỏ khoảng trắng hai đầu trước khi kiểm, nên min_length=1 chặn cả chuỗi chỉ có khoảng trắng.
    Số lẻ không nhận Infinity, NaN.
    """
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid",
                              str_strip_whitespace=True, allow_inf_nan=False)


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


# Tham số phân trang của mọi danh sách (thiết kế 4.3): `trang: Trang = 1, so_dong: SoDong = 50`
Trang = Annotated[int, Query(ge=1)]
SoDong = Annotated[int, Query(alias="soDong")]


def danh_sach(du_lieu: list, trang: int = 1, so_dong: int = 50, **them: Any) -> dict:
    so_dong = max(1, min(so_dong, 200))
    tong = len(du_lieu)
    dau = (trang - 1) * so_dong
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


# Chuỗi phải có nội dung, dùng cho trường không bắt buộc gửi: `ten: ChuoiCo | None = None`
ChuoiCo = Annotated[str, Field(min_length=1)]
# Mật khẩu giữ nguyên khoảng trắng người dùng gõ
MatKhau = Annotated[str, StringConstraints(strip_whitespace=False, min_length=1)]


def _la_ngay(v: str, dinh_dang: str, mau: str, nam_dau: int) -> datetime:
    """Kiểm đúng định dạng và có thật trong lịch (31/11, 24:00 bị chặn); năm lạ coi là gõ nhầm."""
    try:
        if not re.fullmatch(mau, v, re.ASCII):
            raise ValueError
        d = datetime.strptime(v, dinh_dang)
    except ValueError:
        raise ValueError(f"'{v[:30]}' không phải ngày giờ hợp lệ") from None
    if not nam_dau <= d.year <= 2100:
        raise ValueError(f"Năm {d.year} ngoài khoảng cho phép")
    return d


def _kiem_ngay(v: str) -> str:
    _la_ngay(v, "%Y-%m-%d", r"\d{4}-\d{2}-\d{2}", 2000)
    return v


def _kiem_ngay_sinh(v: str) -> str:
    _la_ngay(v, "%Y-%m-%d", r"\d{4}-\d{2}-\d{2}", 1900)
    return v


def _kiem_ngay_gio(v: str) -> str:
    _la_ngay(v, "%Y-%m-%d %H:%M:%S", r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", 2000)
    return v


def _kiem_thang(v: str) -> str:
    _la_ngay(v, "%Y-%m", r"\d{4}-\d{2}", 2000)
    return v


Ngay = Annotated[str, AfterValidator(_kiem_ngay)]             # YYYY-MM-DD
NgaySinh = Annotated[str, AfterValidator(_kiem_ngay_sinh)]
NgayGio = Annotated[str, AfterValidator(_kiem_ngay_gio)]      # YYYY-MM-DD HH:MM:SS
Thang = Annotated[str, AfterValidator(_kiem_thang)]           # YYYY-MM


def _kiem_ba_so_le(v: float) -> float:
    if abs(v - round(v, 3)) > 1e-9:
        raise ValueError("Chỉ nhận tối đa 3 số lẻ")
    return round(v, 3)


LuongDuong = Annotated[float, Field(gt=0), AfterValidator(_kiem_ba_so_le)]     # tồn kho tính đến 3 số lẻ


def _kiem_sdt(v: str) -> str:
    """Số điện thoại 10 số bắt đầu bằng 0; bỏ dấu cách, dấu chấm người dùng gõ xen."""
    so = re.sub(r"[ .]", "", v)
    if not re.fullmatch(r"0[0-9]{9}", so):
        raise ValueError("Số điện thoại gồm 10 số, bắt đầu bằng 0")
    return so


def _kiem_sdt_ncc(v: str) -> str:
    so = re.sub(r"[ .]", "", v)
    if not re.fullmatch(r"0[0-9]{9,10}", so):              # máy bàn có thể 11 số
        raise ValueError("Số điện thoại gồm 10 hoặc 11 số, bắt đầu bằng 0")
    return so


Sdt = Annotated[str, AfterValidator(_kiem_sdt)]
SdtNhaCungCap = Annotated[str, AfterValidator(_kiem_sdt_ncc)]


def che_sdt(sdt: str | None) -> str | None:
    """NFR-10: trừ chủ quán, nhân viên chỉ thấy số điện thoại khách đã che một phần."""
    return sdt[:4] + "***" + sdt[-3:] if sdt else sdt


def kiem_khoang_ngay(tu_ngay: str | None, den_ngay: str | None) -> None:
    """Khoảng ngày ngược thì báo lỗi, không trả danh sách rỗng (dễ hiểu nhầm là không có dữ liệu)."""
    if tu_ngay and den_ngay and tu_ngay > den_ngay:
        from .loi import khong_hop_le
        raise khong_hop_le("Từ ngày phải trước hoặc bằng đến ngày", [{"truong": "tuNgay", "message": "Sau đến ngày"}])


def tuoi(ngay_sinh: str, hom_nay: str) -> int:
    a, b = date.fromisoformat(ngay_sinh), date.fromisoformat(hom_nay)
    return b.year - a.year - ((b.month, b.day) < (a.month, a.day))


def mau_like(tu_khoa: str) -> str:
    """Từ khóa người dùng gõ → mẫu LIKE, dùng kèm ESCAPE '\\': %, _ là ký tự thường."""
    return "%" + re.sub(r"([\\%_])", r"\\\1", tu_khoa) + "%"


def _chuan_ma_lo(v):
    return v.strip().upper() if isinstance(v, str) else v


# Mã lô viết hoa, bỏ khoảng trắng thừa để một lô không thành hai mã (CHECK trên lo_hang, KT-25)
MaLo = Annotated[str, BeforeValidator(_chuan_ma_lo), Field(min_length=1, max_length=40)]
