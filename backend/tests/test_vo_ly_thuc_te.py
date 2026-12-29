"""Ca tái hiện lỗi nặng (VL-01 đến VL-20) và lỗi nhẹ có sửa mã (VL-46, VL-48) của docs/kiem-tra/bao-cao-loi-vo-ly-thuc-te.md.

Mỗi ca mang mã lỗi trong tên. Kết quả mong đợi lấy từ cột "Ngoài đời" và "Cách sửa" của báo cáo.
"""
from __future__ import annotations

import pytest

from tests.api.tien_ich import (BIA, GA, LAU, MAI, MAY_BAR, MAY_BEP, MAY_KHO, NAM, QLC_B, TN_BAN, TN_TT, goi_mon, lap_hd, loi, mo_ban,
                                mot_gt, ok, tra)

CHU_QUAN = "nv001"
NGO = 3                                 # ngô chiên bơ 50.000, có định mức
BEP_TRUONG_ID, PHA_CHE_ID, NAM_ID, HANG_ID, HOA_ID = 11, 12, 7, 5, 6


def _tin(may, nv: int, tu_id: int = 0) -> list[str]:
    return [r["noi_dung"] for r in may.sql("SELECT noi_dung FROM thong_bao WHERE nhan_vien_id = ? AND id > ? ORDER BY id", (nv, tu_id))]


def _moc_tin(may) -> int:
    return mot_gt(may, "SELECT coalesce(max(id), 0) FROM thong_bao")


def _ban(may, ma: str) -> dict:
    return ok(may.get(TN_BAN, f"/ban/{ma}"))


def _phieu(may, may_tram: str = MAY_BEP) -> dict:
    return ok(may.get(may_tram, "/bep/phieu"))


def _dong_dang_lam(may, mon: int = NGO, so_luong: int = 2) -> tuple[int, int]:
    o = mo_ban(may)
    d = goi_mon(may, o, {mon: so_luong})[mon]
    ok(may.post(MAY_BEP, f"/bep/dong/{d}/bat-dau"))
    return o, d


def _dong_da_phuc_vu(may, mon: int = NGO, so_luong: int = 2) -> tuple[int, int]:
    o, d = _dong_dang_lam(may, mon, so_luong)
    ok(may.post(MAY_BEP, f"/bep/dong/{d}/xong"))
    ok(may.post(NAM, f"/order/dong/{d}/da-phuc-vu"))
    return o, d


def test_vl21_mon_chua_ra_thong_bao_va_danh_sach_thu_ngan(may):
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 2})[BIA]
    ten = may.sql("SELECT ten FROM mon WHERE id = ?", (BIA,))[0]["ten"]
    moc = _moc_tin(may)
    r = ok(may.post(NAM, "/ban/B05/yeu-cau-thanh-toan"))
    assert f"Còn món chưa ra: {ten} × 2 (chờ làm)" in r["canhBao"][0]
    tin = " ".join(_tin(may, HOA_ID, moc))
    assert "Bàn B05 yêu cầu thanh toán" in tin and f"{ten} × 2 (chờ làm)" in tin
    ds = ok(may.get(TN_TT, "/thu-ngan/ban-cho-thanh-toan"))
    ban = next(x for x in ds if x["orderId"] == o)
    assert ban["monChuaRa"] == [{"ten": ten, "soLuong": 2, "trangThai": "Chờ làm"}]
    assert mot_gt(may, "SELECT so_luong_tinh FROM v_dong_order WHERE id = ?", (d,)) == 2
    assert mot_gt(may, "SELECT count(*) FROM thong_bao WHERE id > ? AND nhan_vien_id = ? AND noi_dung LIKE ?", (moc, HOA_ID, f"%{ten}%")) == 1


def test_vl22_nang_cap_csdl_lap_lai_khong_thay_doi(may):
    from app.chung import bo_sung_csdl
    from app.chung.ket_noi import mo_ket_noi
    conn = mo_ket_noi(may.duong_dan)
    try:
        assert "dong_nhap.ly_do_tra_lai" not in bo_sung_csdl.con_thieu(conn)
        assert bo_sung_csdl.nang_cap(conn) == []
        assert bo_sung_csdl.nang_cap(conn) == []
    finally:
        conn.close()


def test_vl22_nang_cap_csd_cu_giu_dong_tra_lai(may, tmp_path, monkeypatch):
    import sqlite3
    from app.chung import bo_sung_csdl
    from tao_csdl import nang_cap, tao
    cu = tmp_path / "cu-vl22.db"
    cap_nhat = bo_sung_csdl.nang_cap
    monkeypatch.setattr(bo_sung_csdl, "nang_cap", lambda conn: [])
    try:
        tao(cu)
    finally:
        monkeypatch.setattr(bo_sung_csdl, "nang_cap", cap_nhat)
    conn = sqlite3.connect(cu)
    conn.execute("INSERT INTO phieu_nhap (so_phieu, ngay_kd, thoi_diem, nha_cung_cap_id, nguoi_lap_id)"
                 " VALUES ('PN-VL22-OLD', '2026-11-14', '2026-11-14 20:00:00', 2, 1)")
    pid = conn.execute("SELECT id FROM phieu_nhap WHERE so_phieu = 'PN-VL22-OLD'").fetchone()[0]
    conn.execute("INSERT INTO dong_nhap (phieu_nhap_id, nguyen_lieu_id, dvt_nhap, so_luong_giao, so_luong_tra_lai, don_gia)"
                 " VALUES (?, 1, 'két', 2, 1, 312000)", (pid,))
    conn.commit()
    did = conn.execute("SELECT id FROM dong_nhap WHERE phieu_nhap_id = ?", (pid,)).fetchone()[0]
    conn.close()
    da_doi, sao_luu = nang_cap(cu)
    assert da_doi and sao_luu.exists()
    conn = sqlite3.connect(cu)
    assert "ly_do_tra_lai" in {r[1] for r in conn.execute("PRAGMA table_info(dong_nhap)")}
    assert "so_luong_tra_lai <= so_luong_giao" in conn.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'dong_nhap'").fetchone()[0]
    assert "ly_do_tra_lai" in conn.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'trigger' AND name = 'trg_dong_nhap_khoa'").fetchone()[0]
    assert conn.execute("SELECT so_luong_giao, so_luong_tra_lai FROM dong_nhap WHERE id = ?", (did,)).fetchone() == (2.0, 1.0)
    conn.close()
    assert nang_cap(cu) == ([], None)


# ================================================================================ VL-01 chuyển, gộp, tách báo đủ người
@pytest.mark.parametrize("viec", ["chuyen", "gop", "tach"])
def test_vl01_bao_thu_ngan_thanh_toan_khi_doi_ban(may, viec):
    o = mo_ban(may, "B05")
    d = goi_mon(may, o, {BIA: 4})[BIA]
    if viec == "gop":
        goi_mon(may, mo_ban(may, "B06"), {BIA: 2})
    so_hd = lap_hd(may, o)["soHoaDon"]
    moc = _moc_tin(may)
    than = {"chuyen": {"banDich": "B07"}, "gop": {"banDich": "B06", "cach": "Dồn sang"},
            "tach": {"banDich": "B07", "soKhach": 1, "dong": [{"dongOrderId": d, "soLuong": 1}]}}[viec]
    ok(may.post(TN_BAN, f"/ban/B05/{viec}", than))
    tin = " | ".join(_tin(may, HOA_ID, moc))
    assert "B05" in tin and than["banDich"] in tin, tin
    assert so_hd in tin, "phải nói rõ hóa đơn tạm nào đã hủy để thu ngân lập lại"
    assert any("B05" in t for t in _tin(may, NAM_ID, moc)), "phục vụ khu vẫn phải được báo"


# ================================================================================ VL-02 hủy món thì báo bếp
def test_vl02_de_nghi_huy_bao_bep_va_hien_tren_phieu(may):
    o, d = _dong_dang_lam(may)
    moc = _moc_tin(may)
    ok(may.post(NAM, f"/order/dong/{d}/de-nghi-huy", {"soLuong": 1, "lyDo": "Khách đổi ý"}), 201)
    assert any("B05" in t and "tạm dừng" in t for t in _tin(may, BEP_TRUONG_ID, moc))
    p = next(x for x in _phieu(may)["phieu"] if x["id"] == d)
    assert p["huyChoDuyet"] == 1
    assert not _tin(may, PHA_CHE_ID, moc), "món bếp thì không báo quầy bar"


@pytest.mark.parametrize("duyet", [True, False])
def test_vl02_bao_bep_khi_da_xu_ly_de_nghi_huy(may, duyet):
    o, d = _dong_dang_lam(may)
    h = ok(may.post(NAM, f"/order/dong/{d}/de-nghi-huy", {"soLuong": 2, "lyDo": "Khách đổi ý"}), 201)["huyMonId"]
    moc = _moc_tin(may)
    ok(may.post(QLC_B, f"/huy-mon/{h}/duyet") if duyet else may.post(QLC_B, f"/huy-mon/{h}/tu-choi", {"lyDo": "Khách vẫn lấy"}))
    tin = " | ".join(_tin(may, BEP_TRUONG_ID, moc))
    assert ("dừng làm" if duyet else "làm tiếp") in tin, tin


def test_vl02_huy_mon_chua_lam_bao_quay_bar(may):
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4})[BIA]
    moc = _moc_tin(may)
    ok(may.post(NAM, f"/order/dong/{d}/huy", {"soLuong": 4, "lyDo": "Khách bớt"}))
    assert any("B05" in t for t in _tin(may, PHA_CHE_ID, moc))
    vua_huy = _phieu(may, MAY_BAR)["vuaHuy"]
    assert [(x["ban"], x["soLuong"]) for x in vua_huy] == [("B05", 4)]


# ================================================================================ VL-08 khách bỏ về
def test_vl08_khach_di_chua_goi_mon(may):
    o = mo_ban(may)
    ok(may.post(NAM, "/ban/B05/khach-di", {"lyDo": "Khách đổi ý"}))
    r = may.sql("SELECT trang_thai, ly_do_dong FROM don_goi_mon WHERE id = ?", (o,))[0]
    assert r == {"trang_thai": "Đã đóng", "ly_do_dong": "Khách đi, chưa gọi món"}
    assert _ban(may, "B05")["trangThai"] == "Chờ dọn"


def test_vl08_khach_di_ma_con_mon_thi_khong_dong_kieu_nay(may):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 1})
    loi(may.post(NAM, "/ban/B05/khach-di", {"lyDo": "x"}), 409)


def _khach_bo_ve(may) -> tuple[int, int]:
    """Bàn B05 có ngô đã ra bàn và bia chưa làm; phục vụ báo khách bỏ về."""
    o, _ = _dong_da_phuc_vu(may, NGO, 2)
    goi_mon(may, o, {BIA: 3})
    lap_hd(may, o)
    return o, ok(may.post(NAM, "/ban/B05/khach-bo-ve", {"lyDo": "Khách ra xe rồi đi luôn"}), 201)["id"]


def test_vl08_khach_bo_ve_phai_quan_ly_ca_duyet_roi_dong_ban(may):
    o, p = _khach_bo_ve(may)
    assert mot_gt(may, "SELECT trang_thai FROM don_goi_mon WHERE id = ?", (o,)) == "Đang mở"
    loi(may.post(NAM, f"/khach-bo-ve/{p}/duyet"), 403)
    cho = ok(may.get(QLC_B, "/khach-bo-ve/cho-duyet"))
    assert [(x["id"], x["ban"], x["soTien"]) for x in cho] == [(p, "B05", 2 * 50000)], "chỉ tính món đã làm"
    ngo = mot_gt(may, "SELECT nguyen_lieu_id FROM v_dinh_muc_hien_hanh WHERE mon_id = ?", (NGO,))
    ton = mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = ?", (ngo,))
    ton_bia = mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")
    ok(may.post(QLC_B, f"/khach-bo-ve/{p}/duyet"))
    assert mot_gt(may, "SELECT ly_do_dong FROM don_goi_mon WHERE id = ?", (o,)) == "Khách bỏ về không trả tiền"
    assert _ban(may, "B05")["trangThai"] == "Chờ dọn"
    assert mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = ?", (ngo,)) < ton, "món đã làm phải trừ kho"
    assert mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1") == ton_bia, "bia chưa lấy ra thì trả tồn giữ"
    assert mot_gt(may, "SELECT count(*) FROM v_giu_ton g JOIN dong_order d ON d.id = g.dong_order_id"
                       " WHERE d.don_goi_mon_id = ? AND g.luong_con_giu > 0", (o,)) == 0


def test_vl08_khach_bo_ve_vao_bao_cao_that_thoat_mot_lan(may):
    _, p = _khach_bo_ve(may)
    truoc = {k["ma"]: k for k in ok(may.get("nv001", "/bao-cao/that-thoat", params={"ky": "ngay", "ngay": "2026-11-14"}))["khoan"]}
    ok(may.post(QLC_B, f"/khach-bo-ve/{p}/duyet"))
    sau = {k["ma"]: k for k in ok(may.get("nv001", "/bao-cao/that-thoat", params={"ky": "ngay", "ngay": "2026-11-14"}))["khoan"]}
    assert sau["khach-bo-ve"]["soLan"] == 1 and sau["khach-bo-ve"]["giaTri"] == 2 * 50000
    assert sau["huy-mon"] == truoc["huy-mon"], "không tính hai lần ở khoản hủy món"


def test_vl08_tu_choi_khi_khach_quay_lai_tra_tien(may):
    o, p = _khach_bo_ve(may)
    ok(may.post(QLC_B, f"/khach-bo-ve/{p}/tu-choi", {"lyDo": "Khách quay lại trả"}))
    assert mot_gt(may, "SELECT trang_thai FROM don_goi_mon WHERE id = ?", (o,)) == "Đang mở"
    ok(tra(may, lap_hd(may, o)))


def test_vl08_duyet_khi_chinh_quan_ly_ca_dang_de_nghi_huy(may):
    """Quản lý ca tự gửi một đề nghị hủy rồi khách bỏ về: duyệt vẫn được, không để lại đề nghị treo trên order đã đóng."""
    o, d = _dong_dang_lam(may)
    ok(may.post(QLC_B, f"/order/dong/{d}/de-nghi-huy", {"soLuong": 1, "lyDo": "x"}), 201)
    p = ok(may.post(NAM, "/ban/B05/khach-bo-ve", {"lyDo": "Đi mất"}), 201)["id"]
    ok(may.post(QLC_B, f"/khach-bo-ve/{p}/duyet"))
    assert ok(may.get(QLC_B, "/huy-mon/cho-duyet")) == []


# ================================================================================ VL-09 khách trả món đã bưng ra
def test_vl09_bo_mon_loi_khoi_hoa_don(may):
    o, d = _dong_da_phuc_vu(may, NGO, 2)
    r = ok(may.post(NAM, f"/order/dong/{d}/khach-tra-mon", {"soLuong": 1, "lyDo": "Có tóc", "cachXuLy": "Bỏ khỏi hóa đơn"}), 201)
    cho = next(x for x in ok(may.get(QLC_B, "/huy-mon/cho-duyet")) if x["id"] == r["huyMonId"])
    assert cho["cachXuLy"] == "Bỏ khỏi hóa đơn"
    kq = ok(may.post(QLC_B, f"/huy-mon/{r['huyMonId']}/duyet"))
    assert kq["giaTriHaoHut"] > 0
    assert lap_hd(may, o)["tamTinh"] == 50000


def test_vl09_lam_lai_mon_loi(may):
    o, d = _dong_da_phuc_vu(may, NGO, 2)
    r = ok(may.post(NAM, f"/order/dong/{d}/khach-tra-mon", {"soLuong": 1, "lyDo": "Quá mặn", "cachXuLy": "Làm lại"}), 201)
    ok(may.post(QLC_B, f"/huy-mon/{r['huyMonId']}/duyet"))
    phieu = [x for x in _phieu(may)["phieu"] if x["trangThai"] == "Chờ làm" and x["ban"] == "B05"]
    assert [(x["mon"], x["soLuong"]) for x in phieu] == [("Ngô chiên bơ", 1)] and "Làm lại" in phieu[0]["ghiChu"]
    assert lap_hd(may, o)["tamTinh"] == 100000, "khách chỉ trả tiền hai phần, không trả thêm phần làm lại"


def test_vl09_chi_nhan_mon_da_bung_ra(may):
    o, d = _dong_dang_lam(may)
    loi(may.post(NAM, f"/order/dong/{d}/khach-tra-mon", {"soLuong": 1, "lyDo": "x", "cachXuLy": "Làm lại"}), 409)


# ================================================================================ VL-13 gộp bàn: dồn sang hay kê chung
def _hai_ban(may) -> tuple[int, int]:
    o5, o6 = mo_ban(may, "B05", 6), mo_ban(may, "B06", 6)
    goi_mon(may, o5, {BIA: 2})
    goi_mon(may, o6, {BIA: 3})
    return o5, o6


def test_vl13_gop_phai_chon_cach(may):
    _hai_ban(may)
    loi(may.post(TN_BAN, "/ban/B06/gop", {"banDich": "B05"}), 422)


def test_vl13_ke_chung_thi_ban_nguon_van_dang_phuc_vu(may):
    o5, _ = _hai_ban(may)
    ok(may.post(TN_BAN, "/ban/B06/gop", {"banDich": "B05", "cach": "Kê chung"}))
    b6 = _ban(may, "B06")
    assert b6["trangThai"] == "Đang phục vụ" and b6["order"]["id"] == o5 and b6["order"]["vaiBan"] == "Bàn ghép"
    assert b6["order"]["banGhep"] == ["B06"] and b6["order"]["soKhach"] == 12
    loi(may.post(TN_BAN, "/ban/B06/xep", {"soKhach": 4}), 409)
    h = lap_hd(may, o5)
    assert h["tamTinh"] == 5 * 18000
    ok(tra(may, h))
    assert {_ban(may, m)["trangThai"] for m in ("B05", "B06")} == {"Chờ dọn"}


def test_vl13_don_sang_thi_ban_nguon_cho_don(may):
    _hai_ban(may)
    ok(may.post(TN_BAN, "/ban/B06/gop", {"banDich": "B05", "cach": "Dồn sang"}))
    assert _ban(may, "B06")["trangThai"] == "Chờ dọn"


def test_vl13_khong_ke_chung_hai_ban_xa_nhau(may):
    mo_ban(may, "B05")
    mo_ban(may, "B07")
    loi(may.post(TN_BAN, "/ban/B07/gop", {"banDich": "B05", "cach": "Kê chung"}), 409)
    assert _ban(may, "B07")["trangThai"] == "Đang phục vụ"


# ================================================================================ VL-14 báo hết món kèm bàn đang chờ
def test_vl14_bao_het_mon_noi_ro_ban_dang_cho(may):
    o5 = mo_ban(may, "B05")
    s1 = mo_ban(may, "S01")
    goi_mon(may, o5, {GA: 2})
    goi_mon(may, s1, {GA: 1}, MAI)
    moc = _moc_tin(may)
    r = ok(may.post(MAY_BEP, f"/bep/mon/{GA}/bao-het", {"lyDo": "Hết gà"}))
    assert [(x["ban"], x["soLuong"]) for x in r["banDangCho"]] == [("B05", 2), ("S01", 1)]
    nam = [t for t in _tin(may, NAM_ID, moc) if "đang chờ" in t]
    assert len(nam) == 1 and "B05" in nam[0] and "S01" not in nam[0], nam
    mai = [t for t in _tin(may, 10, moc) if "đang chờ" in t]
    assert len(mai) == 1 and "S01" in mai[0] and "B05" not in mai[0], mai

# ================================================================================ VL-05 quán hủy phòng thì hoàn cọc
def _phong_decor(may, gio: str = "2026-11-18 19:00:00", goi: int = 1, coc: bool = True, **kw) -> tuple[int, dict]:
    """P03 có decor, đã thu cọc bằng tiền mặt. Trả (id đặt phòng, yêu cầu decor)."""
    d = ok(may.post(QLC_B, "/dat-phong", {"kenh": "Điện thoại", "tenKhach": "Chị Hương", "sdtKhach": "0988777666", "soKhach": 8,
                                          "gioHen": gio, "banId": 29, "goiDecorId": goi, **kw}), 201)
    y = d["yeuCauDecor"]
    if coc:
        y = ok(may.post(TN_TT, f"/yeu-cau-decor/{y['id']}/thu-coc", {"phuongThucTtId": 1}), 201)
    return d["id"], y


def test_vl05_quan_huy_sat_gio_van_hoan_coc(may):
    d, y = _phong_decor(may, "2026-11-15 19:00:00")
    may.dat_gio("2026-11-15 17:00:00")                      # còn 2 giờ, quá mốc 24 giờ
    may.vao_ca("2026-11-15")
    r = ok(may.post(QLC_B, f"/dat-ban/{d}/huy", {"lyDo": "Phòng hỏng máy lạnh", "benHuy": "Nhân viên"}))
    assert r["xuLyCoc"] == "Chờ hoàn cọc"
    t = y["phieuThuCoc"]["id"]
    assert [c["phieuThuCoc"]["id"] for c in ok(may.get(TN_TT, "/hoan-coc"))["canHoan"]] == [t]
    h = ok(may.post(TN_TT, f"/phieu-thu-coc/{t}/hoan-coc", {"phuongThucTtId": 1}), 201)["id"]
    ok(may.post(QLC_B, f"/hoan-coc/{h}/duyet"))
    ok(may.post(TN_TT, f"/hoan-coc/{h}/chi"))
    assert mot_gt(may, "SELECT trang_thai FROM phieu_thu_coc WHERE id = ?", (t,)) == "Đã hoàn"


def test_vl05_quan_huy_khi_dang_trang_tri(may):
    d, y = _phong_decor(may, "2026-11-15 19:00:00")
    ok(may.put(QLC_B, f"/decor/viec/{y['viecDecorId']}/phan-cong", {"nhanVienIds": [NAM_ID]}))
    may.dat_gio("2026-11-15 17:40:00")
    may.vao_ca("2026-11-15")
    ok(may.post(NAM, f"/decor/viec/{y['viecDecorId']}/bat-dau"))
    loi(may.post(QLC_B, f"/dat-ban/{d}/huy", {"lyDo": "Khách bận", "benHuy": "Khách"}), 409)
    moc = _moc_tin(may)
    assert ok(may.post(QLC_B, f"/dat-ban/{d}/huy", {"lyDo": "Mất điện", "benHuy": "Nhân viên"}))["xuLyCoc"] == "Chờ hoàn cọc"
    assert any("P03" in t and "dừng" in t for t in _tin(may, NAM_ID, moc)), "người đang trang trí phải được báo dừng"


def test_vl05_khach_huy_muon_van_mat_coc(may):
    d, _ = _phong_decor(may, "2026-11-15 19:00:00")
    may.dat_gio("2026-11-15 17:00:00")
    may.vao_ca("2026-11-15")
    assert ok(may.post(QLC_B, f"/dat-ban/{d}/huy", {"lyDo": "Khách bận", "benHuy": "Khách"}))["xuLyCoc"] == "Chuyển doanh thu"


# ================================================================================ VL-20 đổi giờ, đổi gói mà giữ cọc
def test_vl20_doi_gio_giu_coc(may):
    d, y = _phong_decor(may)
    ok(may.put(QLC_B, f"/decor/viec/{y['viecDecorId']}/phan-cong", {"nhanVienIds": [NAM_ID]}))
    moc = _moc_tin(may)
    r = ok(may.patch(QLC_B, f"/dat-ban/{d}", {"gioHen": "2026-11-18 20:00:00"}))
    z = r["yeuCauDecor"]
    assert (r["gioHen"], r["chanTu"], r["chanDen"]) == ("2026-11-18 20:00:00", "2026-11-18 18:30:00", "2026-11-18 22:00:00")
    assert (z["gioPhaiXong"], z["gioBatDauChuanBi"]) == ("2026-11-18 19:30:00", "2026-11-18 18:30:00")
    assert (z["trangThai"], z["cocDangGiu"], z["phiDecor"]) == ("Đã xác nhận", 150000, 300000)
    assert "19:00" in z["lichSuDoi"][-1]["noiDung"] and "20:00" in z["lichSuDoi"][-1]["noiDung"]
    assert any("P03" in t and "18:30" in t for t in _tin(may, NAM_ID, moc))


def test_vl20_doi_gio_van_kiem_trung_phong_va_gio_chuan_bi(may):
    d, _ = _phong_decor(may)
    ok(may.post(QLC_B, "/dat-phong", {"kenh": "Zalo", "tenKhach": "Anh Tú", "sdtKhach": "0988777555", "soKhach": 8,
                                      "gioHen": "2026-11-19 19:00:00", "banId": 29}), 201)
    loi(may.patch(QLC_B, f"/dat-ban/{d}", {"gioHen": "2026-11-19 18:00:00"}), 409)          # trùng tiệc khác
    loi(may.patch(QLC_B, f"/dat-ban/{d}", {"gioHen": "2026-11-14 21:00:00"}), 409)          # không kịp chuẩn bị
    r = ok(may.get(QLC_B, f"/dat-ban/{d}"))
    assert (r["gioHen"], r["yeuCauDecor"]["gioPhaiXong"]) == ("2026-11-18 19:00:00", "2026-11-18 18:30:00")


def test_vl20_doi_gio_sat_ngay_khong_mo_lai_moc_hoan_coc(may):
    """Quá mốc 24 giờ rồi mới dời tiệc: giữ cọc cho tiệc mới, nhưng khách hủy thì không được hoàn."""
    d, _ = _phong_decor(may, "2026-11-15 19:00:00")
    may.dat_gio("2026-11-15 16:30:00")
    may.vao_ca("2026-11-15")
    r = ok(may.patch(QLC_B, f"/dat-ban/{d}", {"gioHen": "2026-11-20 19:00:00"}))
    assert r["yeuCauDecor"]["cocDangGiu"] == 150000 and any("không hoàn cọc" in c for c in r["canhBao"])
    assert ok(may.post(QLC_B, f"/dat-ban/{d}/huy", {"lyDo": "Khách bận", "benHuy": "Khách"}))["xuLyCoc"] == "Chuyển doanh thu"


def test_vl20_ha_goi_coc_du_tru_vao_hoa_don(may):
    """Gói Sự kiện 1.500.000 cọc 750.000, hạ xuống Cơ bản 300.000: phần dư trừ vào tiền món."""
    d, y = _phong_decor(may, "2026-11-17 19:00:00", 3)
    z = ok(may.put(QLC_B, f"/yeu-cau-decor/{y['id']}", {"goiDecorId": 1}))
    assert (z["trangThai"], z["phiDecor"], z["cocDangGiu"]) == ("Đã xác nhận", 300000, 750000)


@pytest.mark.parametrize("so_bia,phai_tra,tra_lai", [(40, 342000, 0), (10, 0, 252000)], ids=["con-phai-tra", "coc-lon-hon-hoa-don"])
def test_vl20_coc_lon_hon_hoa_don_thi_tra_lai_khach(may, so_bia, phai_tra, tra_lai):
    d, y = _phong_decor(may, "2026-11-17 19:00:00", 3)
    ok(may.put(QLC_B, f"/yeu-cau-decor/{y['id']}", {"goiDecorId": 1}))
    may.sql("UPDATE dat_ban SET gio_hen = '2026-11-14 20:30:00', chan_tu = '2026-11-14 19:00:00', chan_den = '2026-11-14 22:30:00' WHERE id = ?", (d,))
    may.dat_gio("2026-11-14 20:30:00")
    o = ok(may.post(QLC_B, "/ban/P03/xep", {"soKhach": 8, "nhanDatTruoc": True, "datBanId": d}))["order"]["id"]
    goi_mon(may, o, {BIA: so_bia}, QLC_B)
    truoc = _tien_mat(may)
    h = lap_hd(may, o)                                       # bia + phụ thu phòng 10% + decor 300.000 − cọc 750.000
    assert (h["tongPhaiTra"], h["cocDuTraKhach"], h["truCoc"] + h["cocDuTraKhach"]) == (phai_tra, tra_lai, 750000)
    r = ok(may.post(TN_TT, f"/hoa-don/{h['id']}/thanh-toan", {"phienBan": h["phienBan"],
                                                              "khoan": [{"ma": "TM", "soTien": phai_tra}] if phai_tra else []}))
    assert r["trangThai"] == "Đã thanh toán"
    assert _tien_mat(may) - truoc == phai_tra - tra_lai, "tiền trả lại khách phải trừ vào két của ca"


def _tien_mat(may) -> int:
    from app.chung.ket_noi import mo_ket_noi
    from app.hoa_don.dich_vu import tong_hop_ca
    conn = mo_ket_noi(may.duong_dan)
    try:
        return next(x["soHeThong"] for x in tong_hop_ca(conn, 12, 0) if x["ma"] == "TM")
    finally:
        conn.close()

# ================================================================================ VL-07 tiền đầu ca do quản lý ca giao
TN_A = "may-thu-ngan@TB01#nv004"        # Vũ Thị Ngân, thu ngân ca A
CA_HOA_15 = 18                          # ca B 15/11 của Lê Thị Hoa (thanh toán)


@pytest.fixture
def ngay15(may):
    """Ngày 15/11 17:00: ca chưa chốt (ngày 14/11 mẫu đã chốt)."""
    may.dat_gio("2026-11-15 17:00:00")
    may.vao_ca("2026-11-15")
    return may


def _dem(may, token: str = TN_TT, them: int = 0) -> dict:
    d = {x["ma"]: x["soHeThong"] for x in ok(may.get(token, "/chot-ca/xem-truoc"))["dong"]}
    return {**d, "TM": d["TM"] + them}


def test_vl07_quan_ly_giao_thu_ngan_xac_nhan_roi_moi_chot(ngay15):
    may, u = ngay15, f"/tien-dau-ca/{CA_HOA_15}"
    goc = _dem(may)
    loi(may.post(TN_TT, "/chot-ca", {"soThucTe": goc}), 409)                    # chưa ai giao tiền đầu ca
    loi(may.put(TN_TT, u, {"soTien": 1}), 403)                                  # thu ngân không tự khai
    loi(may.post(TN_TT, "/chot-ca", {"tienDauCa": 0, "soThucTe": goc}), 422)
    moc = _moc_tin(may)
    ok(may.put(QLC_B, u, {"soTien": 2000000}))
    assert any("2.000.000" in t for t in _tin(may, HOA_ID, moc))
    x = next(c for c in ok(may.get(QLC_B, "/tien-dau-ca")) if c["phanCaId"] == CA_HOA_15)
    assert (x["soTien"], x["thuNgan"]["id"], x["thoiDiemXacNhan"]) == (2000000, HOA_ID, None)
    loi(may.post(TN_TT, "/chot-ca", {"soThucTe": _dem(may)}), 409)              # đã giao nhưng chưa xác nhận
    ok(may.put(QLC_B, u, {"soTien": 1950000}))                                  # đếm lại thấy khác: sửa được khi chưa xác nhận
    loi(may.post(TN_TT, f"{u}/xac-nhan", {"soTien": 2000000}), 409)             # xác nhận số cũ thì phải xem lại
    loi(may.post(TN_BAN, f"{u}/xac-nhan", {"soTien": 1950000}), 403)            # ca của người khác
    ok(may.post(TN_TT, f"{u}/xac-nhan", {"soTien": 1950000}))
    loi(may.put(QLC_B, u, {"soTien": 1}), 409)
    assert _dem(may)["TM"] == goc["TM"] + 1950000
    c = ok(may.post(TN_TT, "/chot-ca", {"soThucTe": _dem(may)}), 201)
    assert (c["tienDauCa"], c["chenhLech"]) == (1950000, 0)


def test_vl07_khong_co_tien_dau_ca_thi_giao_so_0(ngay15):
    may, u = ngay15, f"/tien-dau-ca/{CA_HOA_15}"
    loi(may.put(QLC_B, u, {"soTien": -1}), 422)
    loi(may.put(QLC_B, "/tien-dau-ca/19", {"soTien": 0}), 409)                  # ca của quản lý ca
    loi(may.put(QLC_B, "/tien-dau-ca/999999", {"soTien": 0}), 404)
    ok(may.put(QLC_B, u, {"soTien": 0}))
    ok(may.post(TN_TT, f"{u}/xac-nhan", {"soTien": 0}))
    ok(may.post(TN_TT, "/chot-ca", {"soThucTe": _dem(may)}), 201)
    loi(may.put(QLC_B, u, {"soTien": 5}), 409)


def test_vl07_thu_ngan_phu_trach_ban_khong_cam_ket(ngay15):
    ok(ngay15.post(TN_BAN, "/chot-ca", {"soThucTe": {"TM": 0}}), 201)


# ================================================================================ VL-16 chốt ca trong 30 phút sau giờ kết thúc
@pytest.fixture
def ca_a(may):
    """Ca A 15/11 của Ngân, chưa chốt; tiền đầu ca đã nhận."""
    may.sql("INSERT INTO phan_ca (id, nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, vai_thu_ngan)"
            " SELECT 900, 4, '2026-11-15', 1, vi_tri_id, 'Cả hai' FROM nhan_vien WHERE id = 4")
    may.dat_gio("2026-11-15 15:30:00")
    may.vao_ca("2026-11-15")
    may.sql("INSERT INTO tien_dau_ca (phan_ca_id, so_tien, nguoi_giao_id, thoi_diem_giao, thoi_diem_xac_nhan)"
            " VALUES (900, 2000000, 2, '2026-11-15 10:00:00', '2026-11-15 10:05:00')")
    return may


@pytest.mark.parametrize("gio,duoc", [("2026-11-15 16:10:00", True), ("2026-11-15 16:30:00", True), ("2026-11-15 16:31:00", False)])
def test_vl16_chot_ca_sau_gio_ket_thuc(ca_a, gio, duoc):
    ca_a.dat_gio(gio)
    if not duoc:
        loi(ca_a.get(TN_A, "/chot-ca/xem-truoc"), 403)
        return
    x = ok(ca_a.get(TN_A, "/chot-ca/xem-truoc"))
    assert (x["phanCaId"], x["tienDauCa"]) == (900, 2000000)
    c = ok(ca_a.post(TN_A, "/chot-ca", {"soThucTe": _dem(ca_a, TN_A)}), 201)
    assert [p["id"] for p in ok(ca_a.get(TN_A, "/chot-ca"))] == [c["id"]]


def test_vl16_het_ca_chi_duoc_chot_khong_thu_tien(ca_a):
    o = mo_ban(ca_a, "B05", token=TN_A)
    ca_a.dat_gio("2026-11-15 16:10:00")
    goi_mon(ca_a, o, {BIA: 2})
    h = lap_hd(ca_a, o)
    loi(tra(ca_a, h, token=TN_A), 403)
    loi(ca_a.post(TN_A, "/ban/B07/xep", {"soKhach": 2}), 403)


def test_vl16_quan_ly_tra_lai_thi_van_dem_lai_duoc(ca_a):
    ca_a.dat_gio("2026-11-15 16:20:00")
    c = ok(ca_a.post(TN_A, "/chot-ca", {"soThucTe": _dem(ca_a, TN_A, -10000), "lyDoChenhLech": "Thối nhầm"}), 201)
    ca_a.dat_gio("2026-11-15 16:40:00")
    ok(ca_a.post(QLC_B, f"/chot-ca/{c['id']}/tra-lai", {"lyDo": "Đếm lại"}))
    ca_a.dat_gio("2026-11-15 16:50:00")
    so = {d["ma"]: d["soHeThong"] for d in c["dong"]}
    ok(ca_a.put(TN_A, f"/chot-ca/{c['id']}", {"soThucTe": so}))


def test_vl16_nhan_lai_may_de_chot(may_that):
    """Máy đã giao cho ca B: thu ngân ca A vẫn nhận máy lại được trong 30 phút."""
    from app.chung.ket_noi import mo_ket_noi
    from app.chung.xac_thuc import dung_nguoi_goi
    from app.quan_tri.dich_vu_dang_nhap import nguoi_co_the_truc
    conn = mo_ket_noi(may_that.duong_dan)
    from app.chung import dong_ho
    ten = lambda: {r["nhanVien"]["id"] for r in nguoi_co_the_truc(conn, dung_nguoi_goi(conn, 101, 1))}
    dong_ho.dat_moc(conn, "2026-11-14 16:20:00")
    assert 4 in ten()
    dong_ho.dat_moc(conn, "2026-11-14 16:31:00")
    assert 4 not in ten()
    conn.close()


# ================================================================================ VL-19 duyệt hoàn tiền, rồi thu ngân mới chi
def _phieu_hoan(may, pt: int = 1, **kw) -> dict:
    from tests.api.tien_ich import ban_da_tra
    h = ban_da_tra(may)
    return ok(may.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", {
        "phuongThucTtId": pt, "lyDo": "Tính thừa", "dong": [{"dongHoaDonId": h["dong"][0]["id"], "soLuong": 2, "daPhucVu": True}], **kw}), 201)


def test_vl19_duyet_truoc_chi_sau_va_nhap_ma_luc_chi(ngay15):
    may = ngay15
    p = _phieu_hoan(may, 2)
    u = f"/hoan-tien/{p['id']}"
    loi(may.post(TN_TT, f"{u}/chi", {"maGiaoDich": "FT1"}), 409)                # chưa duyệt không chi
    r = ok(may.post(QLC_B, f"{u}/duyet"))                                       # chưa chuyển tiền nên chưa thể có mã
    assert (r["trangThai"], r["daChi"], r["maGiaoDich"]) == ("Đã duyệt", False, None)
    truoc = _dem(may).get("CK", 0)
    loi(may.post(QLC_B, f"{u}/chi", {"maGiaoDich": "FT1"}), 403)                # người duyệt không cầm tiền
    loi(may.post(TN_TT, f"{u}/chi"), 409)                                       # chuyển khoản phải có mã
    r = ok(may.post(TN_TT, f"{u}/chi", {"maGiaoDich": "FT1"}))
    assert (r["daChi"], r["maGiaoDich"], r["nguoiChi"]["id"], r["thoiDiemChi"][:16]) == (True, "FT1", HOA_ID, "2026-11-15 17:00")
    assert _dem(may)["CK"] == truoc - 36000, "tiền chỉ trừ vào ca lúc chi"
    loi(may.post(TN_TT, f"{u}/chi", {"maGiaoDich": "FT2"}), 409)


def test_vl19_ca_chi_tien_la_ca_bi_tru(ca_a):
    """Lập ở ca A, ca B mới chi: tiền trừ vào két ca B."""
    may = ca_a
    o = mo_ban(may, "B05", token=TN_A)
    may.sql("INSERT INTO phan_ca (id, nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, khu_vuc_id)"
            " SELECT 901, 9, '2026-11-15', 1, vi_tri_id, 1 FROM nhan_vien WHERE id = 9")
    may.vao_ca("2026-11-15")
    goi_mon(may, o, {BIA: 5}, "may-phuc-vu@TB02#nv009")
    h = ok(may.post(TN_A, f"/order/{o}/hoa-don"), 201)[0]
    h = ok(tra(may, h, token=TN_A))
    p = ok(may.post(TN_A, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "Tính thừa",
           "dong": [{"dongHoaDonId": h["dong"][0]["id"], "soLuong": 1, "daPhucVu": True}]}), 201)
    ok(may.post(TN_A, "/chot-ca", {"soThucTe": _dem(may, TN_A)}), 201)
    may.dat_gio("2026-11-15 17:00:00")
    ok(may.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))
    truoc = _dem(may)["TM"]
    ok(may.post(TN_TT, f"/hoan-tien/{p['id']}/chi"))
    assert _dem(may)["TM"] == truoc - 18000


def test_vl19_phieu_da_chi_khong_sua(ngay15):
    import sqlite3
    p = _phieu_hoan(ngay15)
    ok(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))
    with pytest.raises(sqlite3.IntegrityError):
        ngay15.sql("UPDATE phieu_hoan_tien SET so_tien_hoan = 1 WHERE id = ?", (p["id"],))
    ok(ngay15.post(TN_TT, f"/hoan-tien/{p['id']}/chi"))
    with pytest.raises(sqlite3.IntegrityError):
        ngay15.sql("UPDATE phieu_hoan_tien SET phan_ca_id = 12 WHERE id = ?", (p["id"],))


# ================================================================================ VL-15 phục vụ bàn cuối sau 24:00
CUOI = "Phục vụ bàn cuối"


@pytest.fixture
def dem15(may):
    """Đêm 15/11: B05 của Nam còn khách, bếp trưởng và pha chế cũng có ca. Trả (may, order, {món: dòng})."""
    may.sql("INSERT INTO phan_ca (id, nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id) VALUES (910, 11, '2026-11-15', 4, 5), (911, 12, '2026-11-15', 2, 7)")
    may.dat_gio("2026-11-15 23:00:00")
    may.vao_ca("2026-11-15")
    o = mo_ban(may, "B05")
    return may, o, goi_mon(may, o, {NGO: 1, BIA: 2})


def _dong_quan(may, *nv: int) -> None:
    ok(may.put(QLC_B, "/nhan-vien/dong-quan", {"ngayKd": "2026-11-15", "dong": [{"nhanVienId": i, "viec": [CUOI]} for i in nv]
                                               + [{"nhanVienId": 6, "viec": ["Thanh toán bàn cuối", "Chốt ca"]}]}))


def test_vl15_ban_cuoi_van_duoc_phuc_vu_sau_nua_dem(dem15):
    may, o, d = dem15
    _dong_quan(may, NAM_ID, BEP_TRUONG_ID, PHA_CHE_ID)
    may.dat_gio("2026-11-16 00:10:00")
    ngo, bia = d[NGO], d[BIA]
    for viec in ("bat-dau", "xong"):
        ok(may.post(MAY_BEP, f"/bep/dong/{ngo}/{viec}"))
        ok(may.post(MAY_BAR, f"/bep/dong/{bia}/{viec}"))
    assert any("B05" in t for t in _tin(may, NAM_ID)), "phục vụ ở lại phải nhận tin món xong"
    ok(may.post(NAM, f"/order/dong/{ngo}/da-phuc-vu"))
    ok(may.post(NAM, f"/order/dong/{bia}/da-phuc-vu"))
    moc = _moc_tin(may)
    ok(may.post(NAM, "/ban/B05/yeu-cau-thanh-toan"))
    assert any("B05" in t for t in _tin(may, HOA_ID, moc)), "thu ngân ở lại phải nhận tin chờ thanh toán"
    g = ok(may.post(TN_TT, f"/order/{o}/de-nghi-giam-gia", {"loaiGiam": "%", "mucGiam": 10, "nhomLyDo": "Phục vụ chậm", "lyDoChiTiet": "Trễ"}), 201)
    assert any("giảm" in t.lower() for t in _tin(may, 2, moc)), "quản lý ca phải nhận tin chờ duyệt"
    ok(may.post(QLC_B, f"/giam-gia/{g['id']}/duyet"))
    ok(tra(may, lap_hd(may, o)))


def test_vl15_khong_co_ten_hoac_qua_2_gio_thi_het_quyen(dem15):
    may, o, _ = dem15
    _dong_quan(may, NAM_ID)
    mai = mo_ban(may, "S03")
    may.dat_gio("2026-11-16 00:10:00")
    loi(may.post(MAI, "/ban/S03/yeu-cau-thanh-toan"), 403)
    loi(may.post(MAY_BEP, "/bep/dong/1/bat-dau"), 403)
    ok(may.get(NAM, f"/order/{o}"))
    may.dat_gio("2026-11-16 02:00:00")
    loi(may.post(NAM, "/ban/B05/yeu-cau-thanh-toan"), 403)
    loi(may.get(QLC_B, "/nhan-vien/dieu-chuyen/ca-hien-tai"), 403)
    assert mai


def test_vl15_quan_ly_ca_b_con_quyen_den_khi_chot_bao_cao(dem15):
    """Quên lập danh sách trước 24:00 thì quản lý ca B vẫn lập bù được; chốt báo cáo xong thì hết quyền."""
    may, _, _ = dem15
    may.dat_gio("2026-11-16 00:10:00")
    _dong_quan(may, NAM_ID)
    ok(may.post(NAM, "/ban/B05/yeu-cau-thanh-toan"))
    may.sql("UPDATE danh_sach_dong_quan SET thoi_diem_khoa = '2026-11-16 00:30:00' WHERE ngay_kd = '2026-11-15'")   # lúc chốt báo cáo
    may.dat_gio("2026-11-16 00:31:00")
    loi(may.get(QLC_B, "/nhan-vien/dieu-chuyen/ca-hien-tai"), 403)


def test_vl15_viec_phuc_vu_ban_cuoi_dung_vi_tri(dem15):
    may, _, _ = dem15
    loi(may.put(QLC_B, "/nhan-vien/dong-quan", {"ngayKd": "2026-11-15", "dong": [{"nhanVienId": 6, "viec": [CUOI]}]}), 409)


def test_vl15_nhan_may_dung_vi_tri(dem15):
    from app.chung.ket_noi import mo_ket_noi
    from app.chung.xac_thuc import dung_nguoi_goi
    from app.quan_tri.dich_vu_dang_nhap import nguoi_co_the_truc
    may, _, _ = dem15
    _dong_quan(may, NAM_ID, BEP_TRUONG_ID)
    may.dat_gio("2026-11-16 00:10:00")
    conn = mo_ket_noi(may.duong_dan)
    truc = {tk: {r["nhanVien"]["id"] for r in nguoi_co_the_truc(conn, dung_nguoi_goi(conn, tk))} for tk in (102, 103, 104)}
    conn.close()
    assert truc == {102: {NAM_ID}, 103: {BEP_TRUONG_ID}, 104: set()}


# ================================================================================ VL-17 báo nghỉ đột xuất, xếp người thay
LONG_ID, TRANG_ID, MAI_ID = 9, 8, 10
CA_NAM_15 = 22


def test_vl17_quan_ly_xep_nguoi_thay_truoc_gio_lam(may):
    """14/11 tối, Nam gọi báo ốm ca B 15/11: quản lý ca xếp Long vào thay."""
    ds = {x["ca"]["phanCaId"]: x for x in ok(may.get(QLC_B, "/nhan-vien/thay-ca", params={"ngay": "2026-11-15"}))}
    ranh = {n["id"] for n in ds[CA_NAM_15]["nguoiRanh"]}
    assert LONG_ID in ranh and not {MAI_ID, TRANG_ID, 6} & ranh          # đã có ca B, hoặc khác vị trí
    moc = _moc_tin(may)
    p = ok(may.post(QLC_B, "/nhan-vien/thay-ca", {"phanCaId": CA_NAM_15, "nguoiThayId": LONG_ID, "lyDo": "Nam sốt, gọi báo lúc 20 giờ"}), 201)
    assert (p["trangThai"], p["lyDo"], p["quanLyXep"]["id"]) == ("Đã duyệt", "Nam sốt, gọi báo lúc 20 giờ", 2)
    assert _tin(may, NAM_ID, moc) and _tin(may, LONG_ID, moc)
    moi = may.sql("SELECT * FROM phan_ca WHERE nhan_vien_id = 9 AND ngay = '2026-11-15' AND trang_thai = 'Hiệu lực'")[0]
    assert (moi["ca_lam_viec_id"], moi["khu_vuc_id"]) == (2, 1)
    assert mot_gt(may, "SELECT trang_thai FROM phan_ca WHERE id = ?", (CA_NAM_15,)) == "Đã đổi"
    may.dat_gio("2026-11-15 17:00:00")
    may.vao_ca("2026-11-15")
    o = mo_ban(may, "B05")
    goi_mon(may, o, {BIA: 1}, "may-phuc-vu@TB02#nv009")                      # người thay làm được việc của ca
    loi(may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": BIA, "soLuong": 1}]}), 403)


def test_vl17_xep_nguoi_thay_khi_ca_da_bat_dau(may):
    may.dat_gio("2026-11-15 16:20:00")
    may.vao_ca("2026-11-15", bo_qua=(5,))
    r = ok(may.post(QLC_B, "/nhan-vien/thay-ca", {"phanCaId": 103, "nguoiThayId": 4, "lyDo": "Hằng không đến, gọi báo ốm"}), 201)
    assert r["caXin"]["vaiThuNgan"] == "Phụ trách bàn"
    assert mot_gt(may, "SELECT vai_thu_ngan FROM phan_ca WHERE nhan_vien_id = 4 AND ngay = '2026-11-15'") == "Phụ trách bàn"
    # đã chấm công vào thì không phải báo nghỉ
    loi(may.post(QLC_B, "/nhan-vien/thay-ca", {"phanCaId": CA_NAM_15, "nguoiThayId": LONG_ID, "lyDo": "x"}), 409)


def test_vl17_goi_vao_thay_sau_gio_bat_dau_khong_tinh_di_muon(may):
    from tests.api.tien_ich import pin_mau
    may.dat_gio("2026-11-15 16:20:00")
    may.vao_ca("2026-11-15", bo_qua=(7,))
    ok(may.post(QLC_B, "/nhan-vien/thay-ca", {"phanCaId": CA_NAM_15, "nguoiThayId": LONG_ID, "lyDo": "Nam ốm"}), 201)
    may.dat_gio("2026-11-15 17:00:00")
    ten = mot_gt(may, "SELECT ten_dang_nhap FROM tai_khoan WHERE nhan_vien_id = 9")
    r = ok(may.post("may-cham-cong", "/nhan-vien/cham-cong", {"tenDangNhap": ten, "maPin": pin_mau(), "kieu": "vao"}))
    assert (r["diMuonPhut"], r["gio"]) == (0, "17:00")


def test_vl17_sai_dieu_kien_thi_chan(may):
    def thu(phan_ca, thay, ma, token=QLC_B, ly_do="Ốm"):
        return loi(may.post(token, "/nhan-vien/thay-ca", {"phanCaId": phan_ca, "nguoiThayId": thay, "lyDo": ly_do}), ma)
    truoc = may.sql("SELECT count(*) AS n FROM phan_ca")
    thu(CA_NAM_15, MAI_ID, 409)                 # Mai đã có ca B hôm đó
    thu(CA_NAM_15, 6, 409)                      # khác vị trí
    thu(CA_NAM_15, NAM_ID, 409)                 # thay chính mình
    thu(CA_NAM_15, LONG_ID, 422, ly_do="")
    thu(999999, LONG_ID, 404)
    thu(CA_NAM_15, 999999, 404)
    thu(5, LONG_ID, 409)                        # ca A 14/11 đã hết
    thu(CA_NAM_15, LONG_ID, 403, "nv007")       # nhân viên không tự xếp
    thu(19, 3, 403)                             # quản lý ca không tự xếp người thay mình
    ok(may.post(CHU_QUAN, "/nhan-vien/thay-ca", {"phanCaId": 19, "nguoiThayId": 3, "lyDo": "Tuấn ốm"}), 201)
    assert may.sql("SELECT count(*) AS n FROM phan_ca")[0]["n"] == truoc[0]["n"] + 1


def test_vl17_phieu_doi_ca_dang_mo_thi_rut(may):
    p = ok(may.post("nv007", "/nhan-vien/doi-ca", {"phanCaXinId": CA_NAM_15, "nguoiNhanId": LONG_ID, "lyDo": "Việc nhà"}), 201)
    ok(may.post(QLC_B, "/nhan-vien/thay-ca", {"phanCaId": CA_NAM_15, "nguoiThayId": LONG_ID, "lyDo": "Nam nghỉ hẳn"}), 201)
    assert mot_gt(may, "SELECT trang_thai FROM phieu_doi_ca WHERE id = ?", (p["id"],)) == "Đã rút"


# ================================================================================ VL-18 người gọi khách thấy đủ số điện thoại
def test_vl18_nguoi_xu_ly_dat_ban_thay_du_so(may):
    thuong = ok(may.post(TN_BAN, "/dat-ban", {"loai": "Đặt trước", "kenh": "Điện thoại", "tenKhach": "Anh Tư", "sdtKhach": "0912000111",
                                              "soKhach": 4, "gioHen": "2026-11-15 19:00:00", "banId": 5}), 201)["id"]
    vip, _ = _phong_decor(may, coc=False)
    so = lambda token, i: ok(may.get(token, f"/dat-ban/{i}"))["sdtKhach"]
    assert (so(TN_BAN, thuong), so(QLC_B, vip), so(CHU_QUAN, vip)) == ("0912000111", "0988777666", "0988777666")
    assert (so(QLC_B, thuong), so(TN_BAN, vip), so(TN_TT, thuong)) == ("0912***111", "0988***666", "0912***111")
    ds = {x["id"]: x["sdtKhach"] for x in ok(may.get(QLC_B, "/dat-ban", params={"tuNgay": "2026-11-14", "soDong": 200}))["duLieu"]}
    assert (ds[thuong], ds[vip]) == ("0912***111", "0988777666")


# ================================================================================ VL-46 hàng dùng được hết ngày hạn
def _danh_dau_lo(may, gio: str) -> str:
    may.dat_gio(gio)
    ok(may.post(CHU_QUAN, "/he-thong/viec-tu-dong/kho.danh_dau_lo/chay", {"chayLai": True}))
    return mot_gt(may, "SELECT group_concat(DISTINCT trang_thai) FROM lo_hang WHERE nguyen_lieu_id = 1 AND ton_lo > 0")


def test_vl46_hang_ban_duoc_het_ngay_han(may):
    may.sql("UPDATE lo_hang SET han_su_dung = '2026-11-14' WHERE nguyen_lieu_id = 1")
    assert _danh_dau_lo(may, "2026-11-14 20:00:00") == "Cận hạn"
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 2})
    assert _danh_dau_lo(may, "2026-11-15 02:00:00") == "Cận hạn"        # 02:00 vẫn là ngày kinh doanh 14/11
    assert _danh_dau_lo(may, "2026-11-15 06:30:00") == "Hết hạn"
    assert mot_gt(may, "SELECT ton_kha_dung FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1") <= 0


def test_vl46_chua_huy_duoc_lo_trong_ngay_han(may):
    lo = may.sql("SELECT ma_lo FROM lo_hang WHERE nguyen_lieu_id = 1 AND ton_lo > 0 LIMIT 1")[0]["ma_lo"]
    may.sql("UPDATE lo_hang SET han_su_dung = '2026-11-14', trang_thai = 'Hết hạn' WHERE nguyen_lieu_id = 1")
    r = loi(may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Hủy hết hạn", "dong": [{"nguyenLieuId": 1, "maLo": lo}]}), 409)
    assert "chưa hết hạn" in r["chiTiet"][0]["message"]


# ================================================================================ VL-48 quản lý ca tách bàn với phòng VIP
@pytest.mark.parametrize("nguon,dich", [("B05", "P02"), ("P01", "P02"), ("P01", "B05")])
def test_vl48_quan_ly_ca_tach_ban_co_phong_vip(may, nguon, dich):
    """QT-BG-05, 13: tách giữa bàn thường và phòng VIP do quản lý ca làm, cả hai chiều."""
    o = mo_ban(may, nguon, token=QLC_B if nguon[0] == "P" else TN_BAN)
    d = goi_mon(may, o, {BIA: 6}, token="may-phuc-vu@TB04#nv008" if nguon[0] == "P" else NAM)[BIA]
    than = {"banDich": dich, "soKhach": 2, "dong": [{"dongOrderId": d, "soLuong": 2}]}
    loi(may.post(TN_BAN, f"/ban/{nguon}/tach", than), 403)
    ok(may.post(QLC_B, f"/ban/{nguon}/tach", than))
    assert _ban(may, dich)["trangThai"] == "Đang phục vụ"
