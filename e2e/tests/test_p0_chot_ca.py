"""P0. Chốt ca thu ngân và chốt báo cáo ngày (F1.5.9, F1.7.6; QT-HD-07, QT-BC-01, QT-BC-04). Chạy ngày 15/11 vì ngày 14/11 mẫu đã chốt."""
from __future__ import annotations

import pytest
from playwright.sync_api import expect

from ho_tro.nghiep_vu import CHU_QUAN, COCA, QUAN_LY_B, THU_NGAN_TT
from pages.thu_ngan import ChotCa, ChotNgay, ThanhToan

pytestmark = pytest.mark.parametrize("may", [{"gio": "2026-11-15 21:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True, ids=["15-11"])


@pytest.fixture
def ca(phien, nv):
    """Ca đã thu 200.000 tiền mặt, tiền đầu ca 2.000.000: két phải có 2.200.000."""
    nv.ban_da_tra("B05", {COCA: 10})
    nv.nhan_dau_ca(2_000_000)
    m = ChotCa(phien(THU_NGAN_TT)).mo()
    expect(m.he_thong("Tiền mặt phải có trong két")).to_have_text("2.200.000")
    return m


def test_chot_ca_khop_tien(ca, nv):
    expect(ca.nut_gui).to_be_disabled()                     # chưa nhập số đếm
    ca.thuc_te("Tiền mặt").fill("2200000")
    expect(ca.page.get_by_text("Lý do chênh lệch")).to_have_count(0)
    ca.nut_gui.click()
    ca.bao("chờ quản lý ca nhận")
    p = nv.may.sql("SELECT trang_thai, da_bao_chu_quan, tien_dau_ca FROM phieu_chot_ca ORDER BY id DESC LIMIT 1")[0]
    assert p == {"trang_thai": "Chờ nhận", "da_bao_chu_quan": 0, "tien_dau_ca": 2_000_000}


@pytest.mark.parametrize("dem,hien,bao", [(2_199_999, "−1", 0), (2_150_000, "−50.000", 0), (2_149_999, "−50.001", 1), (2_250_000, "50.000", 0), (2_250_001, "50.001", 1)],
                         ids=["thieu-1-dong", "thieu-dung-50000", "thieu-50001", "thua-dung-50000", "thua-50001"])
def test_nguong_50000_bao_chu_quan(ca, nv, dem, hien, bao):
    truoc = nv.dem("thong_bao", "nhan_vien_id = 1")
    ca.thuc_te("Tiền mặt").fill(str(dem))
    expect(ca.lech("Tiền mặt phải có trong két")).to_have_text(hien)
    expect(ca.nut_gui).to_be_disabled()                     # lệch thì bắt buộc ghi lý do
    ca.dien("Lý do chênh lệch", "Trả nhầm tiền lẻ")
    ca.nut_gui.click()
    ca.bao("chờ quản lý ca nhận")
    assert nv.may.gt("SELECT da_bao_chu_quan FROM phieu_chot_ca ORDER BY id DESC LIMIT 1") == bao
    assert (nv.dem("thong_bao", "nhan_vien_id = 1") > truoc) == bool(bao)


def test_dem_tien_theo_menh_gia(ca):
    ca.nut("Đếm tiền theo mệnh giá").click()
    for so, to in ((500_000, 4), (100_000, 1), (50_000, 2)):
        ca.hop().get_by_label(f"Số tờ {so:,}".replace(",", ".")).fill(str(to))
    ca.hop().get_by_role("button", name="Dùng 2.200.000 đ").click()
    expect(ca.thuc_te("Tiền mặt")).to_have_value("2.200.000")
    expect(ca.nut_gui).to_be_enabled()


def test_quan_ly_tra_lai_thu_ngan_dem_lai_roi_nhan(ca, phien, nv):
    ca.thuc_te("Tiền mặt").fill("2100000")
    ca.dien("Lý do chênh lệch", "Thiếu 100.000 chưa rõ")
    ca.nut_gui.click()
    ca.bao("chờ quản lý ca nhận")
    q = ChotCa(phien(QUAN_LY_B)).mo()
    expect(q.page.get_by_text("Vượt ngưỡng nên đã báo chủ quán.")).to_be_visible()
    q.nut("Trả lại thu ngân đếm lại").click()
    nut = q.hop().get_by_role("button", name="Trả lại", exact=True)
    expect(nut).to_be_disabled()
    q.xac_nhan("Trả lại", "Đếm sót ngăn dưới")
    q.bao("Đã trả lại để đếm lại")
    ca.mo()
    expect(ca.page.get_by_text("Trả lại: Đếm sót ngăn dưới", exact=True)).to_be_visible()
    ca.thuc_te("Tiền mặt").fill("2200000")
    ca.nut("Gửi lại phiếu").click()
    ca.bao("Đã gửi lại")
    q.mo()
    q.nut("Xác nhận nhận bàn giao").click()
    q.bao("Đã nhận bàn giao")
    assert nv.may.gt("SELECT trang_thai FROM phieu_chot_ca ORDER BY id DESC LIMIT 1") == "Đã nhận"


def test_khong_chot_duoc_khi_con_hoa_don_tam(ca, nv):
    nv.lap_hd(nv.cho_thanh_toan("B03", {COCA: 1}))
    ca.thuc_te("Tiền mặt").fill("2200000")
    ca.nut_gui.click()
    ca.bao_loi("Còn hóa đơn tạm")
    assert nv.dem("phieu_chot_ca", "ngay_kd = '2026-11-15'") == 0


def test_hai_may_cung_chot_mot_ca(ca, phien, nv):
    b = ChotCa(phien(THU_NGAN_TT)).mo()
    for m in (ca, b):
        m.thuc_te("Tiền mặt").fill("2200000")
    ca.nut_gui.click()
    ca.bao("chờ quản lý ca nhận")
    b.nut_gui.click()
    b.bao_loi("đã có phiếu chốt ca")
    assert nv.dem("phieu_chot_ca", "ngay_kd = '2026-11-15'") == 1


def test_chot_ca_xong_khong_thu_them_duoc(ca, nv, phien):
    ca.thuc_te("Tiền mặt").fill("2200000")
    ca.nut_gui.click()
    ca.bao("chờ quản lý ca nhận")
    h = nv.lap_hd(nv.cho_thanh_toan("B03", {COCA: 1}))
    tt = ThanhToan(phien(THU_NGAN_TT)).mo_hd(h["id"])
    tt.tra()
    tt.bao_loi("đã chốt")
    assert nv.may.gt("SELECT trang_thai FROM hoa_don WHERE id = ?", (h["id"],)) == "Tạm"


def test_tien_hoan_coc_va_hoan_tien_tru_vao_tien_mat_phai_co(phien, nv):
    """QT-HD-07: đầu ca + thu hóa đơn + thu cọc − hoàn tiền − hoàn cọc, đều bằng tiền mặt."""
    h = nv.ban_da_tra("B05", {COCA: 10})                                                                    # +200.000
    p = nv.goi(THU_NGAN_TT, "POST", f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "Tính thừa",
               "dong": [{"dongHoaDonId": h["dong"][0]["id"], "soLuong": 1, "daPhucVu": True}]})
    nv.goi(QUAN_LY_B, "POST", f"/hoan-tien/{p['id']}/duyet")
    nv.goi(THU_NGAN_TT, "POST", f"/hoan-tien/{p['id']}/chi")                                                # −20.000
    nv.thu_coc(nv.dat_phong("P01", "2026-11-17 19:00:00"))                                                  # +150.000
    d = nv.dat_phong("P02", "2026-11-17 19:00:00", 2)
    nv.thu_coc(d)                                                                                           # +400.000
    nv.goi(QUAN_LY_B, "POST", f"/dat-ban/{d['id']}/huy", {"lyDo": "Khách bận", "benHuy": "Khách"})
    c = nv.goi(THU_NGAN_TT, "POST", f"/phieu-thu-coc/{nv.may.gt('SELECT max(id) FROM phieu_thu_coc')}/hoan-coc", {"phuongThucTtId": 1})
    nv.goi(QUAN_LY_B, "POST", f"/hoan-coc/{c['id']}/duyet", {})
    nv.goi(THU_NGAN_TT, "POST", f"/hoan-coc/{c['id']}/chi", {})                                             # −400.000
    nv.nhan_dau_ca(1_000_000)
    m = ChotCa(phien(THU_NGAN_TT)).mo()
    for chu, so in (("Tiền mặt thu theo hóa đơn", "200.000"), ("Tiền mặt hoàn cho khách", "−20.000"), ("Thu cọc decor bằng tiền mặt", "550.000"),
                    ("Hoàn cọc decor bằng tiền mặt", "−400.000"), ("Tiền mặt phải có trong két", "1.330.000")):
        expect(m.he_thong(chu)).to_have_text(so)


# ------------------------------------------------------------------ F1.7.6
def test_chua_chot_ca_thi_chua_chot_duoc_bao_cao(phien, nv):
    nv.ban_da_tra("B05", {COCA: 1})
    m = ChotNgay(phien(QUAN_LY_B)).mo()
    expect(m.nut_chot).to_be_disabled()
    expect(m.the("Việc còn mở trước khi chốt")).to_contain_text("phải xong mới chốt được")


def test_chot_bao_cao_ngay_roi_khoa_so_lieu(phien, nv):
    nv.ban_da_tra("B05", {COCA: 10})
    nv.nhan_dau_ca(0)
    nv.goi(THU_NGAN_TT, "POST", "/chot-ca", {"soThucTe": {x["ma"]: x["soHeThong"] for x in nv.goi(THU_NGAN_TT, "GET", "/chot-ca/xem-truoc")["dong"]}})
    for x in nv.may.sql("SELECT id FROM phieu_chot_ca WHERE ngay_kd = '2026-11-15'"):
        nv.goi(QUAN_LY_B, "POST", f"/chot-ca/{x['id']}/nhan")
    page = phien(QUAN_LY_B)
    m = ChotNgay(page).mo()
    page.get_by_label("Ghi chú của quản lý ca").fill("Mưa to từ 19 giờ, vắng khách sân")
    m.nut_chot.click()
    m.xac_nhan("Chốt và khóa")
    m.bao("Đã chốt.")
    expect(m.nut_chot).to_have_count(0)
    expect(page.get_by_text("Mưa to từ 19 giờ, vắng khách sân")).to_be_visible()
    mong = nv.may.gt("SELECT sum(tong_phai_tra) FROM v_hoa_don WHERE ngay_kd = '2026-11-15' AND trang_thai = 'Đã thanh toán'")
    assert mong
    # Chủ quán xem được, không chốt lại được
    c = ChotNgay(phien(CHU_QUAN)).mo("")
    expect(c.nut_chot).to_have_count(0)
    # Đã chốt thì không thu thêm vào ngày này (QT-BC-04)
    o = nv.cho_thanh_toan("B03", {COCA: 1})
    h = nv.lap_hd(o)
    tt = ThanhToan(phien(THU_NGAN_TT)).mo_hd(h["id"])
    tt.tra()
    tt.bao_loi("đã chốt")


def test_bao_cao_ngay_14_11_khop_bieu_mau_05(phien):
    """Mẫu 05: doanh thu thuần 48.650.000; tiền mặt 19.200.000, chuyển khoản 26.950.000, thẻ 2.500.000; ca B thiếu 20.000."""
    page = phien(CHU_QUAN)
    m = ChotNgay(page).mo()
    page.get_by_label("Ngày kinh doanh").fill("2026-11-14")
    expect(m.kpi("Doanh thu thuần")).to_have_text("48.650.000")
    expect(m.kpi("Chênh lệch chốt ca")).to_have_text("−20.000")
    dt = m.the("Doanh thu").first
    for so in ("19.200.000", "26.950.000", "2.500.000"):
        expect(dt).to_contain_text(so)
