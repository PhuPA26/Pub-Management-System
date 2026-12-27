"""P1 – Chuỗi thao tác sai thứ tự (bàn, order, bếp, đặt bàn, decor) và request đồng thời.

Căn cứ: QT-BG-01…12, QT-NV-06, NFR-05 (không mở bàn hay thanh toán hai lần), thiết kế backend 17, 18.
"""
from __future__ import annotations

import io

import pytest

from tests.api.tien_ich import (BIA, CHU_QUAN, GA, MAY_BAR, MAY_BEP, NAM, QLC_B, TN_BAN, TN_TT, ban_da_tra, chup, dong_thoi, goi_mon, khach_moi,
                                khong_doi, lap_hd, loi, mo_ban, mot_gt, ok, tra)

BAN = ("ban", "don_goi_mon", "dong_order", "giu_ton", "order_ban_ghep", "lich_su_ban_order")


# =============================================================================================== bàn
@pytest.mark.parametrize("sk", [0, -1, None, "a", 1.5])
def test_xep_ban_so_khach_sai(may, sk):
    truoc = chup(may, *BAN)
    loi(may.post(TN_BAN, "/ban/B05/xep", {"soKhach": sk}), 422)
    khong_doi(may, truoc)


def test_ban_khong_co(may):
    loi(may.post(TN_BAN, "/ban/Z99/xep", {"soKhach": 2}), 404)
    loi(may.get(TN_BAN, "/ban/Z99"), 404)
    mo_ban(may)
    for viec in ("chuyen", "gop"):
        loi(may.post(TN_BAN, f"/ban/B05/{viec}", {"banDich": "Z99"} | ({"cach": "Dồn sang"} if viec == "gop" else {})), 404)


def test_thao_tac_tren_ban_trong(may):
    """Bàn chưa có khách: không chuyển, gộp, tách, gọi thanh toán, dọn."""
    mo_ban(may, "B06")
    truoc = chup(may, *BAN)
    loi(may.post(TN_BAN, "/ban/B05/chuyen", {"banDich": "B07"}), 409)
    loi(may.post(TN_BAN, "/ban/B05/gop", {"banDich": "B06", "cach": "Dồn sang"}), 409)
    loi(may.post(TN_BAN, "/ban/B06/gop", {"banDich": "B05", "cach": "Dồn sang"}), 409)
    loi(may.post(TN_BAN, "/ban/B05/tach", {"banDich": "B07", "soKhach": 1, "dong": [{"dongOrderId": 1, "soLuong": 1}]}), 409)
    loi(may.post(NAM, "/ban/B05/yeu-cau-thanh-toan"), 409)
    loi(may.post(NAM, "/ban/B05/don-xong"), 409)
    khong_doi(may, truoc)


def test_chuyen_gop_vao_chinh_no_va_ban_dang_co_khach(may):
    mo_ban(may, "B05")
    mo_ban(may, "B06")
    truoc = chup(may, *BAN)
    for viec in ("chuyen", "gop"):
        loi(may.post(TN_BAN, f"/ban/B05/{viec}", {"banDich": "B05"} | ({"cach": "Dồn sang"} if viec == "gop" else {})), (409, 422))
    loi(may.post(TN_BAN, "/ban/B05/chuyen", {"banDich": "B06"}), 409)
    khong_doi(may, truoc)


def test_thu_ngan_khong_dua_khach_vao_phong_vip_bang_chuyen_hoac_ghep(may):
    """QT-BG-01: phòng VIP chỉ quản lý ca xếp; không lách được qua chuyển, gộp, tách hay ghép bàn."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4})
    truoc = chup(may, *BAN)
    loi(may.post(TN_BAN, "/ban/B05/chuyen", {"banDich": "P01"}), 403)
    loi(may.post(TN_BAN, "/ban/B05/tach", {"banDich": "P01", "soKhach": 1, "dong": [{"dongOrderId": d[BIA], "soLuong": 1}]}), 403)
    loi(may.post(TN_BAN, "/ban/B07/xep", {"soKhach": 4, "ghep": ["P01"]}), (403, 409))
    khong_doi(may, truoc)


@pytest.mark.parametrize("ghep", [["B05"], ["S01"], ["B06", "B06"], ["B12"], ["Z99"]], ids=["chinh-no", "khac-khu", "trung", "khong-lien-ke", "khong-co"])
def test_ghep_ban_sai(may, ghep):
    """Thiết kế 17: ghép bàn liền kề đang Trống."""
    truoc = chup(may, *BAN)
    r = may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 8, "ghep": ghep})
    if ghep == ["B06", "B06"] and r.status_code == 200:
        assert mot_gt(may, "SELECT count(*) FROM order_ban_ghep WHERE don_goi_mon_id = ?", (r.json()["order"]["id"],)) == 1
        return
    loi(r, (404, 409, 422))
    khong_doi(may, truoc)


def test_ghep_ban_dang_co_khach(may):
    mo_ban(may, "B06")
    truoc = chup(may, *BAN)
    loi(may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 8, "ghep": ["B06"]}), 409)
    khong_doi(may, truoc)


def test_tach_ban_sai_so_luong(may):
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4})[BIA]
    truoc = chup(may, *BAN)
    for dong, ma in (([{"dongOrderId": d, "soLuong": 5}], 409), ([{"dongOrderId": d, "soLuong": 4}], 409), ([{"dongOrderId": d, "soLuong": 0}], 422),
                     ([{"dongOrderId": d, "soLuong": 3}, {"dongOrderId": d, "soLuong": 3}], (409, 422)), ([], (409, 422)),
                     ([{"dongOrderId": 999999, "soLuong": 1}], (404, 409, 422))):
        loi(may.post(TN_BAN, "/ban/B05/tach", {"banDich": "B07", "soKhach": 1, "dong": dong}), ma)
    khong_doi(may, truoc)


def test_gop_ban_da_thanh_toan_mot_phan(may):
    """Thiết kế 17: order nguồn đã thanh toán một phần thì không gộp."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4, GA: 1})
    h = ok(may.post(TN_TT, f"/order/{o}/hoa-don", {"tach": [[{"dongOrderId": d[BIA], "soLuong": 4}], [{"dongOrderId": d[GA], "soLuong": 1}]]}), 201)[0]
    ok(tra(may, h))
    mo_ban(may, "B06")
    loi(may.post(TN_BAN, "/ban/B05/gop", {"banDich": "B06", "cach": "Dồn sang"}), 409)


def test_gop_ban_bao_toan_tien(may):
    """Gộp B06 vào B05: tạm tính order đích bằng tổng hai order, tồn giữ không đổi, hóa đơn tạm cũ bị hủy."""
    o5, o6 = mo_ban(may, "B05"), mo_ban(may, "B06")
    goi_mon(may, o5, {BIA: 4})
    goi_mon(may, o6, {BIA: 3, GA: 1})
    cu = lap_hd(may, o6)
    giu = mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1")
    ok(may.post(TN_BAN, "/ban/B06/gop", {"banDich": "B05", "cach": "Dồn sang"}))
    assert lap_hd(may, o5)["tamTinh"] == 7 * 18000 + 180000
    assert mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1") == giu == 7
    loi(tra(may, cu), 409)
    loi(may.post(QLC_B, f"/order/{o6}/gui-mon", {"dong": [{"monId": BIA, "soLuong": 1}]}), 409)


def test_gop_ban_co_giam_gia_da_duyet(may):
    """Order nguồn đã được duyệt giảm 10% (18.000): gộp xong khoản giảm không được lan sang món của bàn đích.

    Tài liệu chỉ nói đề nghị *đang chờ* bị hủy, không nói đề nghị *đã duyệt* đi đâu: xem mục nghi vấn trong báo cáo.
    """
    o5, o6 = mo_ban(may, "B05"), mo_ban(may, "B06")
    goi_mon(may, o5, {BIA: 10})
    goi_mon(may, o6, {BIA: 10})
    g = ok(may.post(TN_TT, f"/order/{o6}/de-nghi-giam-gia", {"loaiGiam": "%", "mucGiam": 10, "nhomLyDo": "Sự cố", "lyDoChiTiet": "Đổ nước"}), 201)
    ok(may.post(QLC_B, f"/giam-gia/{g['id']}/duyet"))
    r = may.post(TN_BAN, "/ban/B06/gop", {"banDich": "B05", "cach": "Dồn sang"})
    if r.status_code == 200:
        h = lap_hd(may, o5)
        assert h["tienGiamNgoaiCt"] <= 18000
    else:
        loi(r, 409)


# =============================================================================================== order, bếp
@pytest.mark.parametrize("dong,ma", [([], 422), ([{"monId": BIA, "soLuong": 0}], 422), ([{"monId": BIA, "soLuong": 201}], 422), ([{"monId": BIA, "soLuong": -5}], 422),
                                     ([{"monId": BIA, "soLuong": 1.5}], 422), ([{"monId": BIA, "soLuong": 1, "ghiChu": "x" * 201}], 422),
                                     ([{"monId": BIA, "soLuong": 1, "gia": 1}], 422), ([{"soLuong": 1}], 422)],
                         ids=["rong", "0", "201", "am", "le", "ghi-chu-201", "tu-dat-gia", "thieu-mon"])
def test_gui_mon_input_sai(may, dong, ma):
    o = mo_ban(may)
    truoc = chup(may, "dong_order", "giu_ton")
    loi(may.post(NAM, f"/order/{o}/gui-mon", {"dong": dong}), ma)
    khong_doi(may, truoc)


def test_goi_dung_het_ton_va_qua_ton_mot_don_vi(may):
    """QT-KH-06: còn 87 chai: gọi 87 được, gọi thêm 1 bị chặn; hủy thì tồn khả dụng quay lại."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 87})[BIA]
    r = ok(may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": BIA, "soLuong": 1}]}))
    assert r["biChan"] and not r["daGui"]
    ok(may.post(NAM, f"/order/dong/{d}/huy", {"soLuong": 1, "lyDo": "Khách bớt"}))
    assert mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1") == 86


def test_mot_lan_gui_hai_dong_cung_mon_khong_vuot_ton(may):
    o = mo_ban(may)
    r = ok(may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": BIA, "soLuong": 50}, {"monId": BIA, "soLuong": 50}]}))
    assert len(r["daGui"]) == 1 and len(r["biChan"]) == 1
    assert mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1") == 50


def test_huy_tra_lai_qua_so_luong(may):
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4})[BIA]
    truoc = chup(may, "dong_order", "giu_ton", "huy_mon", "tra_lai_do_uong")
    for sl in (0, -1):
        loi(may.post(NAM, f"/order/dong/{d}/huy", {"soLuong": sl, "lyDo": "x"}), 422)
    loi(may.post(NAM, f"/order/dong/{d}/huy", {"soLuong": 5, "lyDo": "x"}), (409, 422))
    loi(may.post(NAM, f"/order/dong/{d}/huy", {"soLuong": 1, "lyDo": ""}), 422)
    loi(may.post(NAM, f"/order/dong/{d}/tra-lai", {"soLuong": 1}), 409)              # chưa ra bàn
    loi(may.post(NAM, f"/order/dong/{d}/da-phuc-vu"), 409)                          # bar chưa làm xong
    loi(may.post(NAM, "/order/dong/999999/huy", {"soLuong": 1, "lyDo": "x"}), 404)
    khong_doi(may, truoc)
    ok(may.post(MAY_BAR, f"/bep/dong/{d}/xong"))
    ok(may.post(NAM, f"/order/dong/{d}/da-phuc-vu"))
    loi(may.post(NAM, f"/order/dong/{d}/tra-lai", {"soLuong": 5}), (409, 422))
    ok(may.post(NAM, f"/order/dong/{d}/tra-lai", {"soLuong": 3}))
    loi(may.post(NAM, f"/order/dong/{d}/tra-lai", {"soLuong": 2}), (409, 422))


def test_bep_sai_thu_tu(may):
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4, GA: 1})
    loi(may.post(MAY_BEP, f"/bep/dong/{d[BIA]}/bat-dau"), 403)
    ok(may.post(MAY_BEP, f"/bep/dong/{d[GA]}/bat-dau"))
    loi(may.post(MAY_BEP, f"/bep/dong/{d[GA]}/bat-dau"), 409)
    ok(may.post(MAY_BEP, f"/bep/dong/{d[GA]}/xong"))
    loi(may.post(MAY_BEP, f"/bep/dong/{d[GA]}/xong"), 409)
    loi(may.post(MAY_BEP, f"/bep/dong/{d[GA]}/bat-dau"), 409)
    loi(may.post(MAY_BEP, "/bep/dong/999999/xong"), 404)
    ok(may.post(NAM, f"/order/dong/{d[BIA]}/huy", {"soLuong": 4, "lyDo": "x"}))
    loi(may.post(MAY_BAR, f"/bep/dong/{d[BIA]}/xong"), 409)                          # dòng đã hủy


def test_duyet_huy_mon_hai_lan(may):
    o = mo_ban(may)
    d = goi_mon(may, o, {1: 3})[1]
    ok(may.post(MAY_BEP, f"/bep/dong/{d}/bat-dau"))
    ok(may.post(NAM, f"/order/dong/{d}/de-nghi-huy", {"soLuong": 1, "lyDo": "Chê mặn"}), 201)
    loi(may.post(NAM, f"/order/dong/{d}/de-nghi-huy", {"soLuong": 3, "lyDo": "Chê mặn"}), 409)      # chỉ còn 2 chưa đề nghị
    h = ok(may.get(QLC_B, "/huy-mon/cho-duyet"))[0]["id"]
    ok(may.post(QLC_B, f"/huy-mon/{h}/duyet"))
    truoc = chup(may, "dong_order", "giao_dich_kho", "huy_mon", "nguyen_lieu")
    loi(may.post(QLC_B, f"/huy-mon/{h}/duyet"), 409)
    loi(may.post(QLC_B, f"/huy-mon/{h}/tu-choi", {"lyDo": "x"}), 409)
    loi(may.post(QLC_B, "/huy-mon/999999/duyet"), 404)
    khong_doi(may, truoc)


def test_quan_ly_ca_khong_tu_duyet_huy_mon_cua_minh(may):
    """Thiết kế 18: không tự duyệt."""
    o = mo_ban(may)
    d = goi_mon(may, o, {1: 3})[1]
    ok(may.post(MAY_BEP, f"/bep/dong/{d}/bat-dau"))
    ok(may.post(QLC_B, f"/order/dong/{d}/de-nghi-huy", {"soLuong": 1, "lyDo": "Chê mặn"}), 201)
    h = mot_gt(may, "SELECT max(id) FROM huy_mon")
    loi(may.post(QLC_B, f"/huy-mon/{h}/duyet"), (403, 409))


def test_order_da_dong_khong_goi_them(may):
    h = ban_da_tra(may)
    o = mot_gt(may, "SELECT don_goi_mon_id FROM hoa_don WHERE id = ?", (h["id"],))
    truoc = chup(may, "dong_order", "giu_ton")
    loi(may.post(QLC_B, f"/order/{o}/gui-mon", {"dong": [{"monId": BIA, "soLuong": 1}]}), 409)
    loi(may.post(QLC_B, f"/order/dong/{mot_gt(may, 'SELECT max(id) FROM dong_order')}/huy", {"soLuong": 1, "lyDo": "x"}), 409)
    loi(may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": BIA, "soLuong": 1}]}), (403, 409))
    khong_doi(may, truoc)
    loi(may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 2}), 409)                      # bàn còn Chờ dọn


# =============================================================================================== đặt bàn, đặt phòng
DAT = {"kenh": "Điện thoại", "tenKhach": "Anh Tùng", "sdtKhach": "0912000111", "soKhach": 4, "gioHen": "2026-11-14 22:00:00", "banId": 10}


@pytest.mark.parametrize("sua", [{"soKhach": 0}, {"soKhach": -3}, {"tenKhach": ""}, {"sdtKhach": "12"}, {"gioHen": "2026-11-13 10:00:00"},
                                 {"gioHen": "2026-02-30 10:00:00"}, {"gioHen": "22:00"}, {"banId": 999}, {"kenh": "Fax"}, {"loai": "Khác"}, {"banId": 27}],
                         ids=["0", "am", "ten-rong", "sdt-sai", "qua-khu", "ngay-khong-co", "thieu-ngay", "ban-khong-co", "kenh-la", "loai-la", "ban-vip"])
def test_dat_ban_input_sai(may, sua):
    truoc = chup(may, "dat_ban")
    loi(may.post(TN_BAN, "/dat-ban", {**DAT, **sua}), (403, 404, 409, 422))
    khong_doi(may, truoc)


@pytest.mark.parametrize("gio,ma", [("2026-11-14 23:59:00", 409), ("2026-11-15 00:00:00", 201)], ids=["119-phut", "120-phut"])
def test_khung_chan_trung_2_gio(may, gio, ma):
    """QT-BG-02: khung [giờ hẹn, +2 giờ). Đặt cách đúng 2 giờ thì không trùng."""
    ok(may.post(TN_BAN, "/dat-ban", DAT), 201)
    r = may.post(TN_BAN, "/dat-ban", {**DAT, "tenKhach": "Chị Lan", "sdtKhach": "0912000222", "gioHen": gio})
    if ma == 409:
        loi(r, 409)
    elif r.status_code != 201:                              # 00:00 là giờ đóng cửa: chặn vì lý do khác thì không phải lỗi trùng khung
        assert loi(r, (409, 422)).get("quyTac") != "QT-BG-02"


def test_vong_doi_dat_ban(may):
    d = ok(may.post(TN_BAN, "/dat-ban", DAT), 201)["id"]
    loi(may.post(TN_BAN, f"/dat-ban/{d}/xac-nhan", {"banId": 10}), 409)            # đã Chờ đến
    loi(may.post(TN_BAN, f"/dat-ban/{d}/huy", {}), 422)
    ok(may.post(TN_BAN, f"/dat-ban/{d}/huy", {"lyDo": "Khách bận", "benHuy": "Khách"}))
    truoc = chup(may, "dat_ban")
    loi(may.post(TN_BAN, f"/dat-ban/{d}/huy", {"lyDo": "x"}), 409)
    loi(may.post(TN_BAN, f"/dat-ban/{d}/khong-den"), 409)
    loi(may.patch(TN_BAN, f"/dat-ban/{d}", {"soKhach": 5}), 409)
    khong_doi(may, truoc)
    for u in ("/dat-ban/999999/huy", "/dat-ban/999999/xac-nhan"):
        loi(may.post(TN_BAN, u, {"lyDo": "x"} if "huy" in u else {"banId": 1}), 404)


def test_quan_ly_dat_phong_can_tuong_ung_so_cho(may):
    """Quyết định câu 8: chỉ ghi nhận hành vi hiện tại khi đặt quá số chỗ – phải có cảnh báo hoặc bị chặn."""
    r = may.post(QLC_B, "/dat-phong", {**DAT, "banId": 30, "soKhach": 40, "gioHen": "2026-11-18 19:00:00"})
    if r.status_code == 201:
        assert r.json().get("canhBao"), r.text[:300]
    else:
        loi(r, 409)


@pytest.mark.parametrize("goi,gio,ma", [(1, "2026-11-14 23:59:00", 409), (1, "2026-11-15 00:00:00", 201), (2, "2026-11-15 19:00:00", 409), (2, "2026-11-15 21:00:00", 201), (3, "2026-11-16 19:00:00", 409),
                                        (3, "2026-11-16 21:00:00", 201)],
                         ids=["co-ban-3h59", "co-ban-4h", "sinh-nhat-23h", "sinh-nhat-25h", "su-kien-47h", "su-kien-49h"])
def test_goi_decor_dat_truoc_toi_thieu(may, goi, gio, ma):
    """QT-BG-10: Cơ bản trước 4 giờ, Sinh nhật 24 giờ, Sự kiện 48 giờ."""
    r = may.post(QLC_B, "/dat-phong", {**DAT, "banId": 29, "soKhach": 8, "gioHen": gio, "goiDecorId": goi})
    ok(r, 201) if ma == 201 else loi(r, (409, 422))


# =============================================================================================== decor
def _viec(may):
    d = ok(may.post(QLC_B, "/dat-phong", {**DAT, "banId": 29, "soKhach": 8, "gioHen": "2026-11-15 19:00:00", "goiDecorId": 1}), 201)
    y = d["yeuCauDecor"]["id"]
    ok(may.post(TN_TT, f"/yeu-cau-decor/{y}/thu-coc", {"phuongThucTtId": 1}), 201)
    return d["id"], mot_gt(may, "SELECT id FROM viec_decor WHERE yeu_cau_decor_id = ?", (y,))


def test_decor_sai_thu_tu(may):
    _, v = _viec(may)
    u = f"/decor/viec/{v}"
    loi(may.post(QLC_B, f"{u}/hoan-tat"), 409)
    loi(may.post(QLC_B, f"{u}/tra-lai", {"lyDo": "Bóng xẹp"}), 409)                # chưa ai làm thì không có gì để trả lại
    ok(may.put(QLC_B, f"{u}/phan-cong", {"nhanVienIds": [7]}))
    loi(may.post(NAM, f"{u}/bao-xong"), 409)
    ok(may.post(NAM, f"{u}/bat-dau"))
    loi(may.post(NAM, f"{u}/bat-dau"), 409)
    loi(may.post(QLC_B, f"{u}/hoan-tat"), 409)
    loi(may.post(NAM, "/decor/viec/999999/bat-dau"), 404)


@pytest.mark.parametrize("ten,nd,kieu", [("a.exe", b"MZ" + b"0" * 100, "application/octet-stream"), ("a.jpg", b"", "image/jpeg"),
                                         ("a.jpg", b"<script>alert(1)</script>", "image/jpeg"), ("a.svg", b"<svg onload='x'/>", "image/svg+xml")],
                         ids=["exe", "rong", "html-doi-ten", "svg"])
def test_anh_decor_sai_loai(may, ten, nd, kieu):
    _, v = _viec(may)
    ok(may.put(QLC_B, f"/decor/viec/{v}/phan-cong", {"nhanVienIds": [7]}))
    ok(may.post(NAM, f"/decor/viec/{v}/bat-dau"))
    r = may.client.post(f"/api/decor/viec/{v}/anh", headers={"Authorization": f"Bearer {NAM}"}, files={"tep": (ten, io.BytesIO(nd), kieu)})
    loi(r, (409, 413, 415, 422))
    assert mot_gt(may, "SELECT count(*) FROM anh_xac_nhan_decor WHERE viec_decor_id = ?", (v,)) == 0


# =============================================================================================== đồng thời (NFR-05)
def _ma(rs):
    return sorted(r.status_code for r in rs)


def _mot_thanh_cong(rs, tot=(200, 201), chan=(409, 503)):
    dem = [r for r in rs if r.status_code in tot]
    xau = [r.status_code for r in rs if r.status_code not in (*tot, *chan)]
    assert len(dem) == 1 and not xau, _ma(rs)


def test_dong_thoi_thanh_toan_cung_hoa_don(may):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    h = lap_hd(may, o)
    ton = mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")
    _mot_thanh_cong(dong_thoi(*[lambda: tra(may, h)] * 8))
    assert mot_gt(may, "SELECT sum(so_tien) FROM khoan_thanh_toan WHERE hoa_don_id = ?", (h["id"],)) == 180000
    assert mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1") == ton - 10


def test_dong_thoi_mo_cung_ban(may):
    _mot_thanh_cong(dong_thoi(*[lambda: may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 4})] * 8))
    assert mot_gt(may, "SELECT count(*) FROM don_goi_mon o JOIN ban b ON b.id = o.ban_id WHERE b.ma = 'B05' AND o.trang_thai = 'Đang mở'") == 1


def test_dong_thoi_goi_phan_ton_cuoi(may):
    """Còn 87 chai, 6 lần gửi mỗi lần 20: đúng 4 lần được, không giữ quá tồn."""
    o = mo_ban(may)
    rs = dong_thoi(*[lambda: may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": BIA, "soLuong": 20}]})] * 6)
    assert all(r.status_code == 200 for r in rs), _ma(rs)
    assert sum(len(r.json()["daGui"]) for r in rs) == 4
    assert mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1") == 80


def test_dong_thoi_doi_diem(may):
    k = khach_moi(may, "0911000111")
    ban_da_tra(may, "B09", {BIA: 60}, {"sdt": "0911000111"})                       # 108 điểm: chỉ đổi được một lần
    _mot_thanh_cong(dong_thoi(*[lambda: may.post(k["token"], "/app-khach/doi-diem/1")] * 6))
    assert mot_gt(may, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = ?", (k["taiKhoan"]["id"],)) == 8


def test_dong_thoi_duyet_hoan_tien(may):
    may.dat_gio("2026-11-15 17:00:00")                      # ca B ngày 14/11 đã có phiếu chốt trong dữ liệu mẫu
    may.vao_ca("2026-11-15")
    h = ban_da_tra(may)
    p = ok(may.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "x", "dong": [{"dongHoaDonId": h["dong"][0]["id"], "soLuong": 3}]}), 201)
    ton = mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")
    _mot_thanh_cong(dong_thoi(*[lambda: may.post(QLC_B, f"/hoan-tien/{p['id']}/duyet")] * 6))
    assert mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1") == ton + 3


def test_dong_thoi_duyet_va_tu_choi_giam_gia(may):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    g = ok(may.post(TN_TT, f"/order/{o}/de-nghi-giam-gia", {"loaiGiam": "%", "mucGiam": 10, "nhomLyDo": "Sự cố", "lyDoChiTiet": "x"}), 201)["id"]
    rs = dong_thoi(*[lambda: may.post(QLC_B, f"/giam-gia/{g}/duyet"), lambda: may.post(CHU_QUAN, f"/giam-gia/{g}/tu-choi", {"lyDo": "x"})] * 4)
    _mot_thanh_cong(rs)


def test_dong_thoi_lap_hoan_tien_khong_vuot(may):
    h = ban_da_tra(may)
    than = {"phuongThucTtId": 1, "lyDo": "x", "dong": [{"dongHoaDonId": h["dong"][0]["id"], "soLuong": 6}]}
    _mot_thanh_cong(dong_thoi(*[lambda: may.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", than)] * 6))


def test_dong_thoi_thu_coc(may):
    y = ok(may.post(QLC_B, "/dat-phong", {**DAT, "banId": 29, "soKhach": 8, "gioHen": "2026-11-18 19:00:00", "goiDecorId": 1}), 201)["yeuCauDecor"]["id"]
    _mot_thanh_cong(dong_thoi(*[lambda: may.post(TN_TT, f"/yeu-cau-decor/{y}/thu-coc", {"phuongThucTtId": 1})] * 6))
    assert mot_gt(may, "SELECT count(*) FROM phieu_thu_coc WHERE yeu_cau_decor_id = ?", (y,)) == 1


def test_dong_thoi_phat_voucher(may):
    d = ok(may.post(CHU_QUAN, "/dot-phat", {"mauVoucherId": 5, "hanDung": "2026-11-30"}), 201)["id"]
    truoc = mot_gt(may, "SELECT count(*) FROM voucher")
    _mot_thanh_cong(dong_thoi(*[lambda: may.post(CHU_QUAN, f"/dot-phat/{d}/phat")] * 6))
    assert mot_gt(may, "SELECT count(*) FROM voucher") == truoc + 1


def test_dong_thoi_xac_nhan_dat_ban_cung_ban_cung_gio(may):
    """Hai yêu cầu online cùng giờ, cùng xác nhận vào B03: chỉ một được."""
    ids = [ok(may.client.post("/api/app-khach/dat-ban", json={"gioHen": "2026-11-15 19:00:00", "soKhach": 4, "tenKhach": f"Khách {i}",
                                                              "sdtKhach": f"098765432{i}"}), 201)["id"] for i in range(4)]
    _mot_thanh_cong(dong_thoi(*[lambda i=i: may.post(TN_BAN, f"/dat-ban/{i}/xac-nhan", {"banId": 3}) for i in ids]))


def test_dong_thoi_duyet_huy_mon(may):
    o = mo_ban(may)
    d = goi_mon(may, o, {1: 3})[1]
    ok(may.post(MAY_BEP, f"/bep/dong/{d}/bat-dau"))
    ok(may.post(NAM, f"/order/dong/{d}/de-nghi-huy", {"soLuong": 1, "lyDo": "x"}), 201)
    h = mot_gt(may, "SELECT max(id) FROM huy_mon")
    n = mot_gt(may, "SELECT count(*) FROM giao_dich_kho")
    _mot_thanh_cong(dong_thoi(*[lambda: may.post(QLC_B, f"/huy-mon/{h}/duyet")] * 6))
    assert mot_gt(may, "SELECT count(*) FROM giao_dich_kho") == n + 1


def test_dong_thoi_huy_cung_dong(may):
    """Hai máy cùng hủy 3 trong 4 chai: không được hủy tổng 6."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4})[BIA]
    _mot_thanh_cong(dong_thoi(*[lambda: may.post(NAM, f"/order/dong/{d}/huy", {"soLuong": 3, "lyDo": "x"})] * 4), chan=(409, 422, 503))
    assert mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1") == 1


def test_dong_thoi_dang_ky_cung_sdt(may):
    otp = ok(may.client.post("/api/app-khach/otp", json={"sdt": "0911000111"}))["maThu"]
    than = {"sdt": "0911000111", "maOtp": otp, "matKhau": "khach2026", "hoTen": "Khách", "dongYDieuKhoan": True}
    _mot_thanh_cong(dong_thoi(*[lambda: may.client.post("/api/app-khach/dang-ky", json=than)] * 5))
    assert mot_gt(may, "SELECT count(*) FROM tai_khoan_khach WHERE sdt = '0911000111'") == 1
