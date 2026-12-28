"""P0 – Ma trận 401 và 403.

Danh sách vai trò được phép viết tay theo README.md mục 5 (bảng Có / Không có của từng hệ thống con), QT-NV-01, QT-NV-04,
QT-NV-06, QT-NV-07. Không suy ra từ mã nguồn.
"""
from __future__ import annotations

import pytest

from tests.api.tien_ich import (BEP_TRUONG, CHU_QUAN, MAY_BAR, MAY_BEP, MAY_CHAM_CONG, MAY_KHO, NAM, PHA_CHE, PHUC_VU, QLC_B,
                                THU_KHO, TN_BAN, TN_TT, cac_route, chup, khong_doi, loi,
                                mot_gt)

ROUTE = cac_route()
CAN_TOKEN = [(m, p) for m, p, d in ROUTE if d & {"nguoi_goi", "khach_goi"}]
NHAN_VIEN = [(m, p) for m, p, d in ROUTE if "nguoi_goi" in d]
KHACH = [(m, p) for m, p, d in ROUTE if "khach_goi" in d]

CONG_KHAI = {   # các endpoint được phép không cần token: đăng nhập, app khách (QT-KQ-07, QT-KQ-08), ảnh món, đồng hồ
    ("POST", "/auth/dang-nhap"), ("POST", "/auth/may"), ("GET", "/he-thong/dong-ho"), ("GET", "/tep/anh/1"),
    ("GET", "/tep/anh/decor/1"),
    ("POST", "/app-khach/otp"), ("POST", "/app-khach/dang-ky"), ("POST", "/app-khach/dang-nhap"),
    ("POST", "/app-khach/quen-mat-khau"), ("GET", "/app-khach/khu-vuc"), ("GET", "/app-khach/thuc-don"),
    ("POST", "/app-khach/dat-ban"), ("POST", "/app-khach/dat-ban/tra-cuu"), ("POST", "/app-khach/dat-ban/1/huy"),
    ("GET", "/app-khach/ban/1"), ("POST", "/app-khach/ban/1/goi-mon"), ("POST", "/app-khach/ban/1/dong/1/huy"),
    ("POST", "/app-khach/ban/1/goi-thanh-toan"), ("POST", "/app-khach/ban/1/huy-goi-thanh-toan"),
}


def _id(x):
    return f"{x[0]} {x[1]}" if isinstance(x, tuple) else str(x)


def _goi(may, m, p, headers=None):
    return may.client.request(m, "/api" + p, headers=headers or {}, **({"json": {}} if m != "GET" else {}))


# ------------------------------------------------------------------------------------------------- 401
def test_khong_co_endpoint_cong_khai_ngoai_danh_sach():
    thua = {(m, p) for m, p, d in ROUTE if not d & {"nguoi_goi", "khach_goi"}} - CONG_KHAI
    assert not thua


@pytest.mark.parametrize("dau", [None, "", "Bearer", "Bearer ", "Basic bnYwMDE6eA==", "Bearer rac", "Bearer a.b",
                                 "Bearer ..", "Bearer eyJrIjoibnYifQ."],
                         ids=["khong-header", "rong", "chi-bearer", "bearer-trong", "basic", "rac", "a.b", "hai-cham", "khong-ky"])
def test_moi_endpoint_can_token_tra_401(may_that_chung, dau):
    truoc = chup(may_that_chung)
    sai = []
    for m, p in CAN_TOKEN:
        r = _goi(may_that_chung, m, p, {} if dau is None else {"Authorization": dau})
        if r.status_code != 401 or not r.json().get("ma"):
            sai.append((m, p, r.status_code))
    assert not sai
    khong_doi(may_that_chung, truoc)


def test_token_ky_tu_ngoai_ascii_tra_401(may_that_chung):
    """Chữ ký có byte ngoài ASCII vẫn là token sai: 401, không phải 500."""
    r = may_that_chung.client.get("/api/auth/toi", headers={"Authorization": b"Bearer abc.\xe9\xe8"})
    loi(r, 401)


# ------------------------------------------------------------------------------------------------- 403
VAI = {"CQ": CHU_QUAN, "QLC": QLC_B, "BT": BEP_TRUONG, "PC": PHA_CHE, "TK": THU_KHO, "PV": PHUC_VU, "TNB": TN_BAN, "TNT": TN_TT,
       "MPV": NAM, "MK": MAY_KHO, "MB": MAY_BEP, "MBAR": MAY_BAR, "MCC": MAY_CHAM_CONG}

# (method, đường dẫn, vai trò được phép)
QUYEN = [
    # tiền: chỉ thu ngân thanh toán thu tiền; quản lý ca và chủ quán duyệt (README 5.1, 5.4; QT-HD-02, 05, 11)
    ("POST", "/order/1/hoa-don", "TNT"), ("POST", "/hoa-don/1/huy", "TNT"), ("POST", "/hoa-don/1/thanh-toan", "TNT"),
    ("POST", "/order/1/de-nghi-giam-gia", "TNT"), ("POST", "/hoa-don/1/hoan-tien", "TNT"),
    ("POST", "/yeu-cau-decor/1/thu-coc", "TNT"), ("POST", "/phieu-thu-coc/1/hoan-coc", "TNT"),
    ("GET", "/hoa-don", "TNT TNB QLC CQ"), ("GET", "/hoa-don/1", "TNT TNB QLC CQ"), ("GET", "/hoa-don/1/uu-dai", "TNT TNB QLC CQ"),
    ("GET", "/hoan-tien", "TNT TNB QLC CQ"), ("GET", "/hoan-coc", "TNT TNB QLC CQ"), ("GET", "/coc/cho-thu", "TNT TNB QLC CQ"),
    ("GET", "/thu-ngan/ban-cho-thanh-toan", "TNT TNB QLC CQ"),
    ("GET", "/giam-gia", "QLC CQ"), ("POST", "/giam-gia/1/duyet", "QLC CQ"), ("POST", "/giam-gia/1/tu-choi", "QLC CQ"),
    ("POST", "/hoan-tien/1/duyet", "QLC CQ"), ("POST", "/hoan-tien/1/tu-choi", "QLC CQ"),
    ("POST", "/hoan-tien/1/chi", "TNT"),
    ("GET", "/tien-dau-ca", "QLC CQ"), ("PUT", "/tien-dau-ca/1", "QLC CQ"), ("POST", "/tien-dau-ca/1/xac-nhan", "TNT TNB"),
    ("POST", "/hoan-coc/1/duyet", "QLC CQ"), ("POST", "/hoan-coc/1/tu-choi", "QLC CQ"),
    ("POST", "/chot-ca", "TNT TNB"), ("PUT", "/chot-ca/1", "TNT TNB"), ("GET", "/chot-ca/xem-truoc", "TNT TNB"),
    ("POST", "/chot-ca/1/nhan", "QLC CQ"), ("POST", "/chot-ca/1/tra-lai", "QLC CQ"),
    ("POST", "/chuong-trinh-giam-gia", "CQ"), ("PATCH", "/chuong-trinh-giam-gia/1", "CQ"),
    ("POST", "/phu-thu", "CQ"), ("PATCH", "/phu-thu/1", "CQ"), ("PUT", "/ngay-le", "CQ"), ("DELETE", "/ngay-le/2026-11-14", "CQ"),
    # bàn: thu ngân phụ trách bàn (bàn thường) và quản lý ca (VIP) (QT-BG-01)
    ("POST", "/ban/B01/xep", "TNB QLC"), ("POST", "/ban/B01/chuyen", "TNB QLC"), ("POST", "/ban/B01/gop", "TNB QLC"),
    ("POST", "/ban/yeu-cau-vip", "TNB"), ("POST", "/ban/B01/tach", "TNB QLC"), ("POST", "/dat-ban", "TNB"), ("POST", "/dat-phong", "QLC"),
    ("PATCH", "/dat-ban/1", "TNB QLC"), ("POST", "/dat-ban/1/xac-nhan", "TNB QLC"), ("POST", "/dat-ban/1/huy", "TNB QLC"),
    ("PUT", "/yeu-cau-decor/1", "QLC"), ("PUT", "/decor/viec/1/phan-cong", "QLC"), ("POST", "/decor/viec/1/hoan-tat", "QLC"),
    ("POST", "/decor/goi", "CQ"), ("POST", "/decor/phu-kien", "CQ"), ("POST", "/decor/phu-kien-cho-duyet/1/duyet", "CQ"),
    # gọi món, bếp
    ("POST", "/order/1/gui-mon", "MPV QLC"), ("POST", "/order/dong/1/huy", "MPV QLC"),
    ("POST", "/order/dong/1/khach-tra-mon", "MPV QLC"), ("POST", "/ban/B01/khach-di", "MPV TNB QLC"),
    ("POST", "/ban/B01/khach-bo-ve", "MPV TNB TNT"), ("GET", "/khach-bo-ve/cho-duyet", "QLC"),
    ("POST", "/khach-bo-ve/1/duyet", "QLC"), ("POST", "/khach-bo-ve/1/tu-choi", "QLC"),
    ("GET", "/huy-mon/cho-duyet", "QLC"), ("POST", "/huy-mon/1/duyet", "QLC"), ("POST", "/huy-mon/1/tu-choi", "QLC"),
    ("GET", "/bep/phieu", "MB MBAR"), ("POST", "/bep/dong/1/bat-dau", "MB MBAR"), ("POST", "/bep/dong/1/xong", "MB MBAR"),
    # dữ liệu cá nhân nhân viên (README 5.1)
    ("GET", "/nhan-vien/ho-so", "CQ"), ("GET", "/nhan-vien/ho-so/7", "CQ"), ("GET", "/nhan-vien/ho-so/7/cccd", "CQ"),
    ("POST", "/nhan-vien/ho-so", "CQ"), ("PATCH", "/nhan-vien/ho-so/7", "CQ"),
    ("GET", "/nhan-vien/bang-cong", "QLC CQ"), ("GET", "/nhan-vien/bang-cong/7", "QLC CQ"),
    ("GET", "/nhan-vien/dang-ky-ca", "QLC CQ"), ("GET", "/nhan-vien/lich-ca", "QLC CQ"),
    ("POST", "/nhan-vien/lich-ca", "QLC"), ("POST", "/nhan-vien/lich-ca/1/duyet", "CQ"), ("POST", "/nhan-vien/lich-ca/1/tra-lai", "CQ"),
    ("GET", "/nhan-vien/thay-ca", "QLC CQ"), ("POST", "/nhan-vien/thay-ca", "QLC CQ"),
    ("POST", "/nhan-vien/dieu-chuyen", "QLC"), ("POST", "/nhan-vien/cham-cong/1/bo-sung", "QLC"),
    ("POST", "/nhan-vien/cham-cong", "MCC"), ("PUT", "/nhan-vien/dong-quan", "QLC"),
    # khách hàng (NFR-10)
    ("GET", "/khach-hang", "QLC CQ"), ("GET", "/khach-hang/1", "QLC CQ"), ("GET", "/khach-hang/tra-cuu", "TNT TNB QLC"),
    ("POST", "/khach-hang/tao-nhanh", "TNT TNB QLC"), ("POST", "/khach-hang/1/khoa", "CQ"), ("POST", "/khach-hang/1/mo-khoa", "CQ"),
    ("GET", "/khach-hang/bao-cao", "CQ"), ("GET", "/chinh-sach-diem", "CQ"), ("POST", "/chinh-sach-diem", "CQ"),
    ("POST", "/chinh-sach-diem/1/ban-hanh", "CQ"), ("POST", "/mau-voucher", "CQ"), ("PATCH", "/mau-voucher/1", "CQ"),
    ("POST", "/dot-phat", "CQ"), ("POST", "/dot-phat/1/phat", "CQ"),
    # kho
    ("POST", "/kho/nguyen-lieu", "MK"), ("PATCH", "/kho/nguyen-lieu/1", "MK"), ("POST", "/kho/nha-cung-cap", "MK"),
    ("POST", "/kho/phieu-nhap", "MK"), ("POST", "/kho/phieu-nhap/1/nhap-kho", "MK"), ("DELETE", "/kho/phieu-nhap/1", "MK"),
    ("POST", "/kho/phieu-nhap/1/xac-nhan-nhan", "MB MBAR"),
    ("POST", "/kho/kiem-ke/dong/1/duyet", "QLC CQ"), ("POST", "/kho/kiem-ke/dong/1/tu-choi", "QLC CQ"),
    ("POST", "/kho/phieu-dieu-chinh", "MK"), ("POST", "/kho/phieu-dieu-chinh/1/ghi-so", "MK"),
    ("GET", "/kho/ton-kho", "MK QLC CQ"), ("GET", "/kho/the-kho", "MK CQ"),
    # thực đơn, giá, định mức
    ("POST", "/thuc-don/mon", "QLC CQ"), ("PATCH", "/thuc-don/mon/1", "QLC CQ"), ("POST", "/thuc-don/mon/1/ngung-kinh-doanh", "CQ"),
    ("POST", "/thuc-don/phieu-ban-hanh-gia", "CQ"), ("POST", "/thuc-don/phieu-ban-hanh-gia/1/ban-hanh", "CQ"),
    ("DELETE", "/thuc-don/phieu-ban-hanh-gia/1", "CQ"), ("POST", "/thuc-don/mon/1/dinh-muc/ban-moi/duyet", "CQ"),
    ("PUT", "/thuc-don/mon/1/dinh-muc/ban-moi", "BT CQ"), ("POST", "/thuc-don/mon/1/tam-ngung", "QLC BT"),
    # báo cáo
    ("GET", "/bao-cao/doanh-thu", "QLC CQ"), ("GET", "/bao-cao/mon-ban-chay", "QLC CQ"), ("GET", "/bao-cao/ton-kho", "CQ MK"),
    ("GET", "/bao-cao/that-thoat", "CQ"), ("GET", "/bao-cao/that-thoat/chi-tiet", "CQ"),
    ("PUT", "/bao-cao/bao-cao-ngay/2026-11-14/ghi-chu", "QLC"), ("POST", "/bao-cao/bao-cao-ngay/2026-11-14/chot", "QLC"),
    ("GET", "/he-thong/viec-tu-dong", "CQ"), ("POST", "/he-thong/viec-tu-dong/khach_hang.xet_hang/chay", "CQ"),
]


def test_bang_quyen_tro_dung_endpoint_co_that():
    """Bảng quyền viết tay phải khớp route thật, nếu không 403 sẽ bị thay bằng 404 mà không ai biết."""
    import re
    mau = [(m, re.compile("^" + re.sub(r"\\\{[^}]+\\\}|\{[^}]+\}", "[^/]+", p) + "$")) for m, p in _route_goc()]
    thieu = [(m, p) for m, p, _ in QUYEN if not any(m == a and b.match(p) for a, b in mau)]
    assert not thieu


def _route_goc():
    from app.main import tao_app
    return [(m.upper(), p.removeprefix("/api")) for p, ds in tao_app().openapi()["paths"].items() for m in ds]


@pytest.mark.parametrize("m,p,duoc", QUYEN, ids=[f"{m} {p}" for m, p, _ in QUYEN])
def test_403_voi_moi_vai_khong_duoc_phep(may_chung, m, p, duoc):
    truoc = chup(may_chung) if m != "GET" else None
    sai = []
    for ten, token in VAI.items():
        r = _goi(may_chung, m, p, {"Authorization": f"Bearer {token}"}) if ten not in duoc.split() else None
        if r is not None and (r.status_code != 403 or r.json().get("ma") != "KHONG_DU_QUYEN"):
            sai.append((ten, r.status_code, r.text[:120]))
    assert not sai
    if truoc:
        khong_doi(may_chung, truoc)


@pytest.mark.parametrize("p,duoc", [(p, d) for m, p, d in QUYEN if m == "GET"], ids=[p for m, p, _ in QUYEN if m == "GET"])
def test_vai_duoc_phep_doc_duoc(may_chung, p, duoc):
    """Vai trò có quyền không bị chặn nhầm: kết quả không phải 401, 403 hay 500."""
    sai = [(v, r.status_code) for v in duoc.split() if (r := may_chung.get(VAI[v], p)).status_code in (401, 403, 500)]
    assert not sai


def test_quan_tri_chi_chu_quan(may_chung):
    """Mọi endpoint /quan-tri chỉ chủ quán vào được (README 5.1)."""
    truoc = chup(may_chung)
    sai = [(m, p, ten, r.status_code) for m, p in NHAN_VIEN if p.startswith("/quan-tri") for ten, tk in VAI.items() if ten != "CQ"
           and (r := _goi(may_chung, m, p, {"Authorization": f"Bearer {tk}"})).status_code != 403]
    assert not sai
    khong_doi(may_chung, truoc)


# ------------------------------------------------------------------------------------------------- vai trò theo ca (QT-NV-04)
def test_quan_ly_ca_ngoai_ca_bi_chan(may):
    """Quản lý ca A (06:00–15:00… theo lịch) không duyệt được việc trong ca B."""
    from tests.api.tien_ich import QLC_A
    loi(may.post(QLC_A, "/giam-gia/1/duyet"), 403)
    loi(may.get(QLC_A, "/huy-mon/cho-duyet"), 403)


def test_quan_ly_ca_chua_cham_cong_bi_chan(may):
    ngay = mot_gt(may, "SELECT min(ngay) FROM v_phan_ca_khung_gio WHERE nhan_vien_id = 2 AND ngay > '2026-11-14'")
    bat_dau = mot_gt(may, "SELECT bat_dau FROM v_phan_ca_khung_gio WHERE nhan_vien_id = 2 AND ngay = ?", (ngay,))
    may.dat_gio(bat_dau[:11] + "18:00:00")
    r = loi(may.get(QLC_B, "/huy-mon/cho-duyet"), 403)
    assert "chấm công" in r["message"]


def test_thu_ngan_het_ca_khong_thu_tien_duoc(may):
    may.dat_gio("2026-11-15 04:00:00")
    loi(may.post(TN_TT, "/hoa-don/1/thanh-toan", {"phienBan": 1, "khoan": [{"ma": "TM", "soTien": 1}]}), 403)


def test_chu_quan_khong_can_ca(may):
    may.dat_gio("2026-11-15 04:00:00")
    assert may.get(CHU_QUAN, "/quan-tri/tai-khoan").status_code == 200


@pytest.mark.parametrize("token", ["may-thu-ngan@TB01", "may-thu-ngan"], ids=["chua-co-nguoi-truc", "khong-thiet-bi"])
def test_may_chua_co_nguoi_truc_khong_thu_tien(may, token):
    """QT-NV-07: máy chưa có người trực thì không thao tác nghiệp vụ được."""
    from app.chung.ket_noi import mo_ket_noi
    conn = mo_ket_noi(may.duong_dan)
    conn.execute("UPDATE luot_truc_may SET gio_giao = '2026-11-14 19:59:00' WHERE gio_giao IS NULL")
    conn.close()
    loi(may.post(token, "/order/1/hoa-don"), 403)
    loi(may.get(token, "/hoa-don"), 403)
