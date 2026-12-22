"""P0. Bán hàng trọn vòng: xếp bàn, gọi món, chế biến, bưng, thanh toán, dọn (F1.1.1, F1.2.1, F1.2.2, F1.2.4, F1.5.1, F1.5.3)."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import expect

from ho_tro.nghiep_vu import (BAR, BEP, BIA, COCA, GA, LAU, NGO, PHUC_VU_SAN, PHUC_VU_T1, QUAN_LY_B, TEN, THU_NGAN_BAN, THU_NGAN_TT)
from pages.ban_hang import BanKhuVuc, ManBep, OrderBan, SoDoBan
from pages.co_so import tien
from pages.thu_ngan import HoaDonBan, ThanhToan


def test_tron_vong_ban_hang_nam_may(phien, nv, ban_in):
    """Năm người trên năm máy bán xong một bàn; đối chiếu tiền, tồn kho và trạng thái bàn."""
    ton_bia = nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1")
    # Thu ngân phụ trách bàn xếp khách
    ban = SoDoBan(phien(THU_NGAN_BAN)).mo().chon("B05", 4)
    ban.xep()
    expect(ban.the_ban).to_contain_text("Đã xếp 4 khách vào B05")
    expect(ban.trang_thai("B05")).to_have_text("Đang phục vụ")
    # Phục vụ gọi món
    pv = phien(PHUC_VU_T1)
    kv = BanKhuVuc(pv).mo()
    kv.ban("B05").click()
    pv.get_by_role("link", name="Mở order B05").click()
    o = OrderBan(pv)
    o.them(TEN[LAU])
    o.them(TEN[BIA], 3, "lấy bia lạnh")
    o.gui()
    expect(o.thong_bao).to_contain_text("Đã gửi 2 món xuống bếp, bar.")
    # Bếp và bar
    bep, bar = ManBep(phien(BEP)).mo(), ManBep(phien(BAR)).mo()
    expect(bep.phieu("B05", TEN[LAU])).to_be_visible()
    expect(bep.phieu(TEN[BIA])).to_have_count(0)
    expect(bar.phieu("B05", TEN[BIA])).to_contain_text("lấy bia lạnh")
    for m, mon in ((bep, LAU), (bar, BIA)):
        m.bat_dau("B05", TEN[mon])
        m.xong("B05", TEN[mon])
        expect(m.cho_bung(TEN[mon])).to_be_visible()
    # Phục vụ bưng ra, yêu cầu thanh toán
    for mon in (LAU, BIA):
        o.dong(TEN[mon]).get_by_role("button", name="Đã phục vụ").click()
        expect(o.dong(TEN[mon]).locator(".tag")).to_have_text("Đã phục vụ")
    o.nut("Yêu cầu thanh toán").click()
    expect(o.thong_bao).to_contain_text("Đã báo thu ngân, bàn chờ thanh toán.")
    # Thu ngân thanh toán lập hóa đơn và thu tiền: 280.000 + 3 × 18.000 = 334.000
    tn = phien(THU_NGAN_TT)
    hd = HoaDonBan(tn).mo()
    expect(tn.locator(".li").filter(has_text="B05")).to_be_visible()
    hd.lap().mong_tong(334_000)
    hd.nut_thanh_toan.click()
    tt = ThanhToan(tn)
    tt.khach_dua.fill("500000")
    tt.tra()
    tt.mong_da_tra("B05", 334_000)
    expect(tn.locator(".banner.b-success")).to_contain_text("Trả lại khách 166.000 đ")
    assert len(ban_in(tn)) == 1 and "334.000" in ban_in(tn)[0]
    # Kho trừ theo định mức, order đóng, bàn chờ dọn rồi về Trống
    assert nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1") == ton_bia - 3
    assert nv.may.gt("SELECT luong_dang_giu FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1") == 0
    assert nv.trang_thai_ban("B05") == "Chờ dọn"
    kv = BanKhuVuc(pv).mo()
    kv.ban("B05").click()
    kv.nut("Dọn xong").first.click()
    expect(pv.locator(".banner.b-success").first).to_contain_text("B05 đã dọn xong, về Trống.")
    assert nv.trang_thai_ban("B05") == "Trống"


# ------------------------------------------------------------------ F1.1.1 xếp bàn
def test_thu_ngan_thanh_toan_khong_xep_duoc_ban_thuong(phien):
    m = SoDoBan(phien(THU_NGAN_TT)).mo().chon("B05")
    expect(m.nut_xep).to_be_disabled()
    expect(m.the_ban).to_contain_text("đang trực thu ngân thanh toán ca B nên không xếp bàn")


def test_thu_ngan_ban_khong_xep_duoc_phong_vip(phien):
    m = SoDoBan(phien(THU_NGAN_BAN)).mo().chon("P02")
    expect(m.nut_xep).to_be_disabled()
    expect(m.the_ban).to_contain_text("Phòng VIP chỉ quản lý ca xếp.")


def test_chuyen_yeu_cau_vip_cho_quan_ly_ca(phien, nv):
    """QT-BG-01: thu ngân thử xếp phòng VIP thì "yêu cầu được chuyển cho quản lý ca"."""
    page = phien(THU_NGAN_BAN)
    m = SoDoBan(page).mo().chon("P02")
    truoc = nv.dem("thong_bao", "nhan_vien_id = 2")
    m.nut("Chuyển yêu cầu VIP").click()
    expect(page.locator(".banner.b-success, [role=dialog]").first).to_be_visible()
    assert nv.dem("thong_bao", "nhan_vien_id = 2") > truoc


def test_quan_ly_ca_thay_yeu_cau_vip_va_mo_dung_man(phien):
    m = SoDoBan(phien(THU_NGAN_BAN)).mo().chon("P02", 8)
    m.nut("Chuyển yêu cầu VIP").click()
    m.bao("Đã chuyển yêu cầu phòng VIP 8 khách, phòng P02 cho quản lý ca Đỗ Minh Tuấn")
    page = phien(QUAN_LY_B)
    page.goto("/man-hinh/F1-1-5")
    page.get_by_role("button", name="Thông báo").click()
    page.get_by_text("8 khách đang ở quầy, muốn phòng P02").click()
    expect(page).to_have_url(re.compile("/man-hinh/F1-1-1$"))


def test_thu_ngan_thanh_toan_khong_co_nut_chuyen_vip(phien):
    m = SoDoBan(phien(THU_NGAN_TT)).mo()
    expect(m.page.get_by_text("Phòng VIP P01–P04 chỉ quản lý ca xếp")).to_be_visible()
    expect(m.nut("Chuyển yêu cầu VIP")).to_have_count(0)

def test_quan_ly_ca_xep_phong_vip_nhung_khong_xep_ban_thuong(phien, nv):
    m = SoDoBan(phien(QUAN_LY_B)).mo().chon("B05")
    expect(m.nut_xep).to_be_disabled()
    m.chon("P02", 10)
    m.xep()
    expect(m.the_ban).to_contain_text("Đã xếp 10 khách vào P02")
    assert nv.trang_thai_ban("P02") == "Đang phục vụ"


@pytest.mark.parametrize("so,qua", [(1, False), (6, False), (7, True)], ids=["1-khach", "dung-6-cho", "7-khach"])
def test_so_khach_so_voi_so_cho(phien, nv, so, qua):
    m = SoDoBan(phien(THU_NGAN_BAN)).mo().chon("B05", so)
    expect(m.the_ban.get_by_text(f"{so} khách nhiều hơn 6 chỗ")).to_have_count(1 if qua else 0)
    m.xep()
    expect(m.the_ban).to_contain_text(f"Đã xếp {so} khách vào B05")
    assert nv.may.gt("SELECT so_khach FROM don_goi_mon ORDER BY id DESC LIMIT 1") == so


def test_khong_giam_so_khach_duoi_1(phien):
    m = SoDoBan(phien(THU_NGAN_BAN)).mo().chon("B05", 1)
    m.the_ban.get_by_role("button", name="Bớt 1 khách").click()
    expect(m.the_ban.locator(".stepper b")).to_have_text("1")


def test_ghep_ban_lien_ke_mo_mot_order(phien, nv):
    page = phien(THU_NGAN_BAN)
    m = SoDoBan(page).mo().chon("B05", 10)
    page.get_by_label("B06 (6 chỗ)").check()
    expect(m.the_ban.get_by_text("nhiều hơn")).to_have_count(0)
    m.xep()
    expect(m.the_ban).to_contain_text("ghép B06")
    assert [nv.trang_thai_ban(b) for b in ("B05", "B06")] == ["Đang phục vụ"] * 2
    assert nv.dem("don_goi_mon", "trang_thai = 'Đang mở'") == 1


def test_ban_lien_ke_dang_dung_khong_ghep_duoc(phien, nv):
    nv.mo_ban("B06")
    page = phien(THU_NGAN_BAN)
    SoDoBan(page).mo().chon("B05")
    expect(page.get_by_label(re.compile("^B06 "))).to_be_disabled()


def test_ban_dang_phuc_vu_khong_xep_them_khach(phien, nv):
    nv.mo_ban("B05")
    m = SoDoBan(phien(THU_NGAN_BAN)).mo().chon("B05")
    expect(m.nut_xep).to_be_disabled()
    expect(m.the_ban).to_contain_text("không ở trạng thái Trống")


def test_hai_may_cung_xep_mot_ban_chi_mot_order(phien, nv):
    a, b = (SoDoBan(phien(THU_NGAN_BAN)).mo().chon("B05", 3) for _ in range(2))
    a.xep()
    expect(a.the_ban).to_contain_text("Đã xếp 3 khách")
    b.xep()
    expect(b.the_ban.locator(".b-danger")).to_contain_text("B05")
    assert nv.dem("don_goi_mon", "trang_thai = 'Đang mở'") == 1


def test_bam_dup_nut_xep_chi_mo_mot_order(phien, nv):
    m = SoDoBan(phien(THU_NGAN_BAN)).mo().chon("B05", 4)
    m.nut_xep.dblclick()
    expect(m.trang_thai("B05")).to_have_text("Đang phục vụ")
    assert nv.dem("don_goi_mon", "trang_thai = 'Đang mở'") == 1
    expect(m.the_ban.locator(".b-danger"), "Bấm đúp thì không được báo lỗi trong khi đã xếp xong").to_have_count(0)


def _dat_b09(nv, gio: str) -> int:
    ban_id = nv.may.gt("SELECT id FROM ban WHERE ma = 'B09'")
    d = nv.goi(THU_NGAN_BAN, "POST", "/dat-ban", {"kenh": "Điện thoại", "tenKhach": "Anh Hải E2E", "sdtKhach": "0911222333", "soKhach": 4,
                                                 "gioHen": gio, "banId": ban_id})
    return d["id"]


@pytest.mark.parametrize("may,gio,canh_bao", [
    ({"gio": "2026-11-14 18:14:00"}, "19:15", False), ({"gio": "2026-11-14 18:15:00"}, "19:15", True), ({"gio": "2026-11-14 18:40:00"}, "19:15", True),
], ids=["con-61-phut", "con-60-phut", "vi-du-QT-BG-02"], indirect=["may"])
def test_canh_bao_khi_ban_co_dat_truoc_trong_60_phut(phien, nv, gio, canh_bao):
    _dat_b09(nv, f"2026-11-14 {gio}:00")
    page = phien(THU_NGAN_BAN)
    m = SoDoBan(page).mo().chon("B09", 4)
    xac_nhan = page.get_by_label("Đã báo khách, vẫn xếp khách vãng lai")
    if canh_bao:
        expect(m.nut_xep).to_be_disabled()
        xac_nhan.check()
    else:
        expect(xac_nhan).to_have_count(0)
    m.xep()
    expect(m.the_ban).to_contain_text("Đã xếp 4 khách vào B09")


@pytest.mark.parametrize("may", [{"gio": "2026-11-14 18:40:00"}], indirect=True)
def test_xep_dung_khach_da_dat(phien, nv, may):
    id_ = _dat_b09(nv, "2026-11-14 19:15:00")
    page = phien(THU_NGAN_BAN)
    m = SoDoBan(page).mo().chon("B09")
    page.locator("#khach-dat").select_option("dat")
    m.xep()
    expect(m.the_ban).to_contain_text("khách đặt trước: Anh Hải E2E")
    assert nv.may.gt("SELECT trang_thai FROM dat_ban WHERE id = ?", (id_,)) == "Đã nhận bàn"


# ------------------------------------------------------------------ F1.2.2 gọi món, giữ tồn (QT-BG-03, QT-KH-06)
@pytest.fixture
def order_b05(phien, nv):
    nv.mo_ban("B05")
    return OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")


def test_goi_dung_so_phan_con_lai_roi_mon_tu_tam_ngung(order_b05, nv):
    m = order_b05
    expect(m.the_mon(TEN[LAU])).to_contain_text("Còn 10 phần")
    m.them(TEN[LAU], 10)
    m.gui()
    expect(m.thong_bao).to_contain_text("Đã gửi 1 món")
    expect(m.the_mon(TEN[LAU])).to_contain_text("Hết món")
    expect(m.nut_them(TEN[LAU])).to_be_disabled()
    assert nv.may.gt("SELECT trang_thai FROM mon WHERE id = ?", (LAU,)) == "Tạm ngưng"


def test_goi_vuot_1_phan_bi_chan_va_bao_so_phan_con_lai(order_b05, nv):
    m = order_b05
    m.them(TEN[LAU], 11)
    m.gui()
    expect(m.thong_bao).to_contain_text("Không gửi được món nào")
    expect(m.chua_gui(TEN[LAU]).locator(".errmsg")).to_contain_text("còn 10 phần")
    assert nv.dem("dong_order", "mon_id = ? AND don_goi_mon_id = (SELECT max(id) FROM don_goi_mon)", (LAU,)) == 0


def test_mon_du_va_mon_thieu_gui_chung_chi_chan_mon_thieu(order_b05):
    m = order_b05
    m.them(TEN[LAU], 11)
    m.them(TEN[BIA], 2)
    m.gui()
    expect(m.thong_bao).to_contain_text("Đã gửi 1 món")
    expect(m.dong(TEN[BIA])).to_be_visible()
    expect(m.chua_gui(TEN[LAU])).to_be_visible()
    expect(m.chua_gui(TEN[BIA])).to_have_count(0)


def test_sua_so_luong_mon_bi_chan_roi_gui_lai(order_b05):
    m = order_b05
    m.them(TEN[LAU], 11)
    m.gui()
    dong = m.chua_gui(TEN[LAU])
    expect(dong.locator(".errmsg")).to_be_visible()
    dong.get_by_role("button", name="Bớt 1").click()
    expect(dong.locator(".errmsg")).to_have_count(0)
    m.gui()
    expect(m.dong(TEN[LAU])).to_contain_text("× 10")


def test_mon_tam_ngung_khong_them_duoc(order_b05):
    expect(order_b05.the_mon("Mực nướng sa tế")).to_contain_text("Hết món")
    expect(order_b05.nut_them("Mực nướng sa tế")).to_be_disabled()


def test_hai_phuc_vu_tranh_phan_cuoi_chi_mot_ban_duoc(phien, nv):
    """10 phần lẩu: hai bàn cùng mở thực đơn, mỗi bàn bấm gửi 6 phần. Chỉ bàn gửi trước được."""
    nv.mo_ban("B05")
    nv.mo_ban("S03")
    a, b = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05"), OrderBan(phien(PHUC_VU_SAN)).mo_ban("S03")
    a.them(TEN[LAU], 6)
    b.them(TEN[LAU], 6)
    a.gui()
    expect(a.thong_bao).to_contain_text("Đã gửi 1 món")
    b.gui()
    expect(b.chua_gui(TEN[LAU]).locator(".errmsg")).to_contain_text("còn 4 phần")
    assert nv.may.gt("SELECT ton_kha_dung FROM v_ton_kha_dung WHERE nguyen_lieu_id = 3") >= 0


def test_bam_dup_nut_gui_khong_gui_hai_lan(order_b05, nv):
    m = order_b05
    m.them(TEN[BIA], 5)
    m.nut_gui.dblclick()
    expect(m.dong(TEN[BIA])).to_be_visible()
    assert nv.may.gt("SELECT sum(so_luong_goi) FROM dong_order WHERE mon_id = 8 AND don_goi_mon_id = (SELECT max(id) FROM don_goi_mon)") == 5


def test_bo_mon_chua_gui_bang_bot_ve_0(order_b05):
    m = order_b05
    m.them(TEN[GA])
    m.chua_gui(TEN[GA]).get_by_role("button", name="Bớt 1").click()
    expect(m.chua_gui(TEN[GA])).to_have_count(0)
    expect(m.nut_gui.or_(m.nut("Không còn món chưa gửi"))).to_be_disabled()


@pytest.mark.parametrize("tim", ["lau thai", "LẨU THÁI", "  thái hải "])
def test_tim_mon_khong_dau_khong_phan_biet_hoa_thuong(order_b05, tim):
    order_b05.page.get_by_placeholder("Tìm món").fill(tim)
    expect(order_b05.page.locator(".dish")).to_have_count(1)
    expect(order_b05.the_mon(TEN[LAU])).to_be_visible()


def test_tim_mon_khong_co(order_b05):
    order_b05.page.get_by_placeholder("Tìm món").fill("pizza")
    expect(order_b05.page.get_by_text("Không có món nào khớp.")).to_be_visible()


def test_phuc_vu_khu_san_khong_goi_mon_cho_ban_tang_1(phien, nv):
    """QT-BG-08: phục vụ chỉ gọi món cho bàn thuộc khu vực mình trong ca."""
    o = nv.mo_ban("B05")
    m = OrderBan(phien(PHUC_VU_SAN)).mo_ban("B05")
    expect(m.page.get_by_text("B05, 4 khách")).to_be_visible()             # order đã tải xong
    m.them(TEN[BIA])
    m.gui()
    expect(m.page.locator(".b-danger").first).to_be_visible()
    assert nv.dem("dong_order", "don_goi_mon_id = ?", (o,)) == 0


def test_ban_chua_mo_order_khong_goi_mon_duoc(phien):
    m = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    expect(m.page.locator(".b-danger").first).to_be_visible()
    expect(m.nut_them(TEN[BIA])).to_be_disabled()


def test_order_chua_co_mon_thi_khong_yeu_cau_thanh_toan_duoc(phien, nv):
    nv.mo_ban("B05")
    kv = BanKhuVuc(phien(PHUC_VU_T1)).mo()
    kv.ban("B05").click()
    kv.nut("Yêu cầu thanh toán").click()
    kv.bao_loi("chưa có món tính tiền")
    assert nv.trang_thai_ban("B05") == "Đang phục vụ"


# ------------------------------------------------------------------ F1.2.4 bếp
def test_hai_dau_bep_cung_bam_mot_phieu(phien, nv):
    """Máy thứ hai bấm phiếu đã có người nhận: báo cho biết, không ghi đè."""
    nv.ban_co_mon("B05", {GA: 1})
    a, b = ManBep(phien(BEP)).mo(), ManBep(phien(BEP)).mo()
    b.page.route("**/bep/phieu*", lambda r: r.abort())        # máy b chưa kịp tải lại
    expect(b.page.get_by_text("Không tải được phiếu")).to_be_visible()      # không còn lượt tải nào đang chờ
    a.bat_dau("B05", TEN[GA])
    expect(a.cot("Đang làm").locator(".ticket")).to_have_count(1)
    b.bat_dau("B05", TEN[GA])
    b.bao_loi(re.compile("Đang làm"))


def test_phieu_moi_tu_hien_tren_man_bep(phien, nv):
    bep = ManBep(phien(BEP)).mo()
    expect(bep.page.locator(".ticket")).to_have_count(0)
    nv.ban_co_mon("B05", {GA: 1})
    expect(bep.phieu("B05", TEN[GA])).to_be_visible(timeout=4_000)      # QT-BG-09, NFR-01: tự hiện, không phải bấm tải lại


def test_man_bep_khong_hien_gia(phien, nv):
    nv.ban_co_mon("B05", {GA: 1})
    bep = ManBep(phien(BEP)).mo()
    expect(bep.phieu("B05")).to_be_visible()
    expect(bep.page.locator(".kds")).not_to_contain_text(re.compile(r"\d{1,3}(\.\d{3})+"))


@pytest.mark.parametrize("gio,cot,mau", [("20:15:40", "Đang làm", "Bình thường"), ("20:16:00", "Sắp trễ", "Vàng"), ("20:19:40", "Sắp trễ", "Vàng"),
                                         ("20:20:01", "Quá hạn", "Đỏ")], ids=["truoc-moc-80", "dung-moc-80", "truoc-han", "qua-han-1-giay"])
def test_mau_phieu_theo_80_phan_tram_va_han_ra_mon(phien, nv, gio, cot, mau):
    """QT-BG-09: gà chuẩn 20 phút, gọi 20:00:00. Vàng khi đã dùng 80% (từ 20:16:00), đỏ khi quá hạn (sau 20:20:00)."""
    o = nv.mo_ban("B05")
    d = nv.goi_mon(o, {GA: 1})[GA]
    goi = nv.may.gt("SELECT thoi_diem_goi FROM dong_order WHERE id = ?", (d,))
    nv.goi(BEP, "POST", f"/bep/dong/{d}/bat-dau")
    lech = int(goi[-2:])                                     # đồng hồ chạy tiếp vài giây sau khi đặt lại
    h, p, s = map(int, gio.split(":"))
    from datetime import datetime, timedelta
    nv.may.dat_gio((datetime(2026, 11, 14, h, p, s) + timedelta(seconds=lech)).strftime("%Y-%m-%d %H:%M:%S"))
    # Đồng hồ thử vẫn chạy: chỉ kiểm được mốc giây khi đọc ngay trạng thái máy chủ trả lần đầu
    page = phien(BEP)
    with page.expect_response("**/bep/phieu*") as r:
        page.goto(ManBep.ma and "/man-hinh/F1-2-4")
    ds = [x for x in r.value.json()["phieu"] if x["id"] == d]
    assert ds and (ds[0]["mau"] or "Bình thường") == mau


def test_goi_them_khi_cho_thanh_toan_dua_ban_ve_dang_phuc_vu(phien, nv):
    """QT-BG-07: gọi thêm món sẽ hủy hóa đơn tạm."""
    o = nv.cho_thanh_toan("B05", {BIA: 2})
    h = nv.lap_hd(o)
    m = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    m.them(TEN[COCA])
    m.gui()
    expect(m.thong_bao).to_contain_text("Đã gửi 1 món")
    expect(m.cot.locator(".tag").first).to_have_text("Đang phục vụ")
    assert nv.may.gt("SELECT trang_thai FROM hoa_don WHERE id = ?", (h["id"],)) == "Đã hủy"


def test_ngo_tru_dung_dinh_muc(phien, nv):
    """Ngô chiên bơ định mức 0,1 kg: bán 2 đĩa trừ 0,2 kg (QT-KH-03)."""
    truoc = nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 4")
    h = nv.lap_hd(nv.cho_thanh_toan("B05", {NGO: 2}))
    assert nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 4") == truoc, "Chưa thanh toán thì chưa trừ kho"
    tt = ThanhToan(phien(THU_NGAN_TT)).mo_hd(h["id"])
    tt.tra()
    tt.mong_da_tra("B05", 100_000)
    assert round(nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 4"), 3) == round(truoc - 0.2, 3)


def test_tien_tam_tinh_dong_bo_giua_phuc_vu_va_thu_ngan(phien, nv):
    o = nv.cho_thanh_toan("B05", {BIA: 2, GA: 1})
    m = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    expect(m.page.locator(".pv-gui")).to_contain_text(tien(216_000))
    HoaDonBan(phien(THU_NGAN_TT)).mo_order(o).lap().mong_tong(216_000)
