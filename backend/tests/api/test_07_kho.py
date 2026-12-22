"""P1 – Kho: nguyên liệu, nhà cung cấp, đề nghị, nhập, xuất, kiểm kê, điều chỉnh.

Căn cứ: QT-KH-01…13, NFR-04, NFR-05, thiết kế backend 9. Thủ kho ca kho trực máy MAY_KHO lúc 20:00 ngày 14/11.
"""
from __future__ import annotations

import pytest

from tests.api.tien_ich import (BEP_TRUONG, CHU_QUAN, MAY_BAR, MAY_BEP, MAY_KHO, QLC_B, chup, dong_thoi, khong_doi, loi, mot_gt, ok)

SO = ("giao_dich_kho", "nguyen_lieu", "lo_hang", "phieu_nhap", "dong_nhap", "phieu_xuat", "dong_xuat")
BIA2 = {"nguyenLieuId": 1, "dvtNhap": "két", "soLuongGiao": 2, "donGia": 312000, "maLo": "BHN-261201", "hanSuDung": "2027-11-01"}


def _ton(may, nl=1):
    return mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = ?", (nl,))


def _nhap(may, *dong, ncc=2):
    return may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": ncc, "dong": list(dong)})


# =============================================================================================== danh mục
NL = {"ma": "NL90", "ten": "Bia thử", "loai": "Có hạn sử dụng", "dvtKho": "chai", "tonToiThieu": 5, "nguongCanHanNgay": 7,
      "quyDoi": [{"dvtNhap": "két", "heSo": 24}]}


def test_nguyen_lieu_hop_le(may):
    n = ok(may.post(MAY_KHO, "/kho/nguyen-lieu", NL), 201)
    assert (n["ma"], n["quyDoi"]) == ("NL90", [{"dvtNhap": "két", "heSo": 24.0}])
    assert mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE ma = 'NL90'") == 0


@pytest.mark.parametrize("sua", [{"ma": ""}, {"ma": "   "}, {"ten": ""}, {"loai": "Khác"}, {"tonToiThieu": -1}, {"nguongCanHanNgay": -1},
                                 {"nguongCanHanNgay": 1.5}, {"quyDoi": [{"dvtNhap": "két", "heSo": 0}]}, {"quyDoi": [{"dvtNhap": "két", "heSo": -24}]},
                                 {"quyDoi": [{"dvtNhap": "két", "heSo": 24}, {"dvtNhap": "két", "heSo": 12}]}, {"tonSoSach": 1000}],
                         ids=["ma-rong", "ma-trang", "ten-rong", "loai-la", "toi-thieu-am", "nguong-am", "nguong-le", "he-so-0", "he-so-am",
                              "quy-doi-trung", "tu-dat-ton"])
def test_nguyen_lieu_input_sai(may, sua):
    truoc = chup(may, "nguyen_lieu", "quy_doi_dvt")
    loi(may.post(MAY_KHO, "/kho/nguyen-lieu", {**NL, **sua}), (409, 422))
    khong_doi(may, truoc)


def test_trung_ma_nguyen_lieu_va_ncc(may):
    ok(may.post(MAY_KHO, "/kho/nguyen-lieu", NL), 201)
    loi(may.post(MAY_KHO, "/kho/nguyen-lieu", {**NL, "ten": "Khác"}), 409, "TRUNG_LAP")
    n = {"ma": "NCC90", "ten": "NCC thử", "sdt": "0243000000"}
    ok(may.post(MAY_KHO, "/kho/nha-cung-cap", n), 201)
    loi(may.post(MAY_KHO, "/kho/nha-cung-cap", n), 409, "TRUNG_LAP")
    loi(may.post(MAY_KHO, "/kho/nha-cung-cap", {**n, "ma": "NCC91", "matHang": [999]}), (404, 409, 422))


@pytest.mark.parametrize("url", ["/kho/nguyen-lieu/999", "/kho/nha-cung-cap/999", "/kho/phieu-nhap/999", "/kho/phieu-xuat/999", "/kho/kiem-ke/999",
                                 "/kho/phieu-dieu-chinh/999", "/kho/de-nghi-nhap/999"])
def test_xem_ban_ghi_khong_co(may_chung, url):
    loi(may_chung.get(MAY_KHO, url), 404, "KHONG_TIM_THAY")


# =============================================================================================== nhập kho
@pytest.mark.parametrize("sua", [{"soLuongGiao": 0}, {"soLuongGiao": -1}, {"donGia": -1}, {"donGia": 1.5}, {"soLuongTraLai": 3}, {"soLuongTraLai": -1},
                                 {"nguyenLieuId": 999}, {"dvtNhap": "thùng gỗ"}, {"hanSuDung": "2026-13-01"}, {"hanSuDung": "2026-11-01"},
                                 {"soLuongGiao": 1e308}, {"ngaySanXuat": "2028-01-01"}],
                         ids=["0", "am", "gia-am", "gia-le", "tra-qua-giao", "tra-am", "nl-khong-co", "dvt-la", "han-sai", "da-het-han",
                              "cuc-lon", "nsx-sau-han"])
def test_phieu_nhap_input_sai(may, sua):
    """Sai ngay khi lập, hoặc chậm nhất là không nhập kho được; tồn không đổi."""
    ton = _ton(may)
    r = _nhap(may, {**BIA2, **sua})
    if r.status_code == 201:
        r = may.post(MAY_KHO, f"/kho/phieu-nhap/{r.json()['id']}/nhap-kho")
    loi(r, (404, 409, 422))
    assert _ton(may) == ton


@pytest.mark.parametrize("so", ["NaN", "Infinity", "-Infinity"])
def test_so_khong_phai_so_thuc(may, so):
    """JSON của Python nhận NaN, Infinity: phải trả 422 chứ không ghi vào tồn hay lỗi 500."""
    than = ('{"nhaCungCapId":2,"dong":[{"nguyenLieuId":1,"dvtNhap":"két","soLuongGiao":%s,"donGia":1000}]}' % so).encode()
    truoc = chup(may, *SO)
    loi(may.client.post("/api/kho/phieu-nhap", content=than, headers={"Authorization": f"Bearer {MAY_KHO}", "Content-Type": "application/json"}), 422)
    than = ('{"loai":"Hủy hàng hỏng","dong":[{"nguyenLieuId":1,"soLuong":%s,"lyDo":"x"}]}' % so).encode()
    loi(may.client.post("/api/kho/phieu-xuat", content=than, headers={"Authorization": f"Bearer {MAY_KHO}", "Content-Type": "application/json"}), (409, 422))
    khong_doi(may, truoc)


@pytest.mark.parametrize("so", ["NaN", "Infinity"])
def test_de_nghi_nhap_so_luong_vo_han(may, so):
    """Đề nghị nhập không so với tồn nên không có chốt chặn thứ hai: số vô hạn mà lưu được thì danh sách đề nghị hỏng."""
    than = ('{"ngayCanHang":"2026-11-21","dong":[{"nguyenLieuId":7,"soLuong":%s}]}' % so).encode()
    r = may.client.post("/api/kho/de-nghi-nhap", content=than, headers={"Authorization": f"Bearer {MAY_BEP}", "Content-Type": "application/json"})
    ds = may.get(MAY_KHO, "/kho/de-nghi-nhap")
    assert ds.status_code == 200, "danh sách đề nghị nhập lỗi 500 sau khi gửi số vô hạn"
    loi(r, (409, 422))


def test_nhap_kho_hai_lan_va_sua_sau_nhap(may):
    """QT-KH-04, KH-12: nhập kho đúng một lần; phiếu đã nhập không sửa, không xóa."""
    p = ok(_nhap(may, BIA2), 201)
    ton = _ton(may)
    ok(may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho"))
    assert _ton(may) == ton + 48
    assert mot_gt(may, "SELECT sum(so_luong) FROM giao_dich_kho WHERE nguyen_lieu_id = 1") == ton + 48      # sổ cái = tồn
    truoc = chup(may, *SO)
    loi(may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho"), 409)
    loi(may.put(MAY_KHO, f"/kho/phieu-nhap/{p['id']}", {"nhaCungCapId": 2, "dong": [BIA2]}), 409)
    loi(may.delete(MAY_KHO, f"/kho/phieu-nhap/{p['id']}"), 409)
    khong_doi(may, truoc)
    loi(may.post(MAY_KHO, "/kho/phieu-nhap/999/nhap-kho"), 404)


def test_phieu_nhap_rong_va_dong_khong_thuoc_phieu(may):
    rong = ok(_nhap(may), 201)                              # phiếu nháp rỗng được lưu, nhưng không nhập kho được
    loi(may.post(MAY_KHO, f"/kho/phieu-nhap/{rong['id']}/nhap-kho"), 409)
    a, b = ok(_nhap(may, BIA2), 201), ok(_nhap(may, {**BIA2, "maLo": "BHN-261202"}), 201)
    truoc = chup(may, "dong_nhap")
    loi(may.put(MAY_KHO, f"/kho/phieu-nhap/{a['id']}", {"nhaCungCapId": 2, "dong": [{**BIA2, "id": b["dong"][0]["id"]}]}), (404, 409, 422))
    khong_doi(may, truoc)


def test_nhieu_dong_mot_dong_sai_thi_khong_nhap_dong_nao(may):
    """NFR-04: nhập nhiều dòng thành công trọn vẹn hoặc không."""
    p = ok(_nhap(may, BIA2, {"nguyenLieuId": 2, "dvtNhap": "thùng", "soLuongGiao": 1, "donGia": 220000}), 201)      # coca thiếu lô, hạn
    truoc = chup(may, *SO)
    loi(may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho"), 409)
    khong_doi(may, truoc)


def test_dong_thoi_nhap_kho(may):
    p = ok(_nhap(may, BIA2), 201)
    ton = _ton(may)
    rs = dong_thoi(*[lambda: may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho")] * 6)
    assert sorted(r.status_code for r in rs).count(200) == 1 and all(r.status_code in (200, 409, 503) for r in rs), [r.status_code for r in rs]
    assert _ton(may) == ton + 48


# =============================================================================================== đề nghị nhập
@pytest.mark.parametrize("than", [{"ngayCanHang": "2026-11-21", "dong": []}, {"ngayCanHang": "2026-11-13", "dong": [{"nguyenLieuId": 7, "soLuong": 1}]},
                                  {"ngayCanHang": "2026-11-21", "dong": [{"nguyenLieuId": 7, "soLuong": 0}]},
                                  {"ngayCanHang": "2026-11-21", "dong": [{"nguyenLieuId": 999, "soLuong": 1}]},
                                  {"ngayCanHang": "2026-11-21", "dong": [{"nguyenLieuId": 7, "soLuong": 1}, {"nguyenLieuId": 7, "soLuong": 2}]},
                                  {"dong": [{"nguyenLieuId": 7, "soLuong": 1}]}],
                         ids=["rong", "qua-khu", "0", "nl-khong-co", "trung-dong", "thieu-ngay"])
def test_de_nghi_nhap_sai(may, than):
    truoc = chup(may, "phieu_de_nghi_nhap", "dong_de_nghi_nhap")
    loi(may.post(MAY_BEP, "/kho/de-nghi-nhap", than), (404, 409, 422))
    khong_doi(may, truoc)


def test_vong_doi_de_nghi_nhap(may):
    d = ok(may.post(MAY_BEP, "/kho/de-nghi-nhap", {"ngayCanHang": "2026-11-21", "dong": [{"nguyenLieuId": 7, "soLuong": 1}]}), 201)["id"]
    loi(may.post(MAY_BAR, f"/kho/de-nghi-nhap/{d}/rut-lai"), 403)                   # trạm khác không rút phiếu của bếp
    loi(may.post(MAY_KHO, f"/kho/de-nghi-nhap/{d}/huy", {"lyDo": " "}), 422)
    ok(may.post(MAY_BEP, f"/kho/de-nghi-nhap/{d}/rut-lai"))
    loi(may.post(MAY_BEP, f"/kho/de-nghi-nhap/{d}/rut-lai"), 409)
    loi(may.post(MAY_KHO, f"/kho/de-nghi-nhap/{d}/da-dat-hang"), 409)
    loi(may.post(MAY_KHO, "/kho/de-nghi-nhap/999/da-dat-hang"), 404)


# =============================================================================================== xuất kho
def _huy(may, sl=3, **kw):
    return may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Hủy hàng hỏng", "gui": True, "dong": [{"nguyenLieuId": 1, "soLuong": sl, "lyDo": "Vỡ"}], **kw})


@pytest.mark.parametrize("sl", [0, -1, 88])
def test_huy_qua_ton_hoac_sai_so(may, sl):
    truoc = chup(may, *SO)
    loi(_huy(may, sl), (409, 422))
    khong_doi(may, truoc)


def test_huy_nhieu_dong_cung_nguyen_lieu_khong_vuot_ton(may):
    """Hai dòng 50 chai trên tồn 87: không được xác nhận thành tồn âm."""
    r = may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Hủy hàng hỏng", "gui": True, "dong": [{"nguyenLieuId": 1, "soLuong": 50, "lyDo": "Vỡ"}] * 2})
    if r.status_code == 201:
        r = may.post(QLC_B, f"/kho/phieu-xuat/{r.json()['id']}/xac-nhan")
    loi(r, (409, 422))
    assert _ton(may) == 87


def test_xac_nhan_huy_mot_lan_va_nguoi_lap_khong_tu_xac_nhan(may):
    p = ok(_huy(may), 201)
    loi(may.post(MAY_KHO, f"/kho/phieu-xuat/{p['id']}/xac-nhan"), 403)
    assert _ton(may) == 87
    ok(may.post(QLC_B, f"/kho/phieu-xuat/{p['id']}/xac-nhan"))
    truoc = chup(may, *SO)
    loi(may.post(QLC_B, f"/kho/phieu-xuat/{p['id']}/xac-nhan"), 409)
    loi(may.post(QLC_B, f"/kho/phieu-xuat/{p['id']}/tra-lai", {"lyDo": "x"}), 409)
    loi(may.put(MAY_KHO, f"/kho/phieu-xuat/{p['id']}", {"dong": [{"nguyenLieuId": 1, "soLuong": 1, "lyDo": "x"}]}), 409)
    khong_doi(may, truoc)


def test_hai_phieu_huy_cung_vuot_ton(may):
    """Hai phiếu 60 chai cùng chờ xác nhận: phiếu thứ hai bị chặn khi xác nhận."""
    a = _huy(may, 60)
    b = _huy(may, 60)
    ok(a, 201)
    ok(may.post(QLC_B, f"/kho/phieu-xuat/{a.json()['id']}/xac-nhan"))
    if b.status_code == 201:
        b = may.post(QLC_B, f"/kho/phieu-xuat/{b.json()['id']}/xac-nhan")
    loi(b, 409)
    assert _ton(may) == 27


def test_huy_khong_an_vao_phan_dang_giu_cho_order(may):
    """QT-KH-06: 80 chai đang giữ cho bàn; hủy 20 chai làm tồn (67) ít hơn phần đã hứa với khách. Hệ thống phải chặn hoặc cảnh báo."""
    from tests.api.tien_ich import BIA, goi_mon, mo_ban
    goi_mon(may, mo_ban(may), {BIA: 80})
    r = _huy(may, 20)
    if r.status_code == 201:
        r = may.post(QLC_B, f"/kho/phieu-xuat/{r.json()['id']}/xac-nhan")
    if r.status_code == 200:
        dau = may.sql("SELECT ton_so_sach, luong_dang_giu FROM nguyen_lieu WHERE id = 1")[0]
        assert dau["ton_so_sach"] >= dau["luong_dang_giu"], dau
    else:
        loi(r, 409)


def test_huy_tuoi_chi_bep_truong(may):
    than = {"loai": "Hủy hàng tươi cuối ngày", "dong": [{"nguyenLieuId": 8, "soCanThucTe": 1}]}
    loi(may.post(MAY_BEP, "/kho/phieu-xuat", than), (403, 409))
    loi(may.post(MAY_KHO, "/kho/phieu-xuat", than), (403, 409))
    loi(may.post(MAY_BAR, "/kho/phieu-xuat", {"loai": "Hủy hàng hỏng", "dong": [{"nguyenLieuId": 8, "soLuong": 1, "lyDo": "x"}]}), (403, 409))


def test_so_luong_nhieu_so_le(may):
    """Tồn kho giữ 3 chữ số lẻ: hủy 0,0001 kg tôm không được tạo giao dịch 0 hay làm lệch sổ cái với tồn."""
    r = may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Hủy hàng hỏng", "gui": True, "dong": [{"nguyenLieuId": 3, "soLuong": 0.0001, "lyDo": "x"}]})
    if r.status_code == 201:
        may.post(QLC_B, f"/kho/phieu-xuat/{r.json()['id']}/xac-nhan")
    else:
        loi(r, (409, 422))
    ton = _ton(may, 3)
    assert ton == pytest.approx(mot_gt(may, "SELECT sum(so_luong) FROM giao_dich_kho WHERE nguyen_lieu_id = 3"), abs=1e-9)
    assert ton == round(ton, 3), f"tồn có quá 3 số lẻ: {ton!r}"


# =============================================================================================== kiểm kê
def _bb(may, loai="Giữa ca"):
    return ok(may.post(MAY_BAR, "/kho/kiem-ke", {"loai": loai}), 201)["id"]


@pytest.mark.parametrize("dong", [[{"nguyenLieuId": 1, "soThucTe": -1}], [{"nguyenLieuId": 999, "soThucTe": 1}], [{"nguyenLieuId": 1}],
                                  [{"nguyenLieuId": 1, "soThucTe": 80}], [{"nguyenLieuId": 1, "soThucTe": 1e308, "lyDo": "x"}]],
                         ids=["am", "nl-khong-co", "thieu-so", "lech-khong-ly-do", "cuc-lon"])
def test_so_dem_sai(may, dong):
    b = _bb(may)
    truoc = chup(may, "dong_kiem_ke", "nguyen_lieu", "giao_dich_kho")
    loi(may.put(MAY_BAR, f"/kho/kiem-ke/{b}/dong", {"dong": dong}), (403, 404, 409, 422))
    khong_doi(may, truoc)


def _lech_lon(may):
    """Coca lệch 38 lon (QT-KH-04: vượt 2% tồn thì chủ quán duyệt). Lúc 23:00 tồn sổ cái là 78."""
    may.dat_gio("2026-11-14 23:00:00")
    b = _bb(may)
    return b, ok(may.put(MAY_BAR, f"/kho/kiem-ke/{b}/dong", {"dong": [{"nguyenLieuId": 2, "soThucTe": 40, "lyDo": "Mất"}]}))["dong"][0]


def test_duyet_dong_kiem_ke_hai_lan(may):
    b, d = _lech_lon(may)
    assert d["canChuQuanDuyet"]                              # QT-KH-05: vượt ngưỡng thì chủ quán duyệt
    loi(may.post(QLC_B, f"/kho/kiem-ke/dong/{d['id']}/duyet"), (403, 409))
    loi(may.post(MAY_BAR, f"/kho/kiem-ke/dong/{d['id']}/duyet"), 403)
    loi(may.post(CHU_QUAN, f"/kho/kiem-ke/dong/{d['id']}/tu-choi", {"lyDo": ""}), 422)
    ton = _ton(may, 2)
    ok(may.post(CHU_QUAN, f"/kho/kiem-ke/dong/{d['id']}/duyet"))
    assert _ton(may, 2) == ton + d["chenhLech"] == ton - 38
    truoc = chup(may, "nguyen_lieu", "giao_dich_kho", "phieu_dieu_chinh")
    loi(may.post(CHU_QUAN, f"/kho/kiem-ke/dong/{d['id']}/duyet"), 409)
    loi(may.put(MAY_BAR, f"/kho/kiem-ke/{b}/dong", {"dong": [{"nguyenLieuId": 2, "soThucTe": 5, "lyDo": "x"}]}), 409)
    khong_doi(may, truoc)
    loi(may.post(CHU_QUAN, "/kho/kiem-ke/dong/999999/duyet"), 404)


def test_dong_thoi_duyet_kiem_ke(may):
    _, d = _lech_lon(may)
    ton = _ton(may, 2)
    rs = dong_thoi(*[lambda: may.post(CHU_QUAN, f"/kho/kiem-ke/dong/{d['id']}/duyet")] * 6)
    assert [r.status_code for r in rs].count(200) == 1 and all(r.status_code in (200, 409, 503) for r in rs), [r.status_code for r in rs]
    assert _ton(may, 2) == ton + d["chenhLech"]


# =============================================================================================== điều chỉnh
DC = {"loai": "Sửa phiếu nhập", "phieuNhapId": 2, "lyDo": "Đếm lại", "dong": [{"dongNhapId": 3, "soLuongSau": 96}]}


@pytest.mark.parametrize("sua", [{"dong": []}, {"dong": [{"dongNhapId": 3, "soLuongSau": -1}]}, {"dong": [{"dongNhapId": 5, "soLuongSau": 1}]},
                                 {"dong": [{"dongNhapId": 3}]}, {"dong": [{"dongNhapId": 3, "soLuongSau": 96}] * 2}, {"lyDo": ""}, {"phieuNhapId": None},
                                 {"phieuNhapId": 999}, {"dong": [{"dongNhapId": 3, "soLuongSau": 0}]}],
                         ids=["rong", "am", "dong-phieu-khac", "khong-doi-gi", "trung-dong", "ly-do-rong", "thieu-phieu", "phieu-khong-co", "ve-0-khi-da-ban"])
def test_dieu_chinh_input_sai(may, sua):
    truoc = chup(may, "nguyen_lieu", "giao_dich_kho", "lo_hang")
    r = may.post(MAY_KHO, "/kho/phieu-dieu-chinh", {**DC, **sua})
    if r.status_code == 201:
        r = may.post(MAY_KHO, f"/kho/phieu-dieu-chinh/{r.json()['id']}/ghi-so")
    loi(r, (404, 409, 422))
    khong_doi(may, truoc)


def test_ghi_so_dieu_chinh_hai_lan(may):
    p = ok(may.post(MAY_KHO, "/kho/phieu-dieu-chinh", DC), 201)["id"]
    ok(may.post(MAY_KHO, f"/kho/phieu-dieu-chinh/{p}/ghi-so"))
    truoc = chup(may, "nguyen_lieu", "giao_dich_kho", "lo_hang", "phieu_dieu_chinh")
    loi(may.post(MAY_KHO, f"/kho/phieu-dieu-chinh/{p}/ghi-so"), 409)
    loi(may.delete(MAY_KHO, f"/kho/phieu-dieu-chinh/{p}"), 409)
    loi(may.put(MAY_KHO, f"/kho/phieu-dieu-chinh/{p}", {"lyDo": "x", "dong": DC["dong"]}), 409)
    khong_doi(may, truoc)


# =============================================================================================== tra cứu
@pytest.mark.parametrize("ts,ma", [({"nguyenLieuId": 999}, 404), ({}, 422), ({"nguyenLieuId": 1, "tuNgay": "2026-11-15", "denNgay": "2026-11-14"}, 422),
                                   ({"nguyenLieuId": 1, "tuNgay": "14/11/2026"}, 422)], ids=["khong-co", "thieu", "nguoc-ngay", "sai-dinh-dang"])
def test_the_kho_tham_so(may_chung, ts, ma):
    loi(may_chung.get(MAY_KHO, "/kho/the-kho", params=ts), (ma, 404) if ts.get("nguyenLieuId") == 999 else ma)


def test_bep_bar_khong_xem_ton_va_the_kho(may_chung):
    for t in (MAY_BEP, MAY_BAR):
        for u in ("/kho/ton-kho", "/kho/the-kho?nguyenLieuId=1"):
            loi(may_chung.get(t, u), 403)


def _khoa(x):
    """Mọi tên trường có giá trị khác null trong JSON."""
    if isinstance(x, dict):
        for k, v in x.items():
            if v is not None and not isinstance(v, (dict, list)):
                yield k
            yield from _khoa(v)
    elif isinstance(x, list):
        for v in x:
            yield from _khoa(v)


@pytest.mark.parametrize("url", ["/thuc-don/mon", "/thuc-don/mon/4", "/thuc-don/thuc-don-dang-ban", "/bep/hang-doi"])
@pytest.mark.parametrize("token", [MAY_BEP, MAY_BAR], ids=["bep", "bar"])
def test_bep_bar_khong_thay_gia_ban(may_chung, token, url):
    """YC-BG-09: bếp và bar không thấy giá bán."""
    r = may_chung.get(token, url)
    if r.status_code in (403, 404):
        return
    lo = {k for k in _khoa(ok(r)) if k.lower().startswith("gia") or k in ("donGia", "thanhTien")}
    assert not lo, lo


@pytest.mark.parametrize("url", ["/thuc-don/mon", "/thuc-don/mon/4", "/thuc-don/mon/4/dinh-muc", "/kho/nguyen-lieu", "/kho/nguyen-lieu/1", "/kho/ton-kho", "/bao-cao/doanh-thu"])
def test_phuc_vu_khong_thay_gia_von(may_chung, url):
    """YC-BG-09: phục vụ không thấy giá vốn, doanh thu."""
    from tests.api.tien_ich import NAM
    r = may_chung.get(NAM, url)
    if r.status_code == 403:
        return
    lo = {k for k in _khoa(ok(r)) if "von" in k.lower() or "doanhthu" in k.lower()}
    assert not lo, lo
