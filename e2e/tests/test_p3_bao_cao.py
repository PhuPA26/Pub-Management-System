"""P3. Báo cáo doanh thu, món bán chạy, tồn kho, thất thoát, ra món và file Excel (F1.7.1 – 7.5; QT-BC-01 – 05).

Số đúng của ngày 14/11/2026 lấy từ docs/survey/forms/mau-05 và mục "Key invariants" của CLAUDE.md.
"""
from __future__ import annotations

import io
import re
from pathlib import Path

import openpyxl
import pytest
from playwright.sync_api import Page, expect

from ho_tro.nghiep_vu import CHU_QUAN, COCA, GA, KHO, PHUC_VU_T1, QUAN_LY_B, THU_NGAN_TT, BAR, TEN
from pages.co_so import Man, so

D15 = [{"gio": "2026-11-15 20:00:00", "ngay_vao_ca": "2026-11-15"}]
BIA_HOI = 9


class BaoCao(Man):
    def __init__(self, page: Page, ma: str):
        super().__init__(page)
        self.ma = ma

    def ngay(self, ngay: str) -> None:
        self.page.get_by_label("Ngày trong kỳ").fill(ngay)

    def ky(self, ten: str) -> None:
        self.page.locator(".toolbar .chip, .chips .chip").filter(has_text=re.compile(f"^{ten}$")).first.click()

    def tuy_chon(self, tu: str, den: str) -> None:
        self.ky("Tùy chọn")
        self.page.get_by_label("Từ ngày").fill(tu)
        self.page.get_by_label("Đến ngày").fill(den)

    def kpi(self, ten: str):
        return self.page.locator(".kpi").filter(has=self.page.get_by_text(ten, exact=True)).locator(".v")

    def excel(self):
        with self.page.expect_download() as d:
            self.nut("Xuất Excel").click()
        assert d.value.suggested_filename.endswith(".xlsx")
        ws = openpyxl.load_workbook(io.BytesIO(Path(d.value.path()).read_bytes())).active
        return [[c for c in r] for r in ws.iter_rows(values_only=True)]


@pytest.fixture
def bc(phien):
    def _mo(ma: str, nd=CHU_QUAN, ngay: str | None = "2026-11-14") -> BaoCao:
        b = BaoCao(phien(nd), ma).mo()
        if ngay:
            b.ngay(ngay)
        return b
    return _mo


# ------------------------------------------------------------------ F1.7.1
def test_doanh_thu_ngay_14_11_theo_mau_05(bc):
    b = bc("F1.7.1")
    expect(b.kpi("Doanh thu thuần")).to_have_text("48.650.000")
    pt = b.the("Theo phương thức thanh toán")
    for ten, tien in (("Tiền mặt", "19.200.000"), ("Chuyển khoản", "26.950.000"), ("Thẻ", "2.500.000"), ("Cộng", "48.650.000")):
        expect(pt).to_contain_text(re.compile(ten + ".*" + re.escape(tien), re.S))
    expect(b.page.get_by_text("Đã chốt 00:55")).to_be_visible()
    chan = b.page.locator("tfoot tr").first.locator("td")
    expect(chan).to_have_text(["Doanh thu thuần", "7.650.000", "41.000.000", "48.650.000"])


def test_ba_khu_cong_lai_bang_ca_quan(bc):
    b = bc("F1.7.1")
    dong = b.the("Theo khu vực").locator(".hbar")
    expect(dong).to_have_count(3)
    tong = sum(int(x.replace(".", "")) for x in dong.locator(".b").all_inner_texts())
    assert tong == 48_650_000


@pytest.mark.parametrize("ma,chu", [("F1.7.1", "Chưa có khoản thu nào trong kỳ."), ("F1.7.2", "Chưa bán món nào trong kỳ."), ("F1.7.5", "Chưa có món nào làm xong trong kỳ.")])
def test_ky_khong_co_so_lieu(bc, ma, chu):
    b = bc(ma, ngay="2026-08-01")
    expect(b.page.get_by_text(chu)).to_be_visible()
    if ma == "F1.7.1":
        expect(b.kpi("Doanh thu thuần")).to_have_text("0")


@pytest.mark.parametrize("ky,mong", [("Tuần", 48_650_000 + 5_377_000), ("Tháng", 48_650_000 + 5_377_000)])
def test_tuan_thang_bang_tong_cac_ngay(bc, nv, ky, mong):
    """Dữ liệu mẫu chỉ có doanh thu ngày 14/11 và 15/11 (tiệc VIP)."""
    assert nv.may.gt("SELECT sum(doanh_thu_thuan) FROM v_doanh_thu_ngay") == mong
    b = bc("F1.7.1")
    b.ky(ky)
    expect(b.kpi("Doanh thu thuần")).to_have_text(so(mong))


@pytest.mark.parametrize("tu,den,mong", [("2026-11-14", "2026-11-14", "48.650.000"), ("2026-11-14", "2026-11-15", "54.027.000"), ("2026-11-15", "2026-11-16", "5.377.000")],
                         ids=["mot-ngay", "hai-ngay", "bo-14"])
def test_khoang_tuy_chon_gom_ca_hai_dau(bc, tu, den, mong):
    b = bc("F1.7.1")
    b.tuy_chon(tu, den)
    expect(b.kpi("Doanh thu thuần")).to_have_text(mong)


@pytest.mark.parametrize("ma", ["F1.7.1", "F1.7.2", "F1.7.3", "F1.7.4", "F1.7.5"])
def test_khoang_nguoc_khong_xuat_duoc_va_noi_ro_vi_sao(bc, ma):
    b = bc(ma)
    b.tuy_chon("2026-11-15", "2026-11-14")
    expect(b.nut("Xuất Excel")).to_be_disabled()
    expect(b.page.get_by_text(re.compile("trước đến ngày|không hợp lệ|sau đến ngày|chọn (lại|khoảng)", re.I)).first).to_be_visible()


@pytest.mark.parametrize("may", D15, indirect=True, ids=["15-11"])
def test_thu_tien_sau_nua_dem_tinh_vao_ngay_kinh_doanh_truoc(bc, nv, may):
    """QT-BC-01: thu lúc 00:20 ngày 16/11 thuộc ngày kinh doanh 15/11."""
    o = nv.cho_thanh_toan("B05", {COCA: 5})
    nv.goi(QUAN_LY_B, "PUT", "/nhan-vien/dong-quan", {"ngayKd": "2026-11-15", "dong": [{"nhanVienId": 6, "viec": ["Thanh toán bàn cuối"]}]})
    may.dat_gio("2026-11-16 00:20:00")
    nv.tra(nv.lap_hd(o))
    b = bc("F1.7.1", ngay="2026-11-15")
    expect(b.kpi("Doanh thu thuần")).to_have_text(so(5_377_000 + 100_000))
    b.ngay("2026-11-16")
    expect(b.kpi("Doanh thu thuần")).to_have_text("0")


def test_excel_doanh_thu_khop_man(bc):
    b = bc("F1.7.1")
    expect(b.kpi("Doanh thu thuần")).to_have_text("48.650.000")
    o = [x for r in b.excel() for x in r]
    assert 7_650_000 in o and 41_000_000 in o               # doanh thu thuần ca A, ca B
    assert any(isinstance(x, str) and "Doanh thu" in x for x in o)      # chữ tiếng Việt còn nguyên


@pytest.mark.parametrize("ma,chu,gia_tri", [("F1.7.2", "Bia Hà Nội chai 450 ml", 186), ("F1.7.3", "Bia Hà Nội chai 450 ml", 172), ("F1.7.4", "Hoàn tiền", 150_000), ("F1.7.5", "Bếp", 17)])
def test_excel_cac_bao_cao_khac(bc, ma, chu, gia_tri):
    b = bc(ma)
    if ma == "F1.7.2":
        b.ky("Đồ uống")                                     # file Excel theo đúng bộ lọc đang xem
    expect(b.page.locator("tbody tr").first).to_be_visible()
    dong = [r for r in b.excel() if chu in r]
    assert dong and gia_tri in dong[0], dong


# ------------------------------------------------------------------ F1.7.2
def test_ban_chay_xep_theo_so_luong_va_doanh_thu(bc):
    """Bia Hà Nội bán 186 chai; trong Đồ uống xếp sau bia hơi 240 cốc."""
    b = bc("F1.7.2")
    b.ky("Đồ uống")
    expect(b.dong("Bia Hà Nội chai")).to_contain_text("186 chai")
    expect(b.dong().first).to_contain_text("Bia hơi")

    def cot(i):
        return [int(re.sub(r"\D", "", x.split("\n")[0])) for x in b.page.locator(f"tbody td:nth-child({i})").all_inner_texts()]
    sl = cot(4)
    assert sl == sorted(sl, reverse=True)
    b.page.locator(".seg").get_by_text("Theo doanh thu").click()
    b.ky("Tất cả")
    expect(b.dong("Gà rang muối")).to_be_visible()
    dt = cot(5)
    assert dt == sorted(dt, reverse=True)


@pytest.mark.parametrize("may", D15, indirect=True, ids=["15-11"])
def test_mon_huy_khong_vao_ban_chay(bc, nv):
    """QT-BC-02: gọi 2 gà, hủy 1 trước chế biến, trả tiền 1: báo cáo tăng đúng 1 đĩa (tiệc VIP mẫu đã có 4)."""
    b = bc("F1.7.2", ngay="2026-11-15")
    expect(b.dong(TEN[GA])).to_contain_text("4 đĩa")
    expect(b.dong(TEN[GA])).to_contain_text("684.000")
    o = nv.mo_ban("B05")
    d1 = nv.goi_mon(o, {GA: 1})[GA]
    d2 = nv.goi_mon(o, {GA: 1})[GA]
    nv.goi(PHUC_VU_T1, "POST", f"/order/dong/{d2}/huy", {"soLuong": 1, "lyDo": "Khách đổi ý"})
    nv.lam_xong(d1)
    nv.goi(PHUC_VU_T1, "POST", "/ban/B05/yeu-cau-thanh-toan")
    nv.tra(nv.lap_hd(o))
    b.mo()
    b.ngay("2026-11-15")
    expect(b.dong(TEN[GA])).to_contain_text("5 đĩa")
    expect(b.dong(TEN[GA])).to_contain_text("864.000")


# ------------------------------------------------------------------ F1.7.3
def test_ton_kho_14_11_va_cong_thuc_ton_cuoi(bc):
    """QT-BC-03: tồn cuối = đầu + nhập − bán − hủy ± điều chỉnh (+ khác). Bia 240 + 120 − 186 − 2 = 172."""
    b = bc("F1.7.3")
    d = b.dong("Bia Hà Nội chai").first
    expect(d.locator("td").nth(1)).to_have_text("240")
    expect(d.locator("td").nth(2)).to_have_text("120")
    expect(d.locator("td").nth(3)).to_have_text("186")
    expect(d.locator("td").nth(7)).to_have_text("172 chai")
    expect(b.dong("Tôm sú").first).to_contain_text("Chờ duyệt −0,6")

    def f(x):
        x = re.match(r"[−-]?[\d.,]+", x.strip())
        return float(x[0].replace(".", "").replace(",", ".").replace("−", "-")) if x else 0.0
    for r in b.page.locator(".tbl").first.locator("tbody tr").all():
        o = r.locator("td").all_inner_texts()
        dau, nhap, ban, huy, dc, khac, cuoi = (f(x) for x in o[1:8])
        assert dau + nhap - ban - huy + dc + khac == pytest.approx(cuoi, abs=0.0015), o


def test_loc_ton_kho(bc):
    b = bc("F1.7.3", KHO)
    expect(b.dong("Tôm sú").first).to_be_visible()
    b.page.locator(".chip").filter(has_text="Chờ duyệt chênh lệch").click()
    bang = b.page.locator(".tbl").first.locator("tbody tr")
    expect(bang).to_have_count(1)
    expect(bang).to_contain_text("Tôm sú")
    b.page.locator(".chip").filter(has_text="Tất cả").click()
    b.page.get_by_label("Tìm nguyên liệu").fill("khong-co-gi")
    expect(b.page.get_by_text("Không có nguyên liệu nào.")).to_be_visible()


# ------------------------------------------------------------------ F1.7.4
def test_that_thoat_chi_tiet_khop_tong_va_loc_nguoi_duyet(bc):
    b = bc("F1.7.4")
    khoan = b.page.locator(".tbl").first.locator("tbody tr")
    expect(khoan.filter(has_text="Chênh lệch chốt ca")).to_contain_text("−20.000")
    khoan.filter(has_text="Giảm giá ngoài chương trình").click()
    ct = b.the("Giảm giá ngoài chương trình").locator("tbody tr")
    expect(ct).to_have_count(3)
    assert sum(int(re.sub(r"\D", "", x)) for x in ct.locator("td:last-child").all_inner_texts()) == 420_000
    b.page.get_by_label("Người duyệt").select_option(label="Bùi Thanh Sơn")
    expect(khoan.filter(has_text="Hủy lô hết hạn")).to_contain_text("70.000")
    expect(khoan.filter(has_text="Giảm giá ngoài chương trình").locator("td").nth(1)).to_have_text("0")
    expect(b.page.get_by_text("Không có chứng từ nào trong kỳ.")).to_be_visible()


# ------------------------------------------------------------------ F1.7.5
@pytest.mark.parametrize("may", D15, indirect=True, ids=["15-11"])
@pytest.mark.parametrize("lech,tre", [(-1, 0), (1, 1)], ids=["trong-han", "qua-han"])
def test_tre_han_tinh_tu_sau_han_ra_mon(bc, nv, may, lech, tre):
    """QT-BC-05: bia hơi chuẩn 3 phút. Mốc lấy từ hạn đã ghi vì đồng hồ giả lập vẫn chạy từng giây."""
    d = nv.goi_mon(nv.mo_ban("B05"), {BIA_HOI: 1})[BIA_HOI]
    han = nv.may.gt("SELECT han_ra_mon FROM dong_order WHERE id = ?", (d,))
    may.dat_gio(nv.may.gt("SELECT datetime(?, ?)", (han, f"{lech:+d} seconds")))
    nv.lam_xong(d, BAR)
    xong = nv.may.gt("SELECT thoi_diem_xong FROM dong_order WHERE id = ?", (d,))
    assert (xong > han) == bool(tre), (han, xong)
    b = bc("F1.7.5", ngay="2026-11-15")
    o = b.the("Theo món").locator("tbody tr").filter(has_text="Bia hơi").locator("td")
    expect(o.nth(2)).to_have_text("1")
    expect(o.nth(4)).to_have_text(str(tre))


def test_mon_bi_chan_thu_kho_chi_thay_phan_nay(bc):
    b = bc("F1.7.5", KHO)
    expect(b.dong("Mực nướng sa tế")).to_contain_text("9")
    expect(b.dong("Mực nướng sa tế")).to_contain_text("Mực ống tươi")
    expect(b.page.get_by_text("Nơi làm")).to_have_count(0)
    expect(b.nut("Xuất Excel")).to_have_count(0)


@pytest.mark.parametrize("may", D15, indirect=True, ids=["15-11"])
def test_goi_mon_het_ton_ghi_vao_bao_cao(bc, nv):
    o = nv.mo_ban("B05")
    assert nv.goi(PHUC_VU_T1, "POST", f"/order/{o}/gui-mon", {"dong": [{"monId": 5, "soLuong": 1}]})["biChan"]
    b = bc("F1.7.5", ngay="2026-11-15")
    expect(b.dong("Mực nướng sa tế").locator("td").nth(1)).to_have_text("1")


def test_quan_ly_ca_khong_mo_duoc_bao_cao_that_thoat(nv):
    """F1.7.4 chỉ dành cho chủ quán; quyền kiểm ở máy chủ (NFR-01)."""
    nv.goi(QUAN_LY_B, "GET", "/bao-cao/that-thoat?ky=ngay&ngay=2026-11-14", ma=403)
    nv.goi(THU_NGAN_TT, "GET", "/bao-cao/doanh-thu?ky=ngay&ngay=2026-11-14", ma=403)
