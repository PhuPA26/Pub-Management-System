"""P2. Thực đơn: nhóm món, món, giá bán, định mức, tình trạng bán (F1.3.1 – 3.5; QT-TD-01 – 03)."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from ho_tro.nghiep_vu import BEP_TRUONG, BIA, CHU_QUAN, GA, NGO, PHUC_VU_T1, QUAN_LY_B, TEN
from pages.co_so import Man


def _man(page: Page, ma: str, ts: str = "") -> Man:
    m = Man(page)
    m.ma = ma
    return m.mo(ts)


@pytest.fixture
def qr(phien, nv):
    """Thực đơn khách thấy khi quét mã ở bàn B05."""
    nv.mo_ban("B05")

    def _mo() -> Man:
        m = _man(phien(None), "F1.8.5", "?ban=" + nv.ma_qr("B05"))
        expect(m.page.locator(".chip").first).to_be_visible()
        return m
    return _mo


# ------------------------------------------------------------------ F1.3.1
def test_doi_thu_tu_va_an_nhom_khach_thay_ngay(phien, qr):
    m = _man(phien(CHU_QUAN), "F1.3.1")
    m.nut("Đưa Món chính lên").click()
    expect(m.dong().first).to_contain_text("Món chính")
    m.page.get_by_role("switch", name="Hiện Bia trên app").click()
    m.bao("Đã ẩn Bia")
    k = qr()
    ten = [x.strip() for x in k.page.locator(".chip").all_inner_texts()]
    assert ten.index("Món chính") < ten.index("Món nhắm") and "Bia" not in ten


@pytest.mark.parametrize("ma,ten,loi", [("MOI", "Món nhắm", "Đã có nhóm món"), ("NHAM", "Nhóm khác", ".")], ids=["trung-ten", "trung-ma"])
def test_them_nhom_trung(phien, nv, ma, ten, loi):
    m = _man(phien(CHU_QUAN), "F1.3.1")
    m.nut("Thêm nhóm món").click()
    h = m.hop()
    expect(h.get_by_role("button", name="Lưu", exact=True)).to_be_disabled()
    m.dien("Mã nhóm", ma, h)
    m.dien("Tên nhóm", ten, h)
    m.nut("Lưu", h).click()
    m.bao_loi(re.compile(loi))
    assert nv.dem("nhom_mon") == 9


def test_nhom_con_mon_khong_ngung_duoc(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.3.1")
    m.dong("Món nhắm").get_by_role("button", name="Ngừng dùng").click()
    m.bao_loi("Chuyển các món sang nhóm khác")
    m.nut("Thêm nhóm món").click()
    m.dien("Mã nhóm", "TAM", m.hop())
    m.dien("Tên nhóm", "Nhóm tạm", m.hop())
    m.nut("Lưu", m.hop()).click()
    m.bao("Đã lưu nhóm Nhóm tạm")
    m.dong("Nhóm tạm").get_by_role("button", name="Ngừng dùng").click()
    m.bao("Đã ngừng dùng Nhóm tạm")


# ------------------------------------------------------------------ F1.3.2 + F1.3.3
def test_mon_moi_chi_ban_duoc_sau_khi_ban_hanh_gia(phien, nv, may, qr):
    m = _man(phien(CHU_QUAN), "F1.3.2")
    m.nut("Thêm món").click()
    luu = m.nut("Lưu món")
    m.dien("Mã món", "M099")
    m.dien("Tên món", "Đậu hũ E2E")
    expect(luu).to_be_disabled()                           # chưa chọn nhóm
    m.dien("Nhóm món", "Món nhắm")
    m.dien("Thời gian chuẩn", 0)
    expect(luu).to_be_disabled()
    m.dien("Thời gian chuẩn", 10)
    m.page.get_by_role("switch", name="Trừ kho theo định mức").click()
    luu.click()
    m.bao("Đã thêm món")
    k = qr()
    expect(k.page.locator(".dish").first).to_be_visible()
    expect(k.page.get_by_text("Đậu hũ E2E")).to_have_count(0)
    mon = nv.may.gt("SELECT id FROM mon WHERE ma = 'M099'")
    g = _man(m.page, "F1.3.3", f"?mon={mon}")
    _ban_hanh(g, "Đậu hũ E2E", 45_000, "20:01")
    may.dat_gio("2026-11-14 20:01:30")
    k.page.reload()
    expect(k.page.locator(".dish").filter(has_text="Đậu hũ E2E")).to_contain_text("45.000 đ")


def test_trung_ma_mon(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.3.2")
    m.nut("Thêm món").click()
    m.dien("Mã món", "M021")
    m.dien("Tên món", "Trùng mã")
    m.dien("Nhóm món", "Món nhắm")
    m.nut("Lưu món").click()
    m.bao_loi(re.compile("."))
    assert nv.dem("mon", "ten = 'Trùng mã'") == 0


def test_ngung_kinh_doanh_khi_con_dong_dang_lam(phien, nv, qr):
    k = qr()
    o = nv.may.gt("SELECT max(id) FROM don_goi_mon")
    d = nv.goi_mon(o, {GA: 1})[GA]
    m = _man(phien(CHU_QUAN), "F1.3.2", f"?id={GA}")
    m.nut("Ngừng kinh doanh").last.click()
    m.xac_nhan("Ngừng kinh doanh", "Đổi thực đơn")
    m.bao_loi("Món còn dòng đang chờ hoặc đang chế biến")
    nv.lam_xong(d)
    m.xac_nhan("Ngừng kinh doanh")
    m.bao("Đã ngừng kinh doanh " + TEN[GA])
    k.page.reload()
    k.page.locator(".chip").filter(has_text="Món chính").click()
    expect(k.page.get_by_text("Bò lúc lắc")).to_be_visible()
    expect(k.page.locator(".dish").filter(has_text=TEN[GA])).to_have_count(0)


def test_quan_ly_ca_khong_ngung_kinh_doanh_duoc(phien):
    m = _man(phien(QUAN_LY_B), "F1.3.2", f"?id={GA}")
    expect(m.page.get_by_role("heading", name=TEN[GA])).to_be_visible()
    expect(m.page.locator(".card-f").get_by_role("button", name="Ngừng kinh doanh")).to_have_count(0)
    expect(m.page.get_by_role("switch", name="Ẩn khỏi Bán chạy")).to_be_disabled()


def _de_xuat(phien) -> None:
    b = _man(phien(BEP_TRUONG), "F1.3.2", f"?id={GA}")
    b.nut("Rút lại đề xuất").click()                        # dữ liệu mẫu có sẵn đề xuất 20 → 22 phút
    b.bao("Đã rút đề xuất")
    gui = b.nut("Gửi chủ quán duyệt")
    b.dien("Số phút đề xuất", 20)
    b.dien("Lý do", "Trễ hạn nhiều dòng")
    expect(gui).to_be_disabled()                           # bằng thời gian hiện tại
    b.dien("Số phút đề xuất", 0)
    expect(gui).to_be_disabled()
    b.dien("Số phút đề xuất", 25)
    gui.click()
    b.bao("Đã gửi chủ quán duyệt")


@pytest.mark.parametrize("duyet", [True, False], ids=["duyet", "tu-choi"])
def test_de_xuat_thoi_gian_chuan(phien, nv, duyet):
    _de_xuat(phien)
    c = _man(phien(CHU_QUAN), "F1.3.2", f"?id={GA}")
    if duyet:
        c.nut("Duyệt 25 phút").click()
        c.bao("Đã duyệt thời gian chuẩn 25 phút")
    else:
        c.nut("Từ chối").click()
        expect(c.hop().get_by_role("button", name="Từ chối", exact=True)).to_be_disabled()
        c.xac_nhan("Từ chối", "Thêm người đứng bếp")
        c.bao("Đã từ chối đề xuất")
    assert nv.may.gt("SELECT thoi_gian_chuan_phut FROM mon WHERE id = ?", (GA,)) == (25 if duyet else 20)


def _ban_hanh(g: Man, ten: str, gia: int, gio: str, ngay: str = "2026-11-14") -> None:
    g.dien("Hiệu lực từ ngày", ngay)
    g.dien("Giờ", gio)
    bh = g.nut("Ban hành phiếu")
    o = g.page.get_by_label("Giá mới " + ten)
    o.fill("0")
    g.dien("Lý do", "Giá nhập tăng")
    expect(bh).to_be_disabled()
    o.fill(str(gia))
    bh.click()
    g.xac_nhan("Ban hành")
    g.bao("Đã ban hành BHG-")


def test_gia_moi_chi_ap_cho_dong_goi_tu_gio_hieu_luc(phien, nv, may):
    """QT-TD-01: dòng gọi 20:04 giữ 18.000; dòng gọi từ 20:05 tính 19.000."""
    o = nv.ban_co_mon("B05", {BIA: 1})
    g = _man(phien(CHU_QUAN), "F1.3.3", f"?mon={BIA}")
    _ban_hanh(g, TEN[BIA], 19_000, "20:05")
    may.dat_gio("2026-11-14 20:04:00")
    nv.goi_mon(o, {BIA: 1})
    may.dat_gio("2026-11-14 20:05:00")
    nv.goi_mon(o, {BIA: 1})
    assert [d["gia_luc_goi"] for d in nv.may.sql("SELECT gia_luc_goi FROM dong_order WHERE don_goi_mon_id = ? ORDER BY id", (o,))] == [18_000, 18_000, 19_000]
    nv.goi(PHUC_VU_T1, "POST", "/ban/B05/yeu-cau-thanh-toan")
    assert nv.lap_hd(o)["tongPhaiTra"] == 55_000


def test_ban_hanh_gia_moc_da_qua(phien, nv):
    g = _man(phien(CHU_QUAN), "F1.3.3", f"?mon={BIA}")
    g.dien("Hiệu lực từ ngày", "2026-11-14")
    g.dien("Giờ", "19:59")
    g.dien("Lý do", "Lùi giờ")
    g.page.get_by_label("Giá mới " + TEN[BIA]).fill("19000")
    g.nut("Ban hành phiếu").click()
    g.xac_nhan("Ban hành")
    g.bao_loi("Ngày giờ hiệu lực phải sau bây giờ")
    assert nv.dem("phieu_ban_hanh_gia", "trang_thai = 'Đã ban hành'") == 1


def test_phieu_gia_nhap_xoa_duoc_phieu_da_ban_hanh_thi_khong(phien, nv):
    g = _man(phien(CHU_QUAN), "F1.3.3", f"?mon={BIA}")
    g.page.get_by_label("Giá mới " + TEN[BIA]).fill("19000")
    g.nut("Lưu nháp").click()
    g.bao("Đã lưu nháp")
    g.nut("Xóa nháp").click()
    g.xac_nhan("Xóa")
    g.bao("Đã xóa nháp")
    g.muc("BHG-20261101-01").click()
    expect(g.page.get_by_text("Phiếu đã ban hành không sửa được")).to_be_visible()
    expect(g.nut("Ban hành phiếu")).to_have_count(0)
    assert nv.dem("phieu_ban_hanh_gia") == 1


# ------------------------------------------------------------------ F1.3.4 định mức
def _soan_ngo(phien, luong: str) -> Man:
    b = _man(phien(BEP_TRUONG), "F1.3.4", f"?mon={NGO}")
    b.nut("Soạn bản mới").click()
    o = b.page.get_by_label("Lượng Ngô ngọt hạt đông lạnh")
    gui = b.nut("Gửi chủ quán duyệt")
    o.fill("0")
    expect(gui).to_be_disabled()
    o.fill(luong)
    gui.click()
    b.bao("Đã gửi chủ quán duyệt")
    return b


def test_dinh_muc_moi_hieu_luc_tu_ngay_kinh_doanh_sau(phien, nv):
    cu = nv.goi(CHU_QUAN, "GET", f"/thuc-don/mon/{NGO}/dinh-muc")["banHieuLuc"]["dong"][0]["luongDung"]
    _soan_ngo(phien, "0,25")
    c = _man(phien(CHU_QUAN), "F1.3.4", f"?mon={NGO}")
    c.nut("Duyệt bản 2").click()
    c.bao("Đã duyệt bản 2")
    expect(c.page.get_by_text("Bản 2, từ 15/11 06:00")).to_be_visible()                       # lịch sử bản đã duyệt, còn lại sau khi tải lại
    nv.goi_mon(nv.mo_ban("B05"), {NGO: 1})
    assert nv.may.gt("SELECT luong_dang_giu FROM v_ton_kha_dung WHERE nguyen_lieu_id = 4") == pytest.approx(cu)


def test_tu_choi_dinh_muc_bep_truong_thay_ly_do(phien, nv):
    b = _soan_ngo(phien, "0,3")
    c = _man(phien(CHU_QUAN), "F1.3.4", f"?mon={NGO}")
    c.nut("Từ chối").click()
    c.xac_nhan("Từ chối", "Hao quá nhiều")
    c.bao("Đã từ chối")
    b.mo(f"?mon={NGO}")
    expect(b.page.get_by_text("Lần bị từ chối gần nhất: Hao quá nhiều")).to_be_visible()
    expect(b.nut("Soạn bản mới")).to_be_visible()


# ------------------------------------------------------------------ F1.3.5 tình trạng bán
def test_tam_ngung_va_mo_ban_lai_trong_ca(phien, nv, qr):
    m = _man(phien(QUAN_LY_B), "F1.3.5")
    m.page.get_by_label("Tìm món").fill(TEN[GA])
    m.dong(TEN[GA]).get_by_role("button", name="Tạm ngưng").click()
    expect(m.hop().get_by_role("button", name="Tạm ngưng món")).to_be_disabled()
    m.xac_nhan("Tạm ngưng món", "Hỏng nồi chiên")
    m.bao("Đã tạm ngưng " + TEN[GA])
    k = qr()
    k.page.locator(".chip").filter(has_text="Món chính").click()
    mon = k.page.locator(".dish").filter(has_text=TEN[GA])
    expect(mon).to_contain_text("Hết món")
    expect(mon.get_by_role("button", name="Chọn " + TEN[GA])).to_be_disabled()
    o = nv.may.gt("SELECT max(id) FROM don_goi_mon")
    r = nv.goi(PHUC_VU_T1, "POST", f"/order/{o}/gui-mon", {"dong": [{"monId": GA, "soLuong": 1}]})
    assert r["biChan"] and nv.dem("dong_order", "don_goi_mon_id = ?", (o,)) == 0
    m.dong(TEN[GA]).get_by_role("button", name="Mở bán lại").click()
    m.bao("Đã mở bán lại " + TEN[GA])
    nv.goi_mon(o, {GA: 1})


def test_mon_het_ton_khong_mo_ban_tay_duoc(phien):
    m = _man(phien(QUAN_LY_B), "F1.3.5")
    d = m.dong(TEN[5])
    expect(d).to_contain_text("Tự mở khi có tồn")
    expect(d.get_by_role("button")).to_have_count(0)
