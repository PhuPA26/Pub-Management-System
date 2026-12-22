"""P0. Quyền mở màn: 10 loại tài khoản × 78 màn, và khách chưa đăng nhập (BFD §3, QT-NV-01, QT-NV-07).

Bảng quyền chép độc lập từ docs/survey/bfd-phan-ra-chuc-nang.md ở ho_tro/quyen_bfd.py, không đọc từ mã giao diện.
"""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import expect

from ho_tro.nghiep_vu import (BAR, BEP, BEP_TRUONG, CHAM_CONG, CHU_QUAN, KHO, NHAN_VIEN, PHUC_VU_T1, QUAN_LY_B, THU_NGAN_TT)
from ho_tro.quyen_bfd import CONG_KHAI, QUYEN, TAT_CA
from pages.khung import Khung

VAI = {"chuquan": CHU_QUAN, "quanly": QUAN_LY_B, "beptruong": BEP_TRUONG, "nhanvien": NHAN_VIEN, "thungan": THU_NGAN_TT,
       "phucvu": PHUC_VU_T1, "bep": BEP, "bar": BAR, "kho": KHO, "chamcong": CHAM_CONG}
NOI_BO = [c for c in TAT_CA if c not in CONG_KHAI]


def _mo(page, ma: str) -> str:
    """Mở màn, trả 'chan', 'dang-nhap' hoặc 'mo' theo điều người dùng thấy."""
    page.goto("/man-hinh/" + ma.replace(".", "-"))
    chan = page.get_by_role("heading", name="Không có quyền mở màn này")
    can_dn = page.get_by_role("heading", name="Cần đăng nhập", exact=True)
    noi_dung = page.locator("h1, .content, .tab-body, .kds, .kiosk")
    expect(chan.or_(can_dn).or_(noi_dung).first).to_be_visible()
    return "chan" if chan.is_visible() else "dang-nhap" if can_dn.is_visible() else "mo"


@pytest.mark.parametrize("vai", VAI)
def test_man_ngoai_quyen_bi_chan(phien, vai):
    page = phien(VAI[vai])
    lot = [ma for ma in NOI_BO if ma not in QUYEN[vai] and _mo(page, ma) != "chan"]
    assert not lot, f"{vai} mở được màn không thuộc quyền: {lot}"


NHANH = [(v, n) for v in VAI for n in sorted({ma.rpartition(".")[0] for ma in QUYEN[v]})]


@pytest.mark.parametrize("vai,nhanh", NHANH, ids=[f"{v}-{n}" for v, n in NHANH])
def test_man_trong_quyen_mo_duoc_va_tai_du_lieu(phien, vai, nhanh):
    """Màn được phép phải tải xong dữ liệu, không hiện lỗi quyền hay lỗi máy chủ."""
    page = phien(VAI[vai])
    hong = []
    for ma in sorted(m for m in QUYEN[vai] if m.startswith(nhanh + ".")):
        if _mo(page, ma) != "mo":
            hong.append(f"{ma}: bị chặn")
            continue
        page.wait_for_load_state("networkidle") if ma not in ("F1.2.4", "F1.2.1") else None
        expect(page.get_by_text(re.compile("^Đang tải")), f"{ma} tải mãi không xong").to_have_count(0)
        loi = page.locator(".b-danger").filter(has_text=re.compile("quyền|không tải|không kết nối|lỗi", re.I))
        if loi.count():
            hong.append(f"{ma}: {loi.first.inner_text()}")
    assert not hong, f"{vai}:\n" + "\n".join(hong)


@pytest.mark.parametrize("vai", [v for v in VAI if v != "chamcong"])
def test_menu_chi_liet_ke_man_duoc_dung(phien, vai):
    page = phien(VAI[vai])
    page.goto("/man-hinh/" + sorted(QUYEN[vai])[0].replace(".", "-"))
    Khung(page).nut("Mở menu").click()
    muc = page.locator(".drawer-nav a.dw-i")
    expect(muc.first).to_be_visible()
    co = {re.search(r"F1-\d+-\d+", h)[0].replace("-", ".") for h in muc.evaluate_all("a => a.map(x => x.getAttribute('href'))")}
    assert co == QUYEN[vai]


def test_khach_chua_dang_nhap_khong_mo_duoc_man_noi_bo(phien):
    page = phien()
    lot = [ma for ma in NOI_BO if _mo(page, ma) != "dang-nhap"]
    assert not lot, lot


@pytest.mark.parametrize("ma", CONG_KHAI)
def test_man_cong_khai_mo_khong_can_tai_khoan(phien, ma):
    page = phien()
    page.goto("/man-hinh/" + ma.replace(".", "-"))
    expect(page.get_by_role("heading", name="Không có quyền mở màn này")).to_have_count(0)
    expect(page.locator("h1, h2").first).to_be_visible()


@pytest.mark.parametrize("duong_dan", ["/man-hinh/F1-9-1", "/man-hinh/F1-0-0", "/man-hinh/abc", "/khong-co-trang-nay"])
def test_duong_dan_khong_co_hien_trang_bao(phien, duong_dan):
    page = phien()
    page.goto(duong_dan)
    expect(page.locator("body")).to_contain_text(re.compile("không (tìm thấy|có|tồn tại)", re.I))
