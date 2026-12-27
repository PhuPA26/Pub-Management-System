"""P0. Thanh toán, tra cứu, hoàn tiền, cọc decor (F1.5.3, F1.5.5 – F1.5.8; QT-HD-04, 05, 06, 09, 11, QT-BG-11)."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import expect

from ho_tro.nghiep_vu import BAR, BIA, CHU_QUAN, COCA, GA, QUAN_LY_B, SDT_MAU, TEN, THU_NGAN_TT
from pages.co_so import tien
from pages.thu_ngan import HoanCoc, HoanTien, HoaDonBan, ThanhToan, ThuCoc, TraCuu


@pytest.fixture
def tt200(phien, nv):
    """Màn thanh toán của hóa đơn 200.000 (10 lon Coca)."""
    h = nv.lap_hd(nv.cho_thanh_toan("B05", {COCA: 10}))
    return ThanhToan(phien(THU_NGAN_TT)).mo_hd(h["id"])


# ------------------------------------------------------------------ F1.5.3
def test_tien_mat_mac_dinh_dung_so_phai_tra(tt200, nv, ban_in):
    expect(tt200.so_tien("Tiền mặt")).to_have_value("200.000")
    tt200.tra()
    tt200.mong_da_tra("B05", 200_000)
    assert len(ban_in(tt200.page)) == 1
    k = nv.may.sql("SELECT so_tien, tien_khach_dua FROM khoan_thanh_toan ORDER BY id DESC LIMIT 1")[0]
    assert k == {"so_tien": 200_000, "tien_khach_dua": 200_000}


@pytest.mark.parametrize("so,duoc", [("199999", False), ("200000", True), ("200001", False), ("0", False), ("", False)],
                         ids=["thieu-1-dong", "du", "thua-1-dong", "so-0", "trong"])
def test_tong_khoan_phai_bang_tong_phai_tra(tt200, so, duoc):
    tt200.so_tien("Tiền mặt").fill(so)
    expect(tt200.nut_tra).to_be_enabled() if duoc else expect(tt200.nut_tra).to_be_disabled()


@pytest.mark.parametrize("dua,duoc,thua", [("199999", False, None), ("200000", True, None), ("500000", True, "300.000")], ids=["thieu-1-dong", "vua-du", "dua-500"])
def test_tien_khach_dua(tt200, dua, duoc, thua):
    tt200.khach_dua.fill(dua)
    if not duoc:
        expect(tt200.nut_tra).to_be_disabled()
        expect(tt200.page.get_by_text("Tiền khách đưa ít hơn số tiền mặt phải thu.")).to_be_visible()
        return
    tt200.tra()
    tt200.mong_da_tra("B05", 200_000)
    if thua:
        expect(tt200.da_tra).to_contain_text(f"Trả lại khách {thua} đ")


@pytest.mark.parametrize("pt", ["Chuyển khoản", "Thẻ", "Ví điện tử"])
def test_khong_tien_mat_phai_co_ma_giao_dich(tt200, nv, pt):
    tt200.bo("Tiền mặt")
    tt200.them(pt)
    expect(tt200.nut_tra).to_be_disabled()
    tt200.ma_gd(pt).fill("   ")
    expect(tt200.nut_tra).to_be_disabled()
    tt200.ma_gd(pt).fill("FT26318-E2E")
    tt200.tra()
    tt200.mong_da_tra("B05", 200_000)
    assert nv.may.gt("SELECT ma_giao_dich FROM khoan_thanh_toan ORDER BY id DESC LIMIT 1") == "FT26318-E2E"


def test_ket_hop_tien_mat_va_chuyen_khoan(tt200, nv):
    tt200.so_tien("Tiền mặt").fill("150000")
    tt200.them("Chuyển khoản")
    expect(tt200.so_tien("Chuyển khoản")).to_have_value("50.000")       # tự điền phần còn lại
    expect(tt200.page.get_by_text("Thông tin chuyển khoản")).to_be_visible()
    tt200.ma_gd("Chuyển khoản").fill("FT-1")
    tt200.tra()
    tt200.mong_da_tra("B05", 200_000)
    assert [x["so_tien"] for x in nv.may.sql("SELECT so_tien FROM khoan_thanh_toan ORDER BY id DESC LIMIT 2")] == [50_000, 150_000]


def test_bam_dup_thanh_toan_chi_thu_mot_lan(tt200, nv):
    truoc = nv.dem("khoan_thanh_toan")
    tt200.nut_tra.dblclick()
    tt200.mong_da_tra("B05", 200_000)
    assert nv.dem("khoan_thanh_toan") == truoc + 1
    expect(tt200.page.locator(".content > .b-danger")).to_have_count(0)


def test_hai_may_cung_thanh_toan_mot_hoa_don(phien, nv):
    h = nv.lap_hd(nv.cho_thanh_toan("B05", {COCA: 10}))
    a, b = (ThanhToan(phien(THU_NGAN_TT)).mo_hd(h["id"]) for _ in range(2))
    a.tra()
    a.mong_da_tra("B05", 200_000)
    b.tra()
    b.bao_loi("Đã thanh toán")
    assert nv.dem("khoan_thanh_toan", "hoa_don_id = ?", (h["id"],)) == 1


def test_mat_mang_khi_bam_thanh_toan_roi_bam_lai(tt200, nv):
    page = tt200.page
    page.route("**/thanh-toan", lambda r: r.abort())
    tt200.tra()
    tt200.bao_loi("Không kết nối được máy chủ")
    page.unroute("**/thanh-toan")
    tt200.tra()
    tt200.mong_da_tra("B05", 200_000)


def test_phan_hoi_thanh_toan_bi_mat_thi_khong_thu_hai_lan(tt200, nv):
    """Máy chủ đã ghi tiền nhưng phản hồi rớt mạng: bấm lại không được thu thêm, màn phải báo đã thanh toán."""
    page, truoc = tt200.page, nv.dem("khoan_thanh_toan")

    def rot(r):
        r.fetch()
        r.abort()
    page.route("**/thanh-toan", rot, times=1)
    tt200.tra()
    tt200.mong_da_tra("B05", 200_000)
    assert nv.dem("khoan_thanh_toan") == truoc + 1


def test_hoa_don_0_dong_van_dong_ban_duoc(phien, nv):
    """Chủ quán duyệt giảm hết: tổng phải trả 0, không có khoản nào (QT-HD-02: tổng sau giảm không âm)."""
    o = nv.cho_thanh_toan("B05", {COCA: 1})
    nv.lap_hd(o)
    g = nv.goi(THU_NGAN_TT, "POST", f"/order/{o}/de-nghi-giam-gia", {"loaiGiam": "Số tiền", "mucGiam": 20_000, "nhomLyDo": "Sự cố", "lyDoChiTiet": "Đổ nước"})
    nv.goi(CHU_QUAN, "POST", f"/giam-gia/{g['id']}/duyet")
    page = phien(THU_NGAN_TT)
    m = HoaDonBan(page).mo_order(o).lap()
    m.mong_tong(0)
    m.nut_thanh_toan.click()
    tt = ThanhToan(page)
    tt.tra()
    tt.mong_da_tra("B05", 0)
    assert nv.trang_thai_ban("B05") == "Chờ dọn"


# ------------------------------------------------------------------ F1.5.5 tra cứu, in lại
def test_tra_cuu_va_in_lai(phien, nv, ban_in):
    h = nv.ban_da_tra("B05", {COCA: 10})
    page = phien(THU_NGAN_TT)
    m = TraCuu(page).mo()
    page.get_by_placeholder("Số hóa đơn").fill(h["soHoaDon"])
    expect(page.locator(".list .li")).to_have_count(1)
    m.muc(h["soHoaDon"]).click()
    page.get_by_role("button", name="In lại 80 mm").click()
    m.bao("Đã in lần")
    assert len(ban_in(page)) == 1 and h["soHoaDon"] in ban_in(page)[0]


def test_tra_cuu_loc_ban_ngay_va_khong_co_ket_qua(phien, nv):
    nv.ban_da_tra("B05", {COCA: 1})
    page = phien(QUAN_LY_B)
    TraCuu(page).mo()
    page.get_by_label("Ngày kinh doanh").fill("2026-11-14")
    page.get_by_label("Bàn").fill("b05")
    expect(page.locator(".list .li").first).to_contain_text("B05")
    page.get_by_label("Bàn").fill("Z99")
    expect(page.get_by_text("Không tìm thấy hóa đơn.")).to_be_visible()
    expect(page.get_by_role("link", name="Lập phiếu hoàn tiền")).to_have_count(0)       # quản lý ca không lập phiếu hoàn


# ------------------------------------------------------------------ F1.5.6 hoàn tiền (QT-HD-05, 06)
def _ton_coca(nv) -> float:
    return nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 2")


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 20:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True, ids=["15-11"])
def test_hoan_tien_mon_chua_phuc_vu_quan_ly_duyet_va_nhap_lai_kho(phien, nv):
    h = nv.ban_da_tra("B05", {COCA: 10}, sdt=SDT_MAU)
    ton, diem = _ton_coca(nv), nv.may.gt("SELECT diem_hien_co FROM tai_khoan_khach WHERE id = 1")
    m = HoanTien(phien(THU_NGAN_TT)).lap_cho(h["id"])
    expect(m.nut_gui).to_be_disabled()
    m.hoan(TEN[COCA], 5, da_phuc_vu=False)
    expect(m.nut_gui).to_be_disabled()
    m.dien("Lý do", "Tính thừa 5 lon")
    m.dien("Phương thức hoàn", "Tiền mặt")
    expect(m.nut_gui).to_have_text("Gửi duyệt hoàn " + tien(100_000))
    m.nut_gui.click()
    m.bao("chờ quản lý ca duyệt")
    assert _ton_coca(nv) == ton, "Chưa duyệt thì chưa nhập lại kho"
    d = HoanTien(phien(QUAN_LY_B)).mo()
    d.nut_duyet.first.click()
    d.xac_nhan("Duyệt")
    d.bao("Đã duyệt HT-")
    assert _ton_coca(nv) == ton + 5
    assert nv.may.gt("SELECT diem_hien_co FROM tai_khoan_khach WHERE id = 1") == diem - 10


def test_mon_da_phuc_vu_khong_duoc_hoan_nhap_kho(phien, nv):
    """QT-HD-06 chỉ hoàn nhập món chưa phục vụ. Bia đã mang ra bàn thì bỏ dấu "Đã phục vụ" cũng không được nhập lại kho."""
    o = nv.mo_ban("B05")
    d = nv.goi_mon(o, {BIA: 5})[BIA]
    nv.lam_xong(d, BAR)
    nv.goi(nv.phuc_vu_cua("B05"), "POST", f"/order/dong/{d}/da-phuc-vu")
    h = nv.tra(nv.lap_hd(o))
    ton = nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1")
    m = HoanTien(phien(THU_NGAN_TT)).lap_cho(h["id"])
    m.nut("Thêm " + TEN[BIA]).click()
    o_tich = m.dong(TEN[BIA]).get_by_role("checkbox")
    if o_tich.is_enabled():
        o_tich.uncheck()
    m.dien("Lý do", "Khách khiếu nại")
    m.dien("Phương thức hoàn", "Chuyển khoản")
    m.nut_gui.click()
    m.bao("chờ quản lý ca duyệt")
    q = HoanTien(phien(QUAN_LY_B)).mo()
    q.nut_duyet.first.click()
    q.xac_nhan("Duyệt")
    q.bao("Đã duyệt HT-")
    assert nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1") == ton, "Bia đã phục vụ lại được cộng vào tồn kho"


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 20:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True, ids=["15-11"])
def test_khong_hoan_qua_so_luong_da_tinh(phien, nv):
    h = nv.ban_da_tra("B05", {COCA: 2})
    m = HoanTien(phien(THU_NGAN_TT)).lap_cho(h["id"])
    m.hoan(TEN[COCA], 3)
    expect(m.nut_gui).to_have_text("Gửi duyệt hoàn " + tien(40_000))


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 20:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True, ids=["15-11"])
def test_hoan_lan_hai_vuot_phan_con_lai_bi_chan(phien, nv):
    h = nv.ban_da_tra("B05", {COCA: 2})
    page = phien(THU_NGAN_TT)
    m = HoanTien(page).lap_cho(h["id"])
    for lan in (1, 2):
        m.lap_cho(h["id"])
        m.hoan(TEN[COCA], 2)
        m.dien("Lý do", f"Lần {lan}")
        m.dien("Phương thức hoàn", "Tiền mặt")
        m.nut_gui.click()
        m.bao("Đã gửi HT-") if lan == 1 else expect(page.locator(".b-danger").first).to_be_visible()
    assert nv.may.gt("SELECT sum(so_tien_hoan) FROM phieu_hoan_tien WHERE hoa_don_id = ?", (h["id"],)) == 40_000


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 20:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True, ids=["15-11"])
def test_sua_tien_hoan_lon_hon_tien_mon_bi_chan(phien, nv):
    h = nv.ban_da_tra("B05", {COCA: 2, GA: 1})
    page = phien(THU_NGAN_TT)
    m = HoanTien(page).lap_cho(h["id"])
    m.hoan(TEN[COCA], 1)
    page.get_by_label("Tiền hoàn " + TEN[COCA]).fill("90000")              # một lon giá 20.000
    m.dien("Lý do", "Gõ nhầm số tiền")
    m.dien("Phương thức hoàn", "Tiền mặt")
    if m.nut_gui.is_enabled():
        m.nut_gui.click()
        expect(page.locator(".b-danger").first).to_be_visible()
    assert nv.dem("phieu_hoan_tien", "hoa_don_id = ?", (h["id"],)) == 0


def test_hoan_chuyen_khoan_phai_co_ma_khi_chi(phien, nv):
    h = nv.ban_da_tra("B05", {COCA: 1})
    m = HoanTien(phien(THU_NGAN_TT)).lap_cho(h["id"])
    m.hoan(TEN[COCA], 1)
    m.dien("Lý do", "Trả nhầm")
    m.dien("Phương thức hoàn", "Chuyển khoản")
    m.nut_gui.click()
    m.bao("Đã gửi HT-")
    d = HoanTien(phien(QUAN_LY_B)).mo()
    d.nut_duyet.first.click()
    d.xac_nhan("Duyệt")
    d.bao("Đã duyệt HT-")
    expect(d.page.get_by_text("Chờ thu ngân chi tiền cho khách.")).to_be_visible()
    m.mo()
    m.nut_chi.click()
    chi = m.hop().get_by_role("button", name="Đã chi", exact=True)
    expect(chi).to_be_disabled()
    m.dien("Mã giao dịch hoàn", "FT-HOAN-1", m.hop())
    chi.click()
    m.bao("Đã chi HT-")
    expect(m.nut_chi).to_have_count(0)
    expect(m.page.locator(".kv")).to_contain_text("FT-HOAN-1")


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 20:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True, ids=["15-11"])
def test_tu_choi_hoan_tien_phai_co_ly_do(phien, nv):
    h = nv.ban_da_tra("B05", {COCA: 1})
    dong = h["dong"][0]["id"]
    nv.goi(THU_NGAN_TT, "POST", f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "Thử", "dong": [{"dongHoaDonId": dong, "soLuong": 1}]})
    d = HoanTien(phien(QUAN_LY_B)).mo()
    d.nut("Từ chối").first.click()
    nut = d.hop().get_by_role("button", name="Từ chối", exact=True)
    expect(nut).to_be_disabled()
    d.xac_nhan("Từ chối", "Không đúng món")
    d.bao("Đã từ chối HT-")
    expect(d.page.locator(".kv")).to_contain_text("Không đúng món")


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 20:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True)
def test_hoan_tien_qua_ngay_kinh_doanh_do_chu_quan_duyet(phien, nv):
    """QT-HD-05, QT-BC-04: hóa đơn 14/11 hoàn ngày 15/11 (báo cáo 14/11 đã chốt) thì chủ quán duyệt và ngày 14/11 có ghi chú."""
    h = nv.may.sql("SELECT h.id, m.ten FROM hoa_don h JOIN dong_hoa_don d ON d.hoa_don_id = h.id JOIN dong_order o ON o.id = d.dong_order_id"
                   " JOIN mon m ON m.id = o.mon_id WHERE h.ngay_kd = '2026-11-14' AND h.trang_thai = 'Đã thanh toán' AND h.id NOT IN"
                   " (SELECT hoa_don_id FROM phieu_hoan_tien) ORDER BY h.id LIMIT 1")[0]
    m = HoanTien(phien(THU_NGAN_TT)).lap_cho(h["id"])
    m.hoan(h["ten"], 1)
    m.dien("Lý do", "Khách báo tính thừa hôm qua")
    m.dien("Phương thức hoàn", "Tiền mặt")
    m.nut_gui.click()
    m.bao("chờ chủ quán duyệt")
    q = HoanTien(phien(QUAN_LY_B)).mo()
    expect(q.page.get_by_text("Chờ chủ quán duyệt.")).to_be_visible()
    expect(q.nut_duyet).to_have_count(0)
    c = HoanTien(phien(CHU_QUAN)).mo()
    c.nut_duyet.click()
    c.xac_nhan("Duyệt")
    c.bao("Đã duyệt HT-")
    assert nv.dem("ghi_chu_bao_cao", "ngay_kd = '2026-11-14' AND loai_chung_tu = 'Phiếu hoàn tiền'") >= 1


# ------------------------------------------------------------------ F1.5.7 thu cọc, F1.5.8 hoàn cọc
KHONG_COC = "Không có yêu cầu decor nào chờ cọc."


def test_khong_co_coc_cho_thu(phien):
    expect(ThuCoc(phien(THU_NGAN_TT)).mo().page.get_by_text(KHONG_COC)).to_be_visible()


@pytest.mark.parametrize("pt,ma", [("Tiền mặt", None), ("Chuyển khoản", "FT-COC-1")])
def test_thu_coc_50_phan_tram(phien, nv, pt, ma):
    """QT-BG-11: cọc 50% phí decor. Gói Cơ bản 300.000 → 150.000."""
    d = nv.dat_phong("P01")
    page = phien(THU_NGAN_TT)
    m = ThuCoc(page).mo()
    expect(m.nut_thu).to_have_text("Thu cọc " + tien(150_000))
    page.get_by_role("button", name=pt, exact=True).click()
    if ma:
        expect(m.nut_thu).to_be_disabled()
        m.dien("Mã giao dịch", ma)
    m.nut_thu.click()
    expect(page.get_by_text(KHONG_COC)).to_be_visible()
    assert nv.may.gt("SELECT trang_thai FROM yeu_cau_decor WHERE dat_ban_id = ?", (d["id"],)) == "Đã xác nhận"
    assert nv.may.gt("SELECT so_tien FROM phieu_thu_coc ORDER BY id DESC LIMIT 1") == 150_000


@pytest.mark.parametrize("gio,duoc", [("2026-11-15 17:59:00", True), ("2026-11-15 18:01:00", False)], ids=["truoc-han", "qua-han-1-phut"])
@pytest.mark.parametrize("may", [{"gio": "2026-11-15 17:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True)
def test_han_coc_la_gio_bat_dau_chuan_bi(phien, nv, may, gio, duoc):
    """Đặt gói Cơ bản sát giờ: hẹn 21:30, phải xong 21:00, chuẩn bị 60 phút nên hạn cọc là giờ bắt đầu chuẩn bị (QT-BG-11)."""
    d = nv.dat_phong("P01", "2026-11-15 21:30:00")
    han = nv.may.gt("SELECT han_coc FROM yeu_cau_decor WHERE dat_ban_id = ?", (d["id"],))
    assert han == "2026-11-15 20:00:00"
    may.dat_gio(gio.replace("17:59", "19:58").replace("18:01", "20:01"))
    page = phien(THU_NGAN_TT)
    m = ThuCoc(page)
    _tra_sau(page, truoc="**/api/coc/cho-thu", sau="/dong-ho")
    m.mo()
    expect(m.nut_thu).to_be_enabled() if duoc else expect(m.nut_thu).to_be_disabled()
    if not duoc:
        expect(page.get_by_text("đã quá hạn").first).to_be_visible()


def _tra_sau(page, truoc: str, sau: str) -> None:
    """Giữ trả lời của đường dẫn `truoc` tới khi trang đã nhận trả lời của `sau`, để thứ tự hai lượt tải không còn ngẫu nhiên."""
    cho, xong = [], []

    def giu(r):
        r.continue_() if xong else cho.append(r)

    def nhan(req):
        if sau in req.url and not xong:
            xong.append(1)
            for r in cho:
                r.continue_()
    page.route(truoc, giu)
    page.on("requestfinished", nhan)


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 17:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True, ids=["15-11"])
def test_qua_han_coc_ma_dong_ho_ve_cham_van_khong_cho_thu(phien, nv, may):
    """Danh sách chờ cọc về trước đồng hồ máy chủ: có đồng hồ rồi thì màn phải tính lại hạn, không được để nút Thu cọc mở."""
    nv.dat_phong("P01", "2026-11-15 21:30:00")             # hạn cọc 20:00
    may.dat_gio("2026-11-15 20:05:00")
    page = phien(THU_NGAN_TT)
    m = ThuCoc(page)
    cho = []
    page.route("**/dong-ho*", lambda r: cho.append(r))
    m.mo()
    expect(m.nut_thu).to_be_visible()
    for r in cho:
        r.continue_()
    page.unroute("**/dong-ho*")
    expect(page.get_by_text("20:05").first).to_be_visible()                 # đồng hồ trên thanh đầu đã đúng
    expect(page.get_by_text("đã quá hạn").first).to_be_visible()
    expect(m.nut_thu).to_be_disabled()


def _dat_da_coc(nv, pt=1, ma=None) -> dict:
    d = nv.dat_phong("P01", "2026-11-16 19:00:00")
    nv.thu_coc(d, pt, ma)
    return d


def _huy(nv, d) -> dict:
    return nv.goi(QUAN_LY_B, "POST", f"/dat-ban/{d['id']}/huy", {"lyDo": "Khách bận", "benHuy": "Khách"})


@pytest.mark.parametrize("gio,hoan", [("18:58:00", True), ("19:00:00", True), ("19:01:00", False)], ids=["som-hon-24h", "dung-24h", "muon-1-phut"])
@pytest.mark.parametrize("may", [{"gio": "2026-11-15 17:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True)
def test_moc_24_gio_hoan_coc(phien, nv, may, gio, hoan):
    """QT-BG-11: tiệc 19:00, hủy lúc 19:00 hôm trước được hoàn, 19:01 bị giữ cọc."""
    d = _dat_da_coc(nv)
    may.dat_gio("2026-11-15 " + gio)
    _huy(nv, d)
    page = phien(THU_NGAN_TT)
    HoanCoc(page).mo()
    lap = page.get_by_role("button", name="Lập phiếu hoàn 150.000 đ")
    if hoan:
        expect(lap).to_be_visible()
    else:
        expect(page.locator(".list, .card").first).to_be_visible()
        expect(lap).to_have_count(0)
        assert nv.may.gt("SELECT trang_thai FROM phieu_thu_coc ORDER BY id DESC LIMIT 1") != "Đang giữ"


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 17:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True)
def test_hoan_coc_tu_choi_gui_lai_duyet_chi(phien, nv):
    """QT-HD-11: lập phiếu → quản lý ca từ chối → gửi lại → duyệt → chi. Cọc chuyển khoản phải có mã giao dịch khi chi."""
    _huy(nv, _dat_da_coc(nv, 2, "FT-COC"))
    tn, ql = phien(THU_NGAN_TT), phien(QUAN_LY_B)
    m = HoanCoc(tn).mo()
    tn.get_by_role("button", name="Lập phiếu hoàn 150.000 đ").click()
    m.bao("Đã gửi phiếu hoàn cọc, chờ quản lý ca duyệt")
    q = HoanCoc(ql).mo()
    q.muc("Chờ duyệt").click()
    q.nut("Từ chối").click()
    q.xac_nhan("Từ chối", "Thiếu số tài khoản khách")
    q.bao("Đã từ chối hoàn cọc")
    m.mo().muc("Từ chối").click()
    expect(tn.locator(".kv")).to_contain_text("Thiếu số tài khoản khách")
    tn.get_by_role("button", name="Gửi duyệt lại 150.000 đ").click()
    m.bao("Đã gửi phiếu hoàn cọc")
    q.mo().muc("Chờ duyệt").click()
    ql.get_by_role("button", name="Duyệt hoàn 150.000 đ").click()
    q.bao("Đã duyệt, thu ngân chi tiền cho khách")
    m.mo().muc("Đã duyệt").click()
    chi = tn.get_by_role("button", name="Xác nhận đã chi 150.000 đ")
    expect(chi).to_be_disabled()
    m.dien("Mã giao dịch hoàn", "FT-CHI-1")
    chi.click()
    m.xac_nhan("Xác nhận")
    m.bao("Đã ghi chi tiền hoàn cọc")
    assert nv.may.gt("SELECT trang_thai FROM phieu_thu_coc ORDER BY id DESC LIMIT 1") == "Đã hoàn"


@pytest.mark.parametrize("may", [{"gio": "2026-11-14 16:30:00"}], indirect=True)
def test_tiec_decor_tru_coc_khong_giam_khong_phu_thu(phien, nv, may):
    """QT-HD-09: phí decor không giảm, không phụ thu; trừ cọc. Tiệc: 6 gà 1.080.000, KM-11 −54.000, phụ thu 10% 103.000 (làm tròn),
    decor 300.000 − 150.000. Phải trả 1.026.000 + 102.600→103.000 + 150.000 = 1.279.000. Điểm tính trên tiền món (QT-KQ-03): 112."""
    d = nv.dat_phong("P01", "2026-11-14 21:00:00")
    nv.thu_coc(d)
    y = nv.yeu_cau(d["id"])
    assert y
    may.dat_gio("2026-11-14 20:50:00")
    v = nv.may.gt("SELECT id FROM viec_decor WHERE yeu_cau_decor_id = ?", (y,))
    if v is None:
        pytest.fail("Thu cọc xong mà không sinh việc decor (QT-BG-12)")
    r = nv.goi(QUAN_LY_B, "POST", "/ban/P01/xep", {"soKhach": 8, "nhanDatTruoc": True, "datBanId": d["id"]})
    o = r["order"]["id"]
    nv.goi_mon(o, {GA: 6}, "P01")
    page = phien(THU_NGAN_TT)
    m = HoaDonBan(page).mo_order(o).lap()
    expect(m.dong_tien("Phí decor")).to_have_text("300.000 đ − 150.000 đ")
    expect(m.dong_tien("Phụ thu")).to_have_text(tien(103_000))
    m.mong_tong(1_279_000)
    m.gan(SDT_MAU)
    expect(page.get_by_text("gắn bằng")).to_be_visible()
    m.nut_thanh_toan.click()
    tt = ThanhToan(page)
    tt.tra()
    tt.mong_da_tra("P01", 1_279_000)
    expect(tt.da_tra).to_contain_text(re.compile(r"cộng 112 điểm"))
