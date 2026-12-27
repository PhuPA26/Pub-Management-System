"""Hằng, hàm dựng dữ liệu và hàm kiểm tra dùng chung cho bộ test API.

Kết quả mong đợi trong bộ test lấy từ docs/survey và docs/design, không lấy từ kết quả chạy của mã.
"""
from __future__ import annotations

import hashlib
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from app.chung import cau_hinh
from tests.conftest import (BEP_TRUONG, CHU_QUAN, MAY_BAR, MAY_BEP, MAY_CHAM_CONG, MAY_KHO, PHA_CHE, PHUC_VU, QLC_A, QLC_B,  # noqa: F401
                            THU_KHO)

TN_BAN, TN_TT = "may-thu-ngan@TB01#nv005", "may-thu-ngan@TB09#nv006"
NAM, MAI = "may-phuc-vu@TB02#nv007", "may-phuc-vu@TB03#nv010"
SDT_MAU = "0900000001"                  # khách mẫu id 1, 63 điểm, có voucher 1
MAT_KHAU_KHACH = "khach2026"            # mật khẩu thử, chỉ dùng cho khách do test tạo

LAU, GA, BIA = 7, 4, 8                  # lẩu thái 280.000, gà rang muối 180.000, bia Hà Nội 18.000


def mat_khau_mau() -> str:
    return cau_hinh.lay().mat_khau_mau


def pin_mau() -> str:
    return cau_hinh.lay().pin_mau


def hd(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# --------------------------------------------------------------------------------------------- kiểm tra phản hồi
def ok(r, ma: int = 200):
    assert r.status_code == ma, f"mong {ma}, nhận {r.status_code}: {r.text[:500]}"
    return r.json() if r.content else None


def loi(r, ma: int | tuple, ma_loi: str | None = None):
    """Phản hồi lỗi đúng mã HTTP, đúng thân {message, ma} và không lộ chi tiết kỹ thuật."""
    cac_ma = ma if isinstance(ma, tuple) else (ma,)
    assert r.status_code in cac_ma, f"mong {cac_ma}, nhận {r.status_code}: {r.text[:500]}"
    than = r.json()
    assert isinstance(than.get("message"), str) and than["message"], than
    assert than.get("ma"), than
    for tu in ("Traceback", "sqlite3", "SELECT ", "IntegrityError"):
        assert tu not in r.text, r.text
    if ma_loi:
        assert than["ma"] == ma_loi, than
    return than


# --------------------------------------------------------------------------------------------- dữ liệu trong CSDL
def chup(may, *bang: str) -> dict:
    """Băm nội dung từng bảng để khẳng định một thao tác bị chặn không để lại thay đổi nào."""
    from app.chung.ket_noi import mo_ket_noi
    conn = mo_ket_noi(may.duong_dan)
    try:
        ten = bang or [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY 1").fetchall()]
        ra = {}
        for t in ten:
            h = hashlib.sha256()
            for dong in conn.execute(f"SELECT * FROM {t} ORDER BY 1").fetchall():
                h.update(repr(tuple(dong)).encode())
            ra[t] = h.hexdigest()
        return ra
    finally:
        conn.close()


def khong_doi(may, truoc: dict) -> None:
    sau = chup(may, *truoc)
    khac = [t for t in truoc if truoc[t] != sau[t]]
    assert not khac, f"thao tác bị chặn nhưng các bảng sau đã đổi: {khac}"


def mot_gt(may, cau: str, tham_so=()):
    dong = may.sql(cau, tham_so)
    return next(iter(dong[0].values())) if dong else None


# --------------------------------------------------------------------------------------------- dựng nghiệp vụ
def mo_ban(may, ma: str = "B05", so_khach: int = 4, token: str = TN_BAN) -> int:
    return ok(may.post(token, f"/ban/{ma}/xep", {"soKhach": so_khach}))["order"]["id"]


def goi_mon(may, order_id: int, mon: dict[int, int], token: str = NAM) -> dict[int, int]:
    """Gọi món, trả {monId: dongOrderId}."""
    r = ok(may.post(token, f"/order/{order_id}/gui-mon", {"dong": [{"monId": m, "soLuong": s} for m, s in mon.items()]}))
    assert not r["biChan"], r["biChan"]
    return {d["monId"]: d["id"] for d in r["order"]["dong"]}


def lap_hd(may, order_id: int, than: dict | None = None) -> dict:
    return ok(may.post(TN_TT, f"/order/{order_id}/hoa-don", than), 201)[0]


def tra(may, h: dict, khoan: list[dict] | None = None, token: str = TN_TT):
    return may.post(token, f"/hoa-don/{h['id']}/thanh-toan",
                    {"phienBan": h["phienBan"], "khoan": khoan or [{"ma": "TM", "soTien": h["tongPhaiTra"]}]})


def nhan_dau_ca(may, so_tien: int = 2000000, token: str = TN_TT, quan_ly: str = QLC_B) -> None:
    """Quản lý ca giao tiền đầu ca, thu ngân xác nhận (QT-HD-07). Đã nhận rồi thì thôi."""
    x = ok(may.get(token, "/chot-ca/xem-truoc"))
    if x["dauCa"] is None:
        ok(may.put(quan_ly, f"/tien-dau-ca/{x['phanCaId']}", {"soTien": so_tien}))
        ok(may.post(token, f"/tien-dau-ca/{x['phanCaId']}/xac-nhan", {"soTien": so_tien}))


def ban_da_tra(may, ma: str = "B05", mon: dict[int, int] | None = None, than: dict | None = None,
               khoan: list[dict] | None = None) -> dict:
    """Mở bàn, gọi món, lập hóa đơn và thanh toán đủ. Trả hóa đơn đã thanh toán."""
    o = mo_ban(may, ma)
    goi_mon(may, o, mon or {BIA: 10})
    return ok(tra(may, lap_hd(may, o, than), khoan))


def khach_moi(may, sdt: str, ten: str = "Khách Thử", ngay_sinh: str | None = None) -> dict:
    """Khách tự đăng ký qua OTP. Trả {token, taiKhoan}."""
    otp = ok(may.client.post("/api/app-khach/otp", json={"sdt": sdt}))["maThu"]
    than = {"sdt": sdt, "maOtp": otp, "matKhau": MAT_KHAU_KHACH, "hoTen": ten, "dongYDieuKhoan": True}
    if ngay_sinh:
        than["ngaySinh"] = ngay_sinh
    return ok(may.client.post("/api/app-khach/dang-ky", json=than), 201)


def qr_khach(may, sdt: str = SDT_MAU) -> str:
    """Mã QR như app của khách hiển thị (đã ký)."""
    from app.chung.ket_noi import mo_ket_noi
    from app.khach_hang.dich_vu import ma_qr_thanh_vien
    conn = mo_ket_noi(may.duong_dan)
    try:
        return ma_qr_thanh_vien(dict(conn.execute("SELECT * FROM tai_khoan_khach WHERE sdt = ?", (sdt,)).fetchone()))
    finally:
        conn.close()


def dang_nhap(may, ten: str, mk: str | None = None):
    return may.client.post("/api/auth/dang-nhap", json={"tenDangNhap": ten, "matKhau": mk or mat_khau_mau()})


def dong_thoi(*viec) -> list:
    """Chạy các hàm cùng lúc, trả kết quả theo thứ tự truyền vào."""
    rao = Barrier(len(viec))

    def chay(f):
        rao.wait()
        return f()

    with ThreadPoolExecutor(len(viec)) as tp:
        return list(tp.map(chay, viec))


# --------------------------------------------------------------------------------------------- liệt kê route
def cac_route() -> list[tuple[str, str, set[str]]]:
    """(method, đường dẫn đã thay tham số bằng 1, tên các dependency) của mọi endpoint trong app."""
    import re

    from fastapi.routing import APIRoute

    from app.main import tao_app

    def trai(ds):
        for x in ds:
            if hasattr(x, "original_router"):
                yield from trai(x.original_router.routes)
            elif isinstance(x, APIRoute):
                yield x

    def ten(dep):
        ra = set()
        for d in dep.dependencies:
            ra |= {getattr(d.call, "__name__", "")} | ten(d)
        return ra

    def thay(duong_dan):
        return re.sub(r"\{([^}]+)\}", lambda m: "2026-11-14" if "ngay" in m[1] else "1", duong_dan)

    return [(m, thay(r.path), ten(r.dependant)) for r in trai(tao_app().routes) for m in sorted(r.methods)]
