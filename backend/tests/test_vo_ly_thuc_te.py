"""Ca tái hiện 20 lỗi nặng của docs/kiem-tra/bao-cao-loi-vo-ly-thuc-te.md (VL-01 đến VL-20).

Mỗi ca mang mã lỗi trong tên. Kết quả mong đợi lấy từ cột "Ngoài đời" và "Cách sửa" của báo cáo.
"""
from __future__ import annotations

import pytest

from tests.api.tien_ich import (BIA, GA, LAU, MAI, MAY_BAR, MAY_BEP, NAM, QLC_B, TN_BAN, TN_TT, goi_mon, lap_hd, loi, mo_ban,
                                mot_gt, ok, tra)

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
