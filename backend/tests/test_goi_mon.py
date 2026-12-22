"""Ca thử F1.2 Gọi món, bếp và bar (thiết kế backend 18)."""
import pytest

from tests.conftest import QLC_B

TN_BAN = "may-thu-ngan@TB01#nv005"
NAM = "may-phuc-vu@TB02#nv007"                       # phục vụ tầng 1 ca B
MAI = "may-phuc-vu@TB03#nv010"                       # phục vụ khu khác
MAY_BAR = "may-quay-bar@TB06#nv012"
MAY_BEP = "may-bep@TB05#nv011"


def _mo_b05(may, so_khach=4):
    return may.post(TN_BAN, "/ban/B05/xep", {"soKhach": so_khach}).json()["order"]["id"]


def _giu(may, nl):
    return may.sql("SELECT luong_dang_giu FROM nguyen_lieu WHERE id = ?", (nl,))[0]["luong_dang_giu"]


def test_gui_mon_giu_ton_va_bi_chan(may):
    o = _mo_b05(may)
    assert may.post(MAI, f"/order/{o}/gui-mon", {"dong": [{"monId": 8, "soLuong": 1}]}).status_code == 403   # khác khu
    r = may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": 8, "soLuong": 24}, {"monId": 5, "soLuong": 1},
                                                       {"monId": 4, "soLuong": 1, "ghiChu": "ít cay"}]})
    assert r.status_code == 200, r.text
    kq = r.json()
    assert [d["ten"] for d in kq["daGui"]] == ["Bia Hà Nội chai 450 ml", "Gà rang muối (nửa con)"]
    assert kq["biChan"][0]["ten"] == "Mực nướng sa tế" and "tạm ngưng" in kq["biChan"][0]["lyDo"]
    assert _giu(may, 1) == 24
    bia = next(d for d in kq["order"]["dong"] if d["monId"] == 8)
    assert bia["hanRaMon"].startswith("2026-11-14 20:03") and kq["order"]["tamTinh"] == 24 * bia["gia"] + kq["order"]["dong"][1]["gia"]
    # gọi quá tồn: còn 87 − 24 = 63 chai
    r = may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": 8, "soLuong": 70}]}).json()
    assert r["daGui"] == [] and r["biChan"][0]["soPhanConLai"] == 63
    assert may.sql("SELECT count(*) AS n FROM nhat_ky_goi_bi_chan WHERE don_goi_mon_id = ?", (o,))[0]["n"] == 2   # mực đang tạm ngưng và bia quá tồn (QT-BC-05)
    # hủy trước chế biến gà rang muối
    ga = next(d for d in kq["order"]["dong"] if d["monId"] == 4)
    r = may.post(NAM, f"/order/dong/{ga['id']}/huy", {"soLuong": 1, "lyDo": "Khách đổi ý"})
    assert next(d for d in r.json()["dong"] if d["id"] == ga["id"])["trangThai"] == "Đã hủy"


def test_bep_bar_phuc_vu_tra_lai(may):
    o = _mo_b05(may)
    may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": 8, "soLuong": 24}, {"monId": 1, "soLuong": 2}]})
    phieu = may.get(MAY_BAR, "/bep/phieu").json()
    assert phieu["tram"] == "Bar" and [p["mon"] for p in phieu["phieu"]] == ["Bia Hà Nội chai 450 ml"]
    assert "gia" not in phieu["phieu"][0]                                                 # không hiện giá
    bia = phieu["phieu"][0]["id"]
    lac = may.get(MAY_BEP, "/bep/phieu").json()["phieu"][0]["id"]
    assert may.post(MAY_BAR, f"/bep/dong/{lac}/xong").status_code == 403                 # không thuộc trạm bar
    assert may.post(MAY_BAR, f"/bep/dong/{bia}/xong").status_code == 200
    assert may.sql("SELECT noi_dung FROM thong_bao WHERE loai = 'Món đã xong' ORDER BY id DESC LIMIT 1")[0]["noi_dung"] \
        == "Bàn B05: Bia Hà Nội chai 450 ml × 24 đã xong"
    assert may.post(NAM, f"/order/dong/{bia}/da-phuc-vu").status_code == 200
    r = may.post(NAM, f"/order/dong/{bia}/tra-lai", {"soLuong": 3})
    assert next(d for d in r.json()["dong"] if d["id"] == bia)["soLuongTinh"] == 21 and _giu(may, 1) == 21
    assert may.post(NAM, f"/order/dong/{lac}/tra-lai", {"soLuong": 1}).status_code == 409    # chỉ đồ uống
    # màu vàng, đỏ theo hạn ra món (lạc rang 5 phút)
    may.dat_gio("2026-11-14 20:04:30")
    assert may.get(MAY_BEP, "/bep/phieu").json()["phieu"][0]["mau"] == "Vàng"
    may.dat_gio("2026-11-14 20:06:00")
    assert may.get(QLC_B, "/ra-mon/theo-doi").json()["demTheoMau"]["Đỏ"] == 1
    # bếp báo hết lạc rang rồi mở bán lại
    assert may.post(MAY_BEP, "/bep/mon/1/bao-het", {"lyDo": "Hết tỏi phi"}).json()["trangThai"] == "Tạm ngưng"
    assert may.post(MAY_BEP, "/bep/mon/1/mo-ban-lai").json()["trangThai"] == "Đang bán"


def test_huy_sau_che_bien_mot_phan(may):
    o = _mo_b05(may)
    may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": 1, "soLuong": 3}]})
    dong = may.get(NAM, f"/order/{o}").json()["dong"][0]
    assert may.post(NAM, f"/order/dong/{dong['id']}/huy", {"soLuong": 1, "lyDo": "x"}).status_code == 200
    may.post(MAY_BEP, f"/bep/dong/{dong['id']}/bat-dau")
    assert may.post(NAM, f"/order/dong/{dong['id']}/huy", {"soLuong": 1, "lyDo": "x"}).status_code == 409
    r = may.post(NAM, f"/order/dong/{dong['id']}/de-nghi-huy", {"soLuong": 1, "lyDo": "Khách chê mặn"})
    assert r.status_code == 201
    cho = may.get(QLC_B, "/huy-mon/cho-duyet").json()
    assert cho[0]["mon"] == "Lạc rang tỏi" and cho[0]["soLuong"] == 1
    dm = may.sql("SELECT luong_dung FROM v_dinh_muc_hien_hanh WHERE mon_id = 1")[0]["luong_dung"]
    ton = may.sql("SELECT ton_so_sach FROM nguyen_lieu WHERE id = 5")[0]["ton_so_sach"]
    r = may.post(QLC_B, f"/huy-mon/{cho[0]['id']}/duyet").json()
    assert r["trangThai"] == "Đã duyệt" and r["dongHuyId"] != dong["id"] and r["giaTriHaoHut"] > 0
    dong_moi = {d["id"]: d for d in may.get(NAM, f"/order/{o}").json()["dong"]}
    assert dong_moi[dong["id"]]["soLuongTinh"] == 1 and dong_moi[r["dongHuyId"]]["trangThai"] == "Hủy sau chế biến"
    gd = may.sql("SELECT loai, so_luong FROM giao_dich_kho ORDER BY id DESC LIMIT 1")[0]
    assert gd["loai"] == "Xuất hao hụt" and gd["so_luong"] == pytest.approx(-dm)
    assert may.sql("SELECT ton_so_sach FROM nguyen_lieu WHERE id = 5")[0]["ton_so_sach"] == pytest.approx(ton - dm)
    assert _giu(may, 5) == pytest.approx(dm)                                              # còn giữ cho 1 đĩa

def test_bao_dung_so_phan_con_lai_khi_dinh_muc_la_so_le(may):
    """4,0 kg / 0,4 kg = 10 phần, bằng số phần còn bán ở thực đơn (chia lấy nguyên số thực cho 9)."""
    con = next(m for n in may.get(NAM, "/goi-mon/thuc-don").json() for m in n["mon"] if m["id"] == 7)["soPhanConBan"]
    o = may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 4}).json()["order"]["id"]
    r = may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": 7, "soLuong": con + 1}]}).json()
    assert r["daGui"] == [] and r["biChan"][0]["soPhanConLai"] == con == 10
