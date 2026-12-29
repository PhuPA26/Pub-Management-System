"""P1. Kho đủ chứng từ F1.4.1 – F1.4.15 (F1.4.9 ở test_p1_vip_decor.py); QT-KH-01 – 12, QT-TD-03."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from ho_tro.nghiep_vu import BAR, BEP, BEP_TRUONG, BIA, CHU_QUAN, KHO, NGO, QUAN_LY_B
from pages.co_so import Man

NL_BIA, NL_COCA, NL_NGO, NL_MUC = 1, 2, 4, 7
BIA_NL = "Bia Hà Nội chai 450 ml"
SANG_15 = {"gio": "2026-11-15 08:00:00", "ngay_vao_ca": "2026-11-15"}
KIEM_KE = {"gio": "2026-11-15 22:45:00", "ngay_vao_ca": "2026-11-15"}          # sau chứng từ kho cuối cùng của dữ liệu mẫu
TOI_15 = {"gio": "2026-11-15 20:00:00", "ngay_vao_ca": "2026-11-15"}


def _man(page: Page, ma: str, ts: str = "") -> Man:
    m = Man(page)
    m.ma = ma
    return m.mo(ts)


def _ton(nv, nl: int) -> float:
    return nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = ?", (nl,))


def _nhap(nv, nl: int, sl: float, gia: int, dvt: str, ma_lo: str | None = None, han: str | None = None, ncc: int = 2) -> int:
    """Phiếu nhập đã ghi kho, làm tiền điều kiện cho ca thử khác."""
    p = nv.goi(KHO, "POST", "/kho/phieu-nhap", {"nhaCungCapId": ncc, "dong": [
        {"nguyenLieuId": nl, "dvtNhap": dvt, "soLuongGiao": sl, "soLuongTraLai": 0, "donGia": gia, "maLo": ma_lo, "hanSuDung": han}]})
    nv.goi(KHO, "POST", f"/kho/phieu-nhap/{p['id']}/nhap-kho")
    return p["id"]


# ------------------------------------------------------------------ F1.4.1 nguyên liệu
def test_them_nguyen_lieu_co_quy_doi(phien, nv):
    m = _man(phien(KHO), "F1.4.1")
    m.nut("Thêm nguyên liệu").click()
    luu = m.nut("Lưu nguyên liệu")
    expect(luu).to_be_disabled()
    m.dien("Mã", "nl099")
    m.dien("Tên", "Rượu vang đỏ")
    m.dien("Loại", "Có hạn sử dụng")
    m.dien("ĐVT kho", "chai")
    m.nut("Thêm quy đổi").click()
    m.page.get_by_label("ĐVT nhập", exact=True).fill("thùng")
    m.page.get_by_label("Hệ số quy đổi").fill("6")
    m.dien("Tồn tối thiểu", 12)
    m.dien("Ngưỡng cận hạn", 30)
    luu.click()
    m.bao("Đã lưu Rượu vang đỏ")
    n = nv.may.sql("SELECT id, ma, loai, ton_so_sach, ton_toi_thieu FROM nguyen_lieu WHERE ten = 'Rượu vang đỏ'")[0]
    assert (n["ma"], n["loai"], n["ton_so_sach"], n["ton_toi_thieu"]) == ("NL099", "Có hạn sử dụng", 0, 12)
    assert nv.may.gt("SELECT he_so FROM quy_doi_dvt WHERE nguyen_lieu_id = ?", (n["id"],)) == 6


def test_trung_ma_nguyen_lieu(phien, nv):
    m = _man(phien(KHO), "F1.4.1")
    m.nut("Thêm nguyên liệu").click()
    m.dien("Mã", "NL001")
    m.dien("Tên", "Trùng mã")
    m.nut("Lưu nguyên liệu").click()
    m.bao_loi(re.compile("."))
    assert nv.dem("nguyen_lieu", "ten = 'Trùng mã'") == 0


@pytest.mark.parametrize("viec", ["ngung-dung", "doi-don-vi"])
def test_nguyen_lieu_con_ton_khong_ngung_khong_doi_don_vi(phien, nv, viec):
    m = _man(phien(KHO), "F1.4.1")
    m.dong(BIA_NL).click()
    expect(m.page.get_by_role("heading", name=BIA_NL)).to_be_visible()
    if viec == "ngung-dung":
        m.nut("Ngừng dùng").last.click()
        m.bao_loi("còn tồn")
    else:
        m.dien("ĐVT kho", "lon")
        m.nut("Lưu nguyên liệu").click()
        m.bao_loi("không đổi đơn vị tính kho")
    n = nv.may.sql("SELECT dang_dung, dvt_kho FROM nguyen_lieu WHERE id = 1")[0]
    assert n == {"dang_dung": 1, "dvt_kho": "chai"}


def test_loc_va_tim_nguyen_lieu(phien):
    m = _man(phien(KHO), "F1.4.1")
    m.page.locator(".chip").filter(has_text="Vật tư").click()
    expect(m.dong()).to_have_count(5)
    m.page.locator(".chip").filter(has_text="Tất cả").click()
    m.page.get_by_label("Tìm nguyên liệu").fill("khong co mat hang nay")
    expect(m.page.get_by_text("Không có nguyên liệu nào.")).to_be_visible()


# ------------------------------------------------------------------ F1.4.2 nhà cung cấp
def test_them_va_ngung_nha_cung_cap(phien, nv):
    m = _man(phien(KHO), "F1.4.2")
    m.nut("Thêm nhà cung cấp").click()
    expect(m.nut("Lưu nhà cung cấp")).to_be_disabled()
    m.dien("Mã", "NCC09")
    m.dien("Tên nhà cung cấp", "Rau sạch E2E")
    m.page.get_by_label("Thêm mặt hàng").select_option(label="Sa tế")
    m.nut("Lưu nhà cung cấp").click()
    m.bao("Đã lưu Rau sạch E2E")
    m.nut("Ngừng giao dịch").click()
    m.bao("Đã ngừng giao dịch")
    p = _man(m.page, "F1.4.4")
    p.nut("Lập phiếu nhập").click()
    expect(p.o("Nhà cung cấp").locator("option").filter(has_text="Đại lý bia")).to_be_attached()
    expect(p.o("Nhà cung cấp").locator("option").filter(has_text="Rau sạch E2E")).to_have_count(0)
    assert nv.dem("nha_cung_cap", "ma = 'NCC09' AND dang_dung = 0") == 1


def test_trung_ma_nha_cung_cap(phien, nv):
    m = _man(phien(KHO), "F1.4.2")
    m.nut("Thêm nhà cung cấp").click()
    m.dien("Mã", "NCC01")
    m.dien("Tên nhà cung cấp", "Trùng mã")
    m.nut("Lưu nhà cung cấp").click()
    m.bao_loi(re.compile("."))
    assert nv.dem("nha_cung_cap") == 4


# ------------------------------------------------------------------ F1.4.3 → F1.4.4 đề nghị, nhập, bếp bar nhận
def test_de_nghi_dat_hang_nhap_kho_tron_vong(phien, nv):
    """Bếp trưởng đề nghị ngô, thủ kho đặt hàng và nhập, giá vốn tính bình quân gia quyền (QT-KH-01)."""
    bt = _man(phien(BEP_TRUONG), "F1.4.3")
    bt.nut("Lập đề nghị").click()
    gui = bt.nut("Gửi thủ kho")
    expect(gui).to_be_disabled()
    bt.chon(bt.page.get_by_label("Thêm nguyên liệu"), "Ngô ngọt")
    luong = bt.page.get_by_label("Lượng Ngô ngọt hạt đông lạnh")
    luong.fill("0")
    expect(gui).to_be_disabled()
    luong.fill("2,5")
    gui.click()
    bt.bao("Đã gửi thủ kho DN")
    dn = nv.may.gt("SELECT max(id) FROM phieu_de_nghi_nhap")

    k = _man(phien(KHO), "F1.4.3")
    k.muc(nv.may.gt("SELECT so_phieu FROM phieu_de_nghi_nhap WHERE id = ?", (dn,))).click()
    k.nut("Đã đặt hàng").click()
    k.bao("Đã ghi là đã đặt hàng")
    k.nut("Lập phiếu nhập từ đề nghị").click()
    p = Man(k.page)
    p.chon(p.o("Nhà cung cấp"), "Kho đông lạnh")
    p.dien("Đơn giá / kg", 50_000)
    expect(p.nut("Nhập kho")).to_be_disabled()             # thiếu mã lô, hạn dùng (QT-KH-07)
    expect(p.page.get_by_text("Hàng có hạn sử dụng phải có mã lô và hạn dùng")).to_be_visible()
    p.dien("Mã lô", "NGO-E2E")
    p.dien("Hạn sử dụng", "2027-01-31")
    p.nut("Nhập kho").click()
    p.bao("Đã nhập kho PN-20261114-")
    assert _ton(nv, NL_NGO) == pytest.approx(6.3)
    assert nv.may.gt("SELECT gia_von_binh_quan FROM nguyen_lieu WHERE id = 4") == pytest.approx((3.8 * 40_000 + 2.5 * 50_000) / 6.3, abs=0.01)
    assert nv.may.gt("SELECT trang_thai FROM phieu_de_nghi_nhap WHERE id = ?", (dn,)) == "Đã nhận"


def test_thu_kho_khong_sua_de_nghi_nguoi_khac_va_huy_phai_co_ly_do(phien, nv):
    d = nv.goi(BEP_TRUONG, "POST", "/kho/de-nghi-nhap", {"ngayCanHang": "2026-11-16", "dong": [{"nguyenLieuId": NL_MUC, "soLuong": 2}]})
    k = _man(phien(KHO), "F1.4.3")
    k.muc(d["soPhieu"]).click()
    expect(k.nut("Đã đặt hàng")).to_be_visible()
    expect(k.nut("Sửa")).to_have_count(0)
    k.nut("Hủy đề nghị").click()
    expect(k.hop().get_by_role("button", name="Hủy đề nghị")).to_be_disabled()
    k.xac_nhan("Hủy đề nghị", "Chợ hết mực")
    k.bao("Đã hủy đề nghị")


def test_ngay_can_hang_da_qua(phien, nv):
    m = _man(phien(BEP_TRUONG), "F1.4.3")
    m.nut("Lập đề nghị").click()
    m.chon(m.page.get_by_label("Thêm nguyên liệu"), "Sa tế")
    m.page.get_by_label("Lượng Sa tế").fill("1")
    m.dien("Ngày cần hàng", "2026-11-13")
    m.nut("Gửi thủ kho").click()
    m.bao_loi("Ngày cần hàng đã qua")


def _phieu_nhap(m: Man, nl: str = BIA_NL, **o) -> None:
    m.nut("Lập phiếu nhập").click()
    m.chon(m.o("Nhà cung cấp"), "Đại lý bia")
    m.chon(m.page.get_by_label("Thêm dòng nhập"), nl)
    for nhan, gt in o.items():
        m.dien({"giao": "SL giao", "tra": "SL trả lại", "gia": "Đơn giá / két", "lo": "Mã lô", "han": "Hạn sử dụng", "lydo": "Lý do trả lại"}[nhan], gt)


def test_nhap_theo_ket_quy_ra_chai_va_tru_hang_tra_lai(phien, nv):
    """5 két giao, trả 1 két vỡ: nhập 4 × 24 = 96 chai, tiền 1.200.000."""
    m = _man(phien(KHO), "F1.4.4")
    _phieu_nhap(m, giao=5, tra=1, gia=300_000, lo="BHN-E2E", han="2027-11-01", lydo="Vỡ khi giao")
    expect(m.page.get_by_text("nhập 96 chai")).to_be_visible()
    expect(m.page.locator(".totals")).to_contain_text("1.200.000 đ")
    m.nut("Nhập kho").click()
    m.bao("Đã nhập kho")
    assert _ton(nv, NL_BIA) == 87 + 96


@pytest.mark.parametrize("o,loi", [
    ({"giao": 5, "tra": 5}, "Lý do trả lại"), ({"giao": 1.3}, "chai nguyên"),
    ({"lo": "BHN-261114"}, "đã có của nguyên liệu này"), ({"han": "2026-11-13"}, "hạn"),
], ids=["tra-het", "chai-le", "trung-ma-lo", "lo-da-het-han"])
def test_phieu_nhap_sai_bi_chan(phien, nv, o, loi):
    m = _man(phien(KHO), "F1.4.4")
    du_lieu = {"giao": 5, "tra": 0, "gia": 300_000, "lo": "BHN-E2E", "han": "2027-11-01", **o}
    if du_lieu["tra"] == du_lieu["giao"]:
        du_lieu.pop("lo", None)
        du_lieu.pop("han", None)
    _phieu_nhap(m, **du_lieu)
    if du_lieu["tra"] == du_lieu["giao"]:
        expect(m.nut("Nhập kho")).to_be_disabled()
        expect(m.page.get_by_text(re.compile(loi, re.I))).to_be_visible()
    else:
        m.nut("Nhập kho").click()
        m.bao_loi(re.compile(loi, re.I))
    assert _ton(nv, NL_BIA) == 87


def test_luu_nhap_khong_doi_ton_roi_xoa_nhap(phien, nv):
    m = _man(phien(KHO), "F1.4.4")
    _phieu_nhap(m, giao=5, gia=300_000)
    m.nut("Lưu nháp").click()
    m.bao("Đã lưu nháp")
    assert _ton(nv, NL_BIA) == 87
    assert nv.dem("dong_nhap", "phieu_nhap_id = (SELECT max(id) FROM phieu_nhap) AND ly_do_tra_lai IS NULL") == 1
    m.nut("Xóa nháp").click()
    m.xac_nhan("Xóa")
    m.bao("Đã xóa nháp")
    assert nv.dem("phieu_nhap", "trang_thai = 'Nháp'") == 0


def test_phieu_da_nhap_kho_khong_sua_duoc(phien, nv):
    m = _man(phien(KHO), "F1.4.4", "?id=2")
    expect(m.page.get_by_role("heading", name="PN-20261114-02")).to_be_visible()
    for ten in ("Lưu nháp", "Nhập kho", "Xóa nháp"):
        expect(m.nut(ten)).to_have_count(0)


def test_quay_bar_nhan_hang_va_bao_thieu(phien, nv):
    pid = _nhap(nv, NL_COCA, 2, 220_000, "thùng", "COC-E2E", "2027-06-01")
    so_phieu = nv.may.gt("SELECT so_phieu FROM phieu_nhap WHERE id = ?", (pid,))
    b = _man(phien(BAR), "F1.4.4")
    b.muc(so_phieu).click()
    expect(b.page.get_by_text("220.000")).to_have_count(0)          # trạm không thấy đơn giá
    expect(b.nut("Báo thiếu hoặc hỏng")).to_be_disabled()
    b.page.get_by_label("Ghi chú nhận hàng").fill("Thiếu 2 lon")
    b.nut("Báo thiếu hoặc hỏng").click()
    b.bao("Đã báo thủ kho")
    assert nv.may.sql("SELECT ket_qua_nhan, ghi_chu_nhan FROM dong_nhap WHERE phieu_nhap_id = ?", (pid,))[0] == {"ket_qua_nhan": "Thiếu hoặc hỏng", "ghi_chu_nhan": "Thiếu 2 lon"}


def test_bep_khong_nhan_hang_cua_bar(phien, nv):
    pid = _nhap(nv, NL_COCA, 2, 220_000, "thùng", "COC-E2E", "2027-06-01")
    b = _man(phien(BEP), "F1.4.4", f"?id={pid}")
    expect(b.nut("Đã nhận đủ")).to_have_count(0)


def test_nhap_kho_mo_ban_lai_mon_tam_ngung(phien, nv):
    """QT-TD-03: Mực nướng sa tế đang tạm ngưng vì hết mực; nhập 1 kg thì tự mở bán."""
    assert nv.may.gt("SELECT trang_thai FROM mon WHERE id = 5") == "Tạm ngưng"
    m = _man(phien(KHO), "F1.4.4")
    m.nut("Lập phiếu nhập").click()
    m.chon(m.o("Nhà cung cấp"), "Mối hàng tươi")
    m.chon(m.page.get_by_label("Thêm dòng nhập"), "Mực ống tươi")
    expect(m.page.locator(".field").filter(has_text="Mã lô")).to_have_count(0)        # hàng tươi không theo lô
    m.dien("SL giao", 1)
    m.dien("Đơn giá / kg", 280_000)
    m.nut("Nhập kho").click()
    m.bao("Mở bán lại: Mực nướng sa tế")
    assert nv.may.gt("SELECT trang_thai FROM mon WHERE id = 5") == "Đang bán"


# ------------------------------------------------------------------ F1.4.5 – F1.4.7 phiếu xuất
def _phieu_xuat(m: Man, hang: str, sl) -> None:
    m.nut("Lập phiếu").click()
    m.chon(m.page.get_by_label("Thêm dòng"), hang)
    m.page.get_by_label("Số lượng " + hang.split(", lô")[0]).fill(str(sl))


def test_tra_nha_cung_cap(phien, nv):
    m = _man(phien(KHO), "F1.4.5")
    _phieu_xuat(m, BIA_NL, 7)
    luu = m.nut("Lưu phiếu trả")
    expect(luu).to_be_disabled()                           # thiếu nhà cung cấp và lý do
    m.chon(m.o("Nhà cung cấp"), "Đại lý bia")
    expect(luu).to_be_disabled()
    m.dien("Lý do", "Chai nứt cổ")
    luu.click()
    m.bao("Đã ghi sổ")
    assert _ton(nv, NL_BIA) == 80


@pytest.mark.parametrize("sl,duoc", [(87, True), (88, False)], ids=["dung-ton", "qua-ton-1"])
def test_huy_hong_so_voi_ton(phien, nv, sl, duoc):
    m = _man(phien(KHO), "F1.4.6")
    _phieu_xuat(m, BIA_NL, sl)
    m.page.get_by_label("Lý do " + BIA_NL).fill("Đổ kệ")
    m.nut("Gửi quản lý ca xác nhận").click()
    m.bao("Đã gửi xác nhận") if duoc else m.bao_loi(re.compile("tồn"))
    assert _ton(nv, NL_BIA) == 87                          # chưa xác nhận thì chưa trừ


def test_huy_hong_quan_ly_ca_tra_lai_roi_xac_nhan(phien, nv):
    k = _man(phien(KHO), "F1.4.6")
    _phieu_xuat(k, BIA_NL, 2)
    expect(k.nut("Gửi quản lý ca xác nhận")).to_be_disabled()      # thiếu lý do dòng
    k.page.get_by_label("Lý do " + BIA_NL).fill("Vỡ")
    k.nut("Gửi quản lý ca xác nhận").click()
    k.bao("Đã gửi xác nhận HU-20261114-01")
    expect(k.nut("Xác nhận")).to_have_count(0)             # người lập không tự xác nhận
    q = _man(phien(QUAN_LY_B), "F1.4.6")
    q.muc("HU-20261114-01").click()
    q.nut("Trả lại để sửa").click()
    q.xac_nhan("Trả lại", "Ghi rõ vỡ ở đâu")
    q.bao("Đã trả lại người lập")
    k.mo()
    k.muc("HU-20261114-01").click()
    expect(k.page.locator(".banner").filter(has_text="trả lại: Ghi rõ vỡ ở đâu")).to_be_visible()
    k.nut("Sửa").click()
    k.page.get_by_label("Lý do " + BIA_NL).fill("Vỡ khi bê từ kho lên quầy")
    k.nut("Gửi quản lý ca xác nhận").click()
    k.bao("Đã gửi xác nhận")
    q.mo()
    q.muc("HU-20261114-01").click()
    q.nut("Xác nhận").click()
    q.xac_nhan("Xác nhận")
    q.bao("Đã xác nhận HU-20261114-01")
    assert _ton(nv, NL_BIA) == 85


def test_khong_huy_phan_dang_giu_cho_order(phien, nv):
    """QT-KH-03: 87 chai, đang giữ 80 cho bàn B05 thì chỉ hủy được 7."""
    nv.goi_mon(nv.mo_ban("B05"), {BIA: 50})
    nv.goi_mon(nv.mo_ban("B01"), {BIA: 30}, "B01")
    m = _man(phien(KHO), "F1.4.6")
    _phieu_xuat(m, BIA_NL, 8)
    m.page.get_by_label("Lý do " + BIA_NL).fill("Vỡ")
    expect(m.page.get_by_text("Không xuất quá tồn lô và phần tồn chưa bị giữ cho order.")).to_be_visible()
    m.nut("Gửi quản lý ca xác nhận").click()
    m.bao_loi(re.compile("."))
    assert nv.dem("phieu_xuat", "loai = 'Hủy hàng hỏng'") == 0


def test_xac_nhan_huy_lam_het_ton_thi_mon_tam_ngung(phien, nv):
    k = _man(phien(KHO), "F1.4.6")
    _phieu_xuat(k, "Tôm sú đông lạnh", 1)
    k.page.get_by_label("Lý do Tôm sú đông lạnh").fill("Mất điện tủ đông")
    k.nut("Gửi quản lý ca xác nhận").click()
    k.bao("Đã gửi xác nhận")
    q = _man(phien(QUAN_LY_B), "F1.4.6")
    q.nut("Xác nhận").click()
    q.xac_nhan("Xác nhận")
    q.bao("Tạm ngưng: Lẩu thái hải sản")


@pytest.mark.parametrize("may", [SANG_15], indirect=True, ids=["sang-15-11"])
def test_huy_lo_het_han(phien, nv, may):
    """QT-KH-10: dùng được hết ngày hạn, từ hôm sau lô bị khóa, không bán được; thủ kho chỉ chọn được lô Hết hạn để hủy."""
    may.dat_gio("2026-11-14 14:00:00")
    _nhap(nv, NL_NGO, 2, 40_000, "kg", "NGO-NGAN", "2026-11-15", ncc=3)          # hàng nhập phải có hạn sau hôm nay
    nv.may.sql("UPDATE lo_hang SET han_su_dung = '2026-11-14' WHERE ma_lo = 'NGO-NGAN'")
    may.dat_gio("2026-11-15 08:00:00")
    for ma in nv.may.goi("GET", "/he-thong/viec-tu-dong", token=nv.token(CHU_QUAN)):
        nv.may.goi("POST", f"/he-thong/viec-tu-dong/{ma['ma']}/chay", token=nv.token(CHU_QUAN))
    assert nv.may.gt("SELECT trang_thai FROM lo_hang WHERE ma_lo = 'NGO-NGAN'") == "Hết hạn"
    assert nv.may.gt("SELECT ton_kha_dung FROM v_ton_kha_dung WHERE nguyen_lieu_id = 4") == pytest.approx(3.8)
    c = _man(phien(KHO), "F1.4.13")
    expect(c.dong("NGO-NGAN")).to_contain_text("Hết hạn")
    c.page.get_by_role("link", name="Lập phiếu hủy lô hết hạn").click()
    k = Man(c.page)
    o = k.page.get_by_label("Thêm dòng")
    expect(o.locator("option")).to_have_count(2)            # gợi ý và đúng một lô hết hạn
    k.chon(o, "Ngô ngọt hạt đông lạnh, lô NGO-NGAN")
    k.nut("Gửi quản lý ca xác nhận").click()
    k.bao("Đã gửi xác nhận")


# ------------------------------------------------------------------ F1.4.8 hủy hàng tươi cuối ngày
@pytest.mark.parametrize("may", [TOI_15], indirect=True, ids=["toi-15-11"])
def test_huy_hang_tuoi_cuoi_ngay_ve_0(phien, nv, may):
    """QT-KH-11: 0,6 kg ba chỉ, đang giữ 0,2 kg cho một đĩa; cân 0,35: hủy 0,4 theo sổ, lệch 0,05."""
    _nhap(nv, 8, 0.6, 140_000, "kg", ncc=1)
    nv.goi_mon(nv.mo_ban("B05"), {6: 1})
    nv.goi(QUAN_LY_B, "PUT", "/nhan-vien/dong-quan", {"ngayKd": "2026-11-15", "dong": [{"nhanVienId": 11, "viec": ["Hủy hàng tươi cuối ngày"]}]})
    may.dat_gio("2026-11-15 23:35:00")                     # bếp đóng 23:30, ca bếp trưởng hết: cần có tên đóng quán (QT-NV-04)
    b = _man(phien(BEP_TRUONG), "F1.4.8")
    b.nut("Lập phiếu").click()
    expect(b.dong("Thịt ba chỉ")).to_contain_text("0,4")
    gui = b.nut("Gửi quản lý ca xác nhận")
    expect(gui).to_be_disabled()
    b.page.get_by_label("Số cân Thịt ba chỉ").fill("0,35")
    gui.click()
    b.bao("Đã gửi xác nhận")
    q = _man(phien(QUAN_LY_B), "F1.4.8")
    q.nut("Xác nhận").click()
    q.xac_nhan("Xác nhận")
    q.bao("Đã xác nhận")
    assert _ton(nv, 8) == pytest.approx(0.2)               # đúng phần đang giữ, chờ xuất bán


def test_mot_ngay_mot_phieu_huy_hang_tuoi(phien, nv, may):
    may.dat_gio("2026-11-14 14:30:00")
    _nhap(nv, 8, 0.6, 140_000, "kg", ncc=1)
    may.dat_gio("2026-11-14 23:50:00")
    b = _man(phien(BEP_TRUONG), "F1.4.8")
    b.nut("Lập phiếu").click()
    b.page.get_by_label("Số cân Thịt ba chỉ").fill("0,6")
    b.nut("Gửi quản lý ca xác nhận").click()
    b.bao_loi("đã có phiếu hủy hàng tươi cuối ngày")


# ------------------------------------------------------------------ F1.4.10 kiểm kê
def _dem(m: Man, hang: str, sl, ly_do: str | None = None, loai: str = "Giữa ca") -> None:
    m.nut("Lập biên bản").click()
    m.dien("Loại kiểm kê", loai, m.hop())
    m.nut("Bắt đầu đếm").click()
    m.bao("Đã lập KK-")
    m.nut("Nhập số đếm").click()
    if loai == "Giữa ca":
        m.chon(m.page.get_by_label("Thêm mặt hàng"), hang)
    m.page.get_by_label("Số đếm " + hang).fill(str(sl))
    if ly_do:
        m.page.get_by_label("Lý do lệch " + hang).fill(ly_do)


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
def test_kiem_ke_khop_khong_can_ly_do_khong_can_duyet(phien, nv):
    m = _man(phien(BAR), "F1.4.10")
    _dem(m, BIA_NL, 87)
    expect(m.page.get_by_label("Lý do lệch " + BIA_NL)).to_have_count(0)
    m.nut("Lưu biên bản").click()
    m.bao("Đã lưu 1 dòng")
    expect(m.dong(BIA_NL)).to_contain_text("Không lệch")


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
def test_man_nhap_so_dem_khong_lo_ton_so_sach(phien, nv):
    m = _man(phien(BAR), "F1.4.10")
    m.nut("Lập biên bản").click()
    m.dien("Loại kiểm kê", "Giữa ca", m.hop())
    m.nut("Bắt đầu đếm").click()
    m.nut("Nhập số đếm").click()
    m.chon(m.page.get_by_label("Thêm mặt hàng"), BIA_NL)
    expect(m.dong(BIA_NL)).to_be_visible()
    assert "87" not in m.dong(BIA_NL).inner_text()


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
@pytest.mark.parametrize("dem,duyet", [(98, "quanly"), (102, "quanly"), (97, "chuquan"), (103, "chuquan")], ids=["dung-2pt", "thua-2pt", "thieu-3pt", "thua-3pt"])
def test_nguong_2_phan_tram(phien, nv, dem, duyet):
    """QT-KH-04: tồn 100 chai. Lệch 2 chai (đúng 2%) quản lý ca duyệt; lệch 3 chai phải chủ quán."""
    _nhap(nv, NL_BIA, 13, 12_000, "chai", "BHN-E2E", "2027-11-01")
    b = _man(phien(BAR), "F1.4.10")
    _dem(b, BIA_NL, dem, "Lệch khi giao ca")
    b.nut("Lưu biên bản").click()
    b.bao("Đã lưu 1 dòng")
    q = _man(phien(QUAN_LY_B), "F1.4.10")
    q.muc("KK-20261115-01").click()
    expect(q.dong(BIA_NL)).to_be_visible()
    if duyet == "chuquan":
        expect(q.nut("Duyệt")).to_have_count(0)
        q = _man(phien(CHU_QUAN), "F1.4.10")
        q.muc("KK-20261115-01").click()
    assert _ton(nv, NL_BIA) == 100                         # chưa duyệt thì tồn giữ nguyên
    q.nut("Duyệt").click()
    q.bao("Đã duyệt, lập ĐC-")
    assert _ton(nv, NL_BIA) == dem


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
@pytest.mark.parametrize("lech,chu", [(16, False), (17, True)], ids=["duoi-200-nghin", "tren-200-nghin"])
def test_nguong_200_nghin(phien, nv, lech, chu):
    """Nhập thêm 100 két để 2% là 49 chai; giá vốn ~12.009 đ: lệch 16 chai dưới 200.000 đ, 17 chai trên 200.000 đ."""
    _nhap(nv, NL_BIA, 100, 288_000, "két", "BHN-E2E", "2027-11-01")
    ton = _ton(nv, NL_BIA)
    gia = nv.may.gt("SELECT gia_von_binh_quan FROM nguyen_lieu WHERE id = 1")
    assert (lech * gia > 200_000) == chu and lech / ton < 0.02
    b = _man(phien(BAR), "F1.4.10")
    _dem(b, BIA_NL, int(ton) - lech, "Thất lạc")
    b.nut("Lưu biên bản").click()
    b.bao("Đã lưu 1 dòng")
    q = _man(phien(QUAN_LY_B), "F1.4.10")
    q.muc("KK-20261115-01").click()
    expect(q.dong(BIA_NL)).to_be_visible()
    expect(q.nut("Duyệt")).to_have_count(0 if chu else 1)


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
def test_quan_ly_ca_khong_tu_duyet_dong_minh_dem(phien, nv):
    m = _man(phien(QUAN_LY_B), "F1.4.10")
    _dem(m, BIA_NL, 86, "Vỡ một chai")
    m.nut("Lưu biên bản").click()
    m.bao("Đã lưu 1 dòng")
    expect(m.dong(BIA_NL)).to_contain_text("Chờ duyệt")
    expect(m.nut("Duyệt")).to_have_count(0)


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
def test_hang_da_ra_ban_chua_thanh_toan_khong_tinh_la_lech(phien, nv):
    """QT-KH-04: sổ sách 87, đã mang ra bàn 24 chai chưa trả tiền; đếm trong kho 63 là không lệch."""
    nv.lam_xong(nv.goi_mon(nv.mo_ban("B05"), {BIA: 24})[BIA], BAR)
    m = _man(phien(BAR), "F1.4.10")
    _dem(m, BIA_NL, 63)
    o = m.page.get_by_label("Lý do lệch " + BIA_NL)
    if o.count():
        o.fill("24 chai ở bàn B05")
    m.nut("Lưu biên bản").click()
    m.bao("Đã lưu 1 dòng")
    expect(m.dong(BIA_NL)).to_contain_text("Không lệch")


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
def test_man_dem_khong_doi_ly_do_khi_lech_do_hang_da_ra_ban(phien, nv):
    """Cùng tình huống trên: người đếm không phải ghi lý do cho phần lệch không có thật."""
    nv.lam_xong(nv.goi_mon(nv.mo_ban("B05"), {BIA: 24})[BIA], BAR)
    m = _man(phien(BAR), "F1.4.10")
    _dem(m, BIA_NL, 63)
    expect(m.nut("Lưu biên bản")).to_be_enabled()


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
def test_tu_choi_dem_lai(phien, nv):
    b = _man(phien(BAR), "F1.4.10")
    _dem(b, BIA_NL, 86, "Vỡ")
    b.nut("Lưu biên bản").click()
    b.bao("Đã lưu 1 dòng")
    q = _man(phien(QUAN_LY_B), "F1.4.10")
    q.muc("KK-20261115-01").click()
    expect(q.nut("Đếm lại")).to_be_visible()
    expect(q.nut("Rà soát xong")).to_have_count(0)           # còn dòng chờ duyệt (thiết kế backend 9.11)
    q.nut("Đếm lại").click()
    q.xac_nhan("Trả về đếm lại", "Còn một két ở gầm quầy")
    q.bao("Đã trả về để đếm lại")
    b.mo()
    b.muc("KK-20261115-01").click()
    expect(b.dong(BIA_NL)).to_contain_text("Còn một két ở gầm quầy")
    b.nut("Đếm tiếp, đếm lại").click()
    b.page.get_by_label("Số đếm " + BIA_NL).fill("87")
    b.nut("Lưu biên bản").click()
    b.bao("Đã lưu 1 dòng")
    q.mo()
    q.muc("KK-20261115-01").click()
    q.nut("Duyệt").click()                                  # dòng đếm lại luôn phải duyệt, kể cả khi hết lệch
    q.bao("Đã duyệt")
    q.nut("Rà soát xong").click()
    q.bao("Đã ghi người rà soát")


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
def test_pha_che_khong_thay_nut_ra_soat(phien, nv):
    """Rà soát là việc của thủ kho, quản lý ca, chủ quán (README §5.5, thiết kế backend 9.11): pha chế chỉ đếm."""
    b = _man(phien(BAR), "F1.4.10")
    _dem(b, BIA_NL, 87)
    b.nut("Lưu biên bản").click()
    b.bao("Đã lưu 1 dòng")
    expect(b.nut("Đếm tiếp, đếm lại")).to_be_visible()
    expect(b.nut("Rà soát xong")).to_have_count(0)
    k = _man(phien(KHO), "F1.4.10")
    k.muc("KK-20261115-01").click()
    k.nut("Rà soát xong").click()
    k.bao("Đã ghi người rà soát")


@pytest.mark.parametrize("may", [KIEM_KE], indirect=True, ids=["15-11"])
def test_mon_ra_ban_trong_luc_dang_dem_thi_man_xin_ly_do_theo_so_moi(phien, nv):
    """Bar lấy thêm hàng sau khi mở màn đếm: máy chủ thấy lệch và từ chối lưu, màn phải lấy số mới và mở ô lý do."""
    m = _man(phien(BAR), "F1.4.10")
    _dem(m, BIA_NL, 87)
    expect(m.nut("Lưu biên bản")).to_be_enabled()
    nv.lam_xong(nv.goi_mon(nv.mo_ban("B05"), {BIA: 24})[BIA], BAR)
    m.nut("Lưu biên bản").click()
    expect(m.page.get_by_label("Lý do lệch " + BIA_NL)).to_be_visible()


def test_mot_ngay_mot_bien_ban_cuoi_ngay(phien, nv):
    m = _man(phien(KHO), "F1.4.10")
    m.nut("Lập biên bản").click()
    m.dien("Loại kiểm kê", "Cuối ngày", m.hop())
    m.nut("Bắt đầu đếm").click()
    m.bao_loi("đã có biên bản cuối ngày KK-20261114-01")


# ------------------------------------------------------------------ F1.4.11 – F1.4.14 tra cứu
def test_ton_kho_hien_tai_khop_so_lieu_va_loc(phien, nv):
    nv.goi_mon(nv.mo_ban("B05"), {BIA: 10})
    m = _man(phien(KHO), "F1.4.11")
    o = m.dong(BIA_NL).locator("td")
    expect(o.nth(2)).to_have_text("87 chai")
    expect(o.nth(3)).to_have_text("10")
    expect(o.nth(4)).to_have_text("77 chai")
    expect(o.nth(6)).to_contain_text("Dưới tối thiểu")     # 77 < 120
    m.page.locator(".chip").filter(has_text="Cận hạn").click()
    expect(m.dong()).to_have_count(1)
    expect(m.dong("Coca-Cola lon")).to_be_visible()


def test_ton_kho_lap_de_nghi_tu_canh_bao(phien):
    m = _man(phien(KHO), "F1.4.11")
    m.page.locator(".b-info").get_by_role("link", name="Lập đề nghị nhập").click()
    expect(m.page.get_by_label("Lượng " + BIA_NL)).to_be_visible()


@pytest.mark.parametrize("ma", ["F1.4.11", "F1.4.12", "F1.4.14"])
def test_xuat_excel_kho(phien, ma):
    m = _man(phien(KHO), ma)
    expect(m.page.locator(".tbl").first).to_be_visible()
    with m.page.expect_download() as d:
        m.nut("Xuất Excel").click()
    assert d.value.suggested_filename.endswith(".xlsx")
    assert open(d.value.path(), "rb").read(2) == b"PK"


def test_the_kho_bia_ngay_14_11(phien):
    """Bất biến của mẫu: tồn đầu 240, nhập 120, xuất 188 (bán 186, vỡ 2), tồn cuối 172."""
    m = _man(phien(KHO), "F1.4.12")
    m.page.get_by_label("Từ ngày").fill("2026-11-14")
    m.page.get_by_label("Đến ngày").fill("2026-11-14")
    kpi = lambda t: m.page.locator(".kpi").filter(has=m.page.get_by_text(t, exact=True)).locator(".v")
    for t, v in (("Tồn đầu", "240"), ("Nhập", "+120"), ("Xuất", "−188"), ("Tồn cuối", "172")):
        expect(kpi(t)).to_have_text(v)


@pytest.mark.parametrize("tu,den,loi", [("2026-11-15", "2026-11-14", True), ("2026-12-10", "2026-12-20", False)], ids=["khoang-nguoc", "ky-rong"])
def test_the_kho_khoang_ngay_la(phien, tu, den, loi):
    m = _man(phien(KHO), "F1.4.12")
    expect(m.page.locator(".kpi").first).to_be_visible()
    m.page.get_by_label("Đến ngày").fill(den)
    m.page.get_by_label("Từ ngày").fill(tu)
    expect(m.page.get_by_text("Từ ngày phải trước đến ngày" if loi else "Không có chứng từ nào trong kỳ.").first).to_be_visible()


def test_lo_can_han(phien):
    m = _man(phien(QUAN_LY_B), "F1.4.13")
    expect(m.dong("COC-261020")).to_contain_text("21 ngày")
    expect(m.page.get_by_role("link", name="Lập phiếu hủy lô hết hạn")).to_have_count(0)      # chỉ thủ kho lập


def test_bao_cao_hang_tuoi(phien):
    m = _man(phien(KHO), "F1.4.14")
    m.page.locator(".chip").filter(has_text="Mực ống tươi").click()
    expect(m.dong("14/11")).to_contain_text("20:31")
    m.page.locator(".chip").filter(has_text="Thịt ba chỉ").click()
    expect(m.dong("14/11")).to_contain_text("0,4 kg")


# ------------------------------------------------------------------ F1.4.15 điều chỉnh
def test_dieu_chinh_phieu_nhap_sai_so_luong(phien, nv):
    """Phiếu nhập E2E ghi 48 chai, thực giao 46: tồn giảm 2, chứng từ gốc giữ nguyên."""
    pid = _nhap(nv, NL_BIA, 2, 300_000, "két", "BHN-E2E", "2027-11-01")
    so_phieu = nv.may.gt("SELECT so_phieu FROM phieu_nhap WHERE id = ?", (pid,))
    m = _man(phien(KHO), "F1.4.15")
    m.nut("Lập phiếu điều chỉnh").click()
    m.chon(m.o("Phiếu bị ghi sai"), so_phieu)
    luu = m.nut("Lưu và ghi sổ")
    expect(luu).to_be_disabled()
    m.page.get_by_label("Số đúng " + BIA_NL).fill("48")
    m.dien("Lý do", "Đếm lại két")
    expect(luu).to_be_disabled()                           # bằng số cũ thì không có gì để sửa
    m.page.get_by_label("Số đúng " + BIA_NL).fill("46")
    luu.click()
    m.bao("Đã ghi sổ ĐC-")
    assert _ton(nv, NL_BIA) == 87 + 46
    assert nv.may.gt("SELECT so_luong_giao FROM dong_nhap WHERE phieu_nhap_id = ?", (pid,)) == 2


def test_dieu_chinh_don_gia_tinh_lai_gia_von(phien, nv):
    """Giá sai 300.000/két, đúng 288.000/két: giá vốn = (87 × 12.222,22 + 48 × 12.000) / 135."""
    pid = _nhap(nv, NL_BIA, 2, 300_000, "két", "BHN-E2E", "2027-11-01")
    m = _man(phien(KHO), "F1.4.15")
    m.nut("Lập phiếu điều chỉnh").click()
    m.chon(m.o("Phiếu bị ghi sai"), nv.may.gt("SELECT so_phieu FROM phieu_nhap WHERE id = ?", (pid,)))
    m.nut("Đơn giá").click()
    m.page.get_by_label("Giá đúng " + BIA_NL).fill("288000")
    m.dien("Lý do", "Sai báo giá")
    m.nut("Lưu và ghi sổ").click()
    m.bao("Đã ghi sổ ĐC-")
    assert nv.may.gt("SELECT gia_von_binh_quan FROM nguyen_lieu WHERE id = 1") == pytest.approx((87 * 12_222.22 + 48 * 12_000) / 135, abs=0.5)


def test_dieu_chinh_luu_nhap_roi_xoa(phien, nv):
    pid = _nhap(nv, NL_BIA, 2, 300_000, "két", "BHN-E2E", "2027-11-01")
    truoc = nv.dem("phieu_dieu_chinh")
    m = _man(phien(KHO), "F1.4.15")
    m.nut("Lập phiếu điều chỉnh").click()
    m.chon(m.o("Phiếu bị ghi sai"), nv.may.gt("SELECT so_phieu FROM phieu_nhap WHERE id = ?", (pid,)))
    m.page.get_by_label("Số đúng " + BIA_NL).fill("46")
    m.dien("Lý do", "Đếm lại")
    m.nut("Lưu nháp").click()
    m.bao("Đã lưu nháp")
    assert _ton(nv, NL_BIA) == 135
    m.nut("Xóa nháp").click()
    m.xac_nhan("Xóa")
    m.bao("Đã xóa nháp")
    assert nv.dem("phieu_dieu_chinh") == truoc


def test_dieu_chinh_giam_duoi_luong_dang_giu_bi_chan(phien, nv):
    """QT-KH-04: 135 chai, đang giữ 100; sửa phiếu nhập 48 xuống 1 làm tồn còn 88 < 100."""
    pid = _nhap(nv, NL_BIA, 2, 300_000, "két", "BHN-E2E", "2027-11-01")
    nv.goi_mon(nv.mo_ban("B05"), {BIA: 50})
    nv.goi_mon(nv.mo_ban("B01"), {BIA: 50}, "B01")
    m = _man(phien(KHO), "F1.4.15")
    m.nut("Lập phiếu điều chỉnh").click()
    m.chon(m.o("Phiếu bị ghi sai"), nv.may.gt("SELECT so_phieu FROM phieu_nhap WHERE id = ?", (pid,)))
    m.page.get_by_label("Số đúng " + BIA_NL).fill("1")
    m.dien("Lý do", "Ghi nhầm")
    m.nut("Lưu và ghi sổ").click()
    m.bao_loi("đang giữ")
    assert _ton(nv, NL_BIA) == 135


def test_ton_kho_hien_so_le_bang_dau_phay(phien, nv):
    nv.goi_mon(nv.mo_ban("B05"), {NGO: 1})
    m = _man(phien(KHO), "F1.4.11")
    expect(m.dong("Ngô ngọt hạt đông lạnh")).to_contain_text("3,7 kg")
