"""Luồng đúng và biên của F1.4 (kho): kiểm cả phản hồi lẫn dữ liệu trong CSDL.

Căn cứ: thiết kế mục 9; QT-KH-01…12.
"""
from __future__ import annotations

import pytest

from tests.api.test_04_hoan_tien_coc_chot_ca import ngay15
from tests.api.test_07_kho import BIA2, _bb, _huy, _nhap, _ton
from tests.api.test_12_luong_dung_ban_decor import _viec
from tests.api.tien_ich import BEP_TRUONG, CHU_QUAN, MAY_BAR, MAY_BEP, MAY_KHO, NAM, QLC_B, chup, khong_doi, loi, mot_gt, ok


def _dong(may, bang, id_):
    return may.sql(f"SELECT * FROM {bang} WHERE id = ?", (id_,))[0]


# =============================================================================================== danh mục
def test_sua_nguyen_lieu(may):
    ok(may.patch(MAY_KHO, "/kho/nguyen-lieu/1", {"ten": "Bia HN", "tonToiThieu": 0, "nguongCanHanNgay": 45, "quyDoi": [{"dvtNhap": "thùng", "heSo": 20}]}))
    r = _dong(may, "nguyen_lieu", 1)
    assert (r["ten"], r["ton_toi_thieu"], r["nguong_can_han_ngay"], r["ton_so_sach"], r["dvt_kho"]) == ("Bia HN", 0, 45, 87, "chai")
    assert may.sql("SELECT dvt_nhap, he_so FROM quy_doi_dvt WHERE nguyen_lieu_id = 1") == [{"dvt_nhap": "thùng", "he_so": 20}]


@pytest.mark.parametrize("sua", [{"loai": "Vật tư"}, {"dvtKho": "lon"}, {"dangDung": False}], ids=["doi-loai", "doi-dvt", "ngung-khi-con-ton"])
def test_sua_nguyen_lieu_da_co_giao_dich_bi_chan(may, sua):
    truoc = chup(may, "nguyen_lieu", "quy_doi_dvt")
    loi(may.patch(MAY_KHO, "/kho/nguyen-lieu/1", sua), 409)
    khong_doi(may, truoc)


def test_nha_cung_cap_sua_ngung_giao_dich_lai(may):
    ok(may.patch(MAY_KHO, "/kho/nha-cung-cap/2", {"ten": "Minh Phát mới", "ghiChu": None, "matHang": [1]}))
    r = _dong(may, "nha_cung_cap", 2)
    assert (r["ten"], r["ghi_chu"]) == ("Minh Phát mới", None)
    assert [x["nguyen_lieu_id"] for x in may.sql("SELECT nguyen_lieu_id FROM ncc_nguyen_lieu WHERE nha_cung_cap_id = 2")] == [1]
    ct = ok(may.get(MAY_KHO, "/kho/nha-cung-cap/2"))
    assert ct["matHang"][0]["giaGanNhat"] == 300000 and "PN-20261114-02" in [p["soPhieu"] for p in ct["phieuGanNhat"]]
    ok(may.post(MAY_KHO, "/kho/nha-cung-cap/2/ngung-giao-dich"))
    r = _nhap(may, BIA2)
    assert r.status_code == 409 or r.json()["kiemTra"], "nhà cung cấp ngừng giao dịch không được chọn (9.2)"
    ok(may.post(MAY_KHO, "/kho/nha-cung-cap/2/giao-dich-lai"))
    assert _dong(may, "nha_cung_cap", 2)["dang_dung"] == 1
    ok(_nhap(may, BIA2), 201)


def test_sua_nha_cung_cap_mat_hang_khong_co(may):
    truoc = chup(may, "nha_cung_cap", "ncc_nguyen_lieu")
    loi(may.patch(MAY_KHO, "/kho/nha-cung-cap/2", {"ten": "x", "matHang": [1, 999]}), (404, 422))
    khong_doi(may, truoc)


# =============================================================================================== đề nghị nhập
def _dn(may, token=MAY_BEP, **kw):
    return ok(may.post(token, "/kho/de-nghi-nhap", {"ngayCanHang": "2026-11-21", "dong": [{"nguyenLieuId": 7, "soLuong": 3.5}], **kw}), 201)


def test_sua_va_huy_de_nghi_nhap(may):
    d = _dn(may)
    assert d["trangThai"] == "Mới" and d["dong"][0]["soLuong"] == 3.5 and d["nguoiLap"]["id"] == 11
    u = f"/kho/de-nghi-nhap/{d['id']}"
    loi(may.put(MAY_KHO, u, {"ngayCanHang": "2026-11-22", "dong": [{"nguyenLieuId": 7, "soLuong": 1}]}), 403)      # chỉ người lập
    r = ok(may.put(MAY_BEP, u, {"ngayCanHang": "2026-11-22", "ghiChu": "Gấp", "dong": [{"nguyenLieuId": 7, "soLuong": 5}, {"nguyenLieuId": 8, "soLuong": 0.001}]}))
    assert (r["ngayCanHang"], r["ghiChu"], [x["soLuong"] for x in r["dong"]]) == ("2026-11-22", "Gấp", [5, 0.001])
    ok(may.post(MAY_KHO, f"{u}/da-dat-hang"))
    loi(may.put(MAY_BEP, u, {"ngayCanHang": "2026-11-22", "dong": [{"nguyenLieuId": 7, "soLuong": 1}]}), 409)      # đã đặt hàng
    loi(may.post(MAY_BEP, f"{u}/huy", {"lyDo": "x"}), 403)
    ok(may.post(MAY_KHO, f"{u}/huy", {"lyDo": "Nhà cung cấp hết hàng"}))
    assert _dong(may, "phieu_de_nghi_nhap", d["id"])["trang_thai"] == "Hủy"
    assert mot_gt(may, "SELECT count(*) FROM nhat_ky_thao_tac WHERE bang = 'phieu_de_nghi_nhap' AND ly_do = 'Nhà cung cấp hết hàng'") == 1
    loi(may.post(MAY_KHO, f"{u}/huy", {"lyDo": "x"}), 409)


def test_nhap_kho_theo_de_nghi_thi_de_nghi_da_nhan(may):
    d = _dn(may, dong=[{"nguyenLieuId": 1, "soLuong": 48}])["id"]
    p = ok(may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 2, "phieuDeNghiNhapId": d, "dong": [BIA2]}), 201)
    ok(may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho"))
    assert _dong(may, "phieu_de_nghi_nhap", d)["trang_thai"] == "Đã nhận"
    assert ok(may.get(MAY_KHO, f"/kho/de-nghi-nhap/{d}"))["phieuNhap"][0]["soPhieu"] == p["soPhieu"]


# =============================================================================================== phiếu nhập
def test_phieu_nhap_mau_02(may_chung):
    """Mẫu 02: 5 két bia 300.000, 2 thùng Coca 220.000: tổng 1.940.000, giá vốn bia sau nhập 12.222,22."""
    p = ok(may_chung.get(MAY_KHO, "/kho/phieu-nhap/2"))
    assert p["tongTien"] == 1940000 == sum(d["thanhTien"] for d in p["dong"]) and p["dong"][0]["soLuongKho"] == 120
    assert next(g for g in p["giaVonSauNhap"] if g["nguyenLieuId"] == 1)["giaVonSau"] == 12222.22
    assert p["thaoTacDuocPhep"] == []


@pytest.mark.parametrize("giao,tra,nhap", [(1, 0, 24), (2, 1, 24), (5, 0, 120), (0.5, 0, 12)])
def test_nhap_kho_cong_ton_va_gia_von(may, giao, tra, nhap):
    """QT-KH-01, 02: chỉ nhập phần đạt; giá vốn bình quân gia quyền theo đơn vị kho."""
    p = ok(_nhap(may, {**BIA2, "soLuongGiao": giao, "soLuongTraLai": tra,
                       "lyDoTraLai": "Hàng móp" if tra else None}), 201)
    assert p["trangThai"] == "Nháp" and _ton(may) == 87                              # nháp chưa đổi tồn
    gv = mot_gt(may, "SELECT gia_von_binh_quan FROM nguyen_lieu WHERE id = 1")
    r = ok(may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho"))
    assert r["trangThai"] == "Đã nhập kho" and r["tongTien"] == round((giao - tra) * 312000)
    assert _ton(may) == 87 + nhap
    moi = mot_gt(may, "SELECT gia_von_binh_quan FROM nguyen_lieu WHERE id = 1")
    assert moi == pytest.approx((87 * gv + nhap * 13000) / (87 + nhap), abs=0.02)
    lo = may.sql("SELECT * FROM lo_hang WHERE nguyen_lieu_id = 1 AND ma_lo = 'BHN-261201'")[0]
    assert (lo["ton_lo"], lo["han_su_dung"]) == (nhap, "2027-11-01")
    assert mot_gt(may, "SELECT gia_gan_nhat FROM ncc_nguyen_lieu WHERE nha_cung_cap_id = 2 AND nguyen_lieu_id = 1") == 312000


def test_tra_het_dong_nhap_khong_ghi_ton_gia_von_hay_cho_nhan(may):
    ton, gia = _ton(may), mot_gt(may, "SELECT gia_von_binh_quan FROM nguyen_lieu WHERE id = 1")
    gia_ncc = mot_gt(may, "SELECT gia_gan_nhat FROM ncc_nguyen_lieu WHERE nha_cung_cap_id = 2 AND nguyen_lieu_id = 1")
    de_nghi = _dn(may, dong=[{"nguyenLieuId": 1, "soLuong": 2}])
    p = ok(may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 2, "phieuDeNghiNhapId": de_nghi["id"],
                                                   "dong": [{**BIA2, "soLuongTraLai": 2,
                                                             "lyDoTraLai": "Bia bị nóng", "maLo": None,
                                                             "hanSuDung": None}]}), 201)
    assert p["kiemTra"] == [] and p["dong"][0]["soLuongKho"] == 0 and p["dong"][0]["thanhTien"] == 0
    r = ok(may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho"))
    d = r["dong"][0]
    assert r["trangThai"] == "Đã nhập kho" and r["tongTien"] == 0 and d["lyDoTraLai"] == "Bia bị nóng"
    assert r["nhanHang"]["trangThai"] == "Không có hàng cần nhận" and "xacNhanNhan" not in r["thaoTacDuocPhep"]
    assert _ton(may) == ton and mot_gt(may, "SELECT gia_von_binh_quan FROM nguyen_lieu WHERE id = 1") == gia
    assert mot_gt(may, "SELECT gia_gan_nhat FROM ncc_nguyen_lieu WHERE nha_cung_cap_id = 2 AND nguyen_lieu_id = 1") == gia_ncc
    assert mot_gt(may, "SELECT count(*) FROM giao_dich_kho WHERE dong_nhap_id = ?", (d["id"],)) == 0
    assert mot_gt(may, "SELECT count(*) FROM lo_hang WHERE dong_nhap_id = ?", (d["id"],)) == 0
    assert ok(may.get(MAY_BEP, "/kho/phieu-nhap", params={"choNhanHang": True}))["duLieu"] == []
    assert _dong(may, "phieu_de_nghi_nhap", de_nghi["id"])["trang_thai"] == "Mới"
    tin = may.sql("SELECT noi_dung FROM thong_bao WHERE nhan_vien_id = 11 AND bang_lien_quan = 'phieu_nhap' AND ban_ghi_lien_quan_id = ?", (p["id"],))
    ten = may.sql("SELECT ten FROM nguyen_lieu WHERE id = 1")[0]["ten"]
    assert len(tin) == 1 and ten in tin[0]["noi_dung"] and "trả 2 két (Bia bị nóng)" in tin[0]["noi_dung"]


def test_phieu_hon_hop_tra_het_chi_dong_co_hang_cho_xac_nhan(may):
    de_nghi = _dn(may, dong=[{"nguyenLieuId": 1, "soLuong": 2}])
    p = ok(may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 2, "phieuDeNghiNhapId": de_nghi["id"],
        "dong": [{**BIA2, "soLuongTraLai": 2, "lyDoTraLai": "Bia bị nóng", "maLo": None, "hanSuDung": None},
                  {"nguyenLieuId": 2, "dvtNhap": "thùng", "soLuongGiao": 1, "soLuongTraLai": 0,
                   "donGia": 220000, "maLo": "COC-VL22", "hanSuDung": "2027-06-01"}]}), 201)
    r = ok(may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho"))
    assert _dong(may, "phieu_de_nghi_nhap", de_nghi["id"])["trang_thai"] == "Đã nhận"
    ids = {d["nguyenLieuId"]: d["id"] for d in r["dong"]}
    assert r["nhanHang"]["trangThai"] == "Chờ xác nhận"
    assert [d["id"] for d in may.sql("SELECT d.id FROM dong_nhap d JOIN v_dong_nhap v ON v.id = d.id"
                                     " WHERE d.phieu_nhap_id = ? AND d.nguoi_nhan_id IS NULL AND v.so_luong_kho > 0",
                                     (p["id"],))] == [ids[2]]
    ok(may.post(MAY_BAR, f"/kho/phieu-nhap/{p['id']}/xac-nhan-nhan", {"ketQua": "Đủ"}))
    r = ok(may.get(MAY_BAR, f"/kho/phieu-nhap/{p['id']}"))
    assert r["nhanHang"]["trangThai"] == "Đã nhận đủ"
    assert may.sql("SELECT nguoi_nhan_id FROM dong_nhap WHERE id = ?", (ids[1],))[0]["nguoi_nhan_id"] is None
    assert may.sql("SELECT nguoi_nhan_id FROM dong_nhap WHERE id = ?", (ids[2],))[0]["nguoi_nhan_id"] is not None


def test_dong_tra_het_khong_hien_trong_nguon_dieu_chinh_va_bi_chan_neu_goi_api(may):
    p = ok(_nhap(may, {**BIA2, "soLuongTraLai": 2, "lyDoTraLai": "Không đạt", "maLo": None,
                       "hanSuDung": None}), 201)
    ok(may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho"))
    ds = ok(may.get(MAY_KHO, "/kho/phieu-dieu-chinh/chung-tu-goc", params={"loai": "phieu-nhap"}))["duLieu"]
    assert all(x["id"] != p["id"] for x in ds)
    d = p["dong"][0]
    r = loi(may.post(MAY_KHO, "/kho/phieu-dieu-chinh", {"loai": "Sửa phiếu nhập", "phieuNhapId": p["id"],
                 "lyDo": "Số lượng sai", "dong": [{"dongNhapId": d["id"], "soLuongSau": 1}]}), 409)
    assert "đã trả hết nhà cung cấp" in r["chiTiet"][0]["message"]


def test_khoa_ly_do_tra_lai_sau_khi_nhap_kho(may):
    import sqlite3
    p = ok(_nhap(may, {**BIA2, "soLuongTraLai": 1, "lyDoTraLai": "Bị móp"}), 201)
    ok(may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho"))
    conn = sqlite3.connect(may.duong_dan)
    try:
        with pytest.raises(sqlite3.IntegrityError, match="QT-KH-01"):
            conn.execute("UPDATE dong_nhap SET ly_do_tra_lai = 'Lý do khác' WHERE id = ?", (p["dong"][0]["id"],))
    finally:
        conn.close()


@pytest.mark.parametrize("sua,sach", [({"soLuongTraLai": 2}, False), ({"maLo": None}, False), ({"hanSuDung": None}, False), ({"dvtNhap": "thùng"}, False),
                                      ({"hanSuDung": "2026-11-14"}, False), ({"hanSuDung": "2026-11-15"}, True), ({"donGia": 0}, True)],
                         ids=["tra-het-thieu-ly-do", "thieu-ma-lo", "thieu-han", "dvt-la", "het-han-hom-nay", "han-ngay-mai", "hang-tang"])
def test_kiem_tra_dong_nhap_o_bien(may, sua, sach):
    """9.4: lỗi dòng gom vào kiemTra khi lưu nháp và chặn khi nhập kho. Hạn dùng phải sau ngày kinh doanh."""
    r = _nhap(may, {**BIA2, **sua})
    if r.status_code == 422 and not sach:
        return
    p = ok(r, 201)
    assert (p["kiemTra"] == []) == sach, p["kiemTra"]
    r = may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho")
    if sach:
        ok(r)
    else:
        chi_tiet = loi(r, 409, "VI_PHAM_QUY_TAC")["chiTiet"]
        assert chi_tiet and _ton(may) == 87
        if sua.get("soLuongTraLai") and not sua.get("lyDoTraLai"):
            assert any(x["truong"].endswith("lyDoTraLai") for x in chi_tiet)


def test_sua_phieu_nhap_thay_toan_bo_dong(may):
    p = ok(_nhap(may, BIA2, {"nguyenLieuId": 7, "dvtNhap": "kg", "soLuongGiao": 2, "donGia": 200000}), 201)
    r = ok(may.put(MAY_KHO, f"/kho/phieu-nhap/{p['id']}", {"nhaCungCapId": 2, "dong": [{**BIA2, "soLuongGiao": 3}]}))
    assert [(d["nguyenLieuId"], d["soLuongGiao"]) for d in r["dong"]] == [(1, 3)] and r["soPhieu"] == p["soPhieu"]
    assert mot_gt(may, "SELECT count(*) FROM dong_nhap WHERE phieu_nhap_id = ?", (p["id"],)) == 1
    ok(may.delete(MAY_KHO, f"/kho/phieu-nhap/{p['id']}"), 204)
    loi(may.get(MAY_KHO, f"/kho/phieu-nhap/{p['id']}"), 404)
    assert mot_gt(may, "SELECT count(*) FROM lo_hang WHERE ma_lo = 'BHN-261201'") == 0


def test_bep_bar_xac_nhan_nhan_hang(may):
    p = ok(_nhap(may, BIA2), 201)["id"]
    loi(may.post(MAY_BAR, f"/kho/phieu-nhap/{p}/xac-nhan-nhan", {"ketQua": "Đủ"}), 409)      # chưa nhập kho
    ok(may.post(MAY_KHO, f"/kho/phieu-nhap/{p}/nhap-kho"))
    loi(may.post(MAY_BAR, f"/kho/phieu-nhap/{p}/xac-nhan-nhan", {"ketQua": "Thiếu hoặc hỏng"}), (409, 422))      # bắt buộc ghi chú
    r = ok(may.post(MAY_BAR, f"/kho/phieu-nhap/{p}/xac-nhan-nhan", {"ketQua": "Thiếu hoặc hỏng", "ghiChu": "Vỡ 2 chai"}))
    d = may.sql("SELECT * FROM dong_nhap WHERE phieu_nhap_id = ?", (p,))[0]
    assert (d["nguoi_nhan_id"], d["ket_qua_nhan"], d["ghi_chu_nhan"]) == (12, "Thiếu hoặc hỏng", "Vỡ 2 chai")
    assert r["nhanHang"]["trangThai"] == "Báo thiếu/hỏng" and _ton(may) == 87 + 48         # không đổi tồn


# =============================================================================================== phiếu xuất
def test_vong_doi_phieu_huy(may):
    """Nháp → gửi → rút lại → sửa → gửi → trả lại → gửi → xác nhận (9.5, 9.7)."""
    p = ok(_huy(may, 3, gui=False), 201)
    u = f"/kho/phieu-xuat/{p['id']}"
    assert p["trangThai"] == "Nháp" and p["dong"][0]["maLo"] and p["dong"][0]["giaTri"] == round(3 * p["dong"][0]["giaVon"])
    loi(may.post(MAY_KHO, f"{u}/rut-lai"), 409)
    loi(may.post(QLC_B, f"{u}/xac-nhan"), 409)
    ok(may.post(MAY_KHO, f"{u}/gui"))
    loi(may.put(MAY_KHO, u, {"dong": [{"nguyenLieuId": 1, "soLuong": 1, "lyDo": "x"}]}), 409)
    ok(may.post(MAY_KHO, f"{u}/rut-lai"))
    assert ok(may.get(MAY_KHO, u))["trangThai"] == "Nháp"
    r = ok(may.put(MAY_KHO, u, {"dong": [{"nguyenLieuId": 1, "soLuong": 5, "lyDo": "Vỡ két"}]}))
    assert sum(d["soLuong"] for d in r["dong"]) == 5
    ok(may.post(MAY_KHO, f"{u}/gui"))
    loi(may.post(QLC_B, f"{u}/tra-lai", {"lyDo": " "}), 422)
    ok(may.post(QLC_B, f"{u}/tra-lai", {"lyDo": "Thiếu ảnh"}))
    r = _dong(may, "phieu_xuat", p["id"])
    assert (r["trang_thai"], r["ly_do_tra_lai"], r["nguoi_tra_lai_id"]) == ("Nháp", "Thiếu ảnh", 2) and _ton(may) == 87
    ok(may.post(MAY_KHO, f"{u}/gui"))
    ok(may.post(QLC_B, f"{u}/xac-nhan"))
    assert _ton(may) == 82
    sc = may.sql("SELECT sum(so_luong) AS s, min(loai) AS l FROM giao_dich_kho WHERE dong_xuat_id IN (SELECT id FROM dong_xuat WHERE phieu_xuat_id = ?)", (p["id"],))[0]
    assert (sc["s"], sc["l"]) == (-5, "Xuất hủy")
    for v in ("rut-lai", "huy", "gui"):
        loi(may.post(MAY_KHO, f"{u}/{v}", {"lyDo": "x"}), 409)


@pytest.mark.parametrize("gui", [False, True], ids=["nhap", "cho-xac-nhan"])
def test_huy_bo_phieu_xuat(may, gui):
    p = ok(_huy(may, 3, gui=gui), 201)["id"]
    r = may.post(MAY_KHO, f"/kho/phieu-xuat/{p}/huy")
    loi(r, (409, 422))                                                               # bắt buộc lý do
    ok(may.post(MAY_KHO, f"/kho/phieu-xuat/{p}/huy", {"lyDo": "Lập nhầm"}))
    assert _dong(may, "phieu_xuat", p)["trang_thai"] == "Đã hủy" and _ton(may) == 87
    loi(may.post(QLC_B, f"/kho/phieu-xuat/{p}/xac-nhan"), 409)
    loi(may.post(MAY_KHO, f"/kho/phieu-xuat/{p}/huy", {"lyDo": "x"}), 409)


@pytest.mark.parametrize("sl", [1, 2, 43, 86, 87])
def test_huy_hang_so_luong_trong_bien(may, sl):
    p = ok(_huy(may, sl), 201)["id"]
    ok(may.post(QLC_B, f"/kho/phieu-xuat/{p}/xac-nhan"))
    assert _ton(may) == pytest.approx(87 - sl)
    assert mot_gt(may, "SELECT sum(ton_lo) FROM lo_hang WHERE nguyen_lieu_id = 1") == pytest.approx(mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1"))


@pytest.mark.parametrize("sl", [0.001, 0.5, 1.5, 86.999])
def test_hang_dem_chai_khong_nhan_so_le(may, sl):
    truoc = chup(may, "phieu_xuat", "dong_xuat")
    loi(_huy(may, sl), (409, 422))
    khong_doi(may, truoc)


def test_tra_nha_cung_cap(may):
    """9.6: thủ kho lập và xác nhận; sổ cái Trả NCC; lô hết hạn trước xuất trước."""
    than = {"loai": "Trả nhà cung cấp", "nhaCungCapId": 2, "gui": True, "lyDo": "Cận hạn", "dong": [{"nguyenLieuId": 2, "soLuong": 19}]}
    loi(may.post(MAY_KHO, "/kho/phieu-xuat", {**than, "nhaCungCapId": None}), (409, 422))
    goi_y = ok(may.get(MAY_KHO, "/kho/phieu-xuat/goi-y", params={"loai": "Trả nhà cung cấp", "nguyenLieuId": 2, "soLuong": 19}))["duLieu"]
    p = ok(may.post(MAY_KHO, "/kho/phieu-xuat", than), 201)
    assert p["dong"][0]["maLo"] == goi_y[0]["maLo"]
    if p["trangThai"] != "Đã xác nhận":
        ok(may.post(MAY_KHO, f"/kho/phieu-xuat/{p['id']}/xac-nhan"))
    assert _ton(may, 2) == 67 - 19
    assert mot_gt(may, "SELECT loai FROM giao_dich_kho ORDER BY id DESC LIMIT 1") == "Trả NCC"


def test_sua_thuc_xuat_vat_tu_decor(may):
    """9.10 (QT-KH-12): vượt danh mục hoặc xuất thêm phải có lý do; ghi 0 khi không dùng; xác nhận trừ đúng thực xuất."""
    _, _, v = _viec(may)
    ok(may.put(QLC_B, f"/decor/viec/{v}/phan-cong", {"nhanVienIds": [7]}))
    ok(may.post(NAM, f"/decor/viec/{v}/bat-dau"))
    p = mot_gt(may, "SELECT id FROM phieu_xuat WHERE viec_decor_id = ?", (v,))
    u = f"/kho/phieu-xuat/{p}"
    d = ok(may.get(QLC_B, u))["dong"]
    a = next(x for x in d if x["nguyenLieuId"] == 9)
    assert a["soLuongDeXuat"] == a["soLuong"] == 10 and a["nguon"] == "Gói decor"
    loi(may.patch(QLC_B, f"{u}/dong", {"dong": [{"id": a["id"], "soLuong": 11}]}), (409, 422))
    loi(may.patch(QLC_B, f"{u}/dong", {"dong": [{"nguyenLieuId": 13, "soLuong": 1}]}), (409, 422))
    loi(may.patch(QLC_B, f"{u}/dong", {"dong": [{"nguyenLieuId": 13, "soLuong": 0, "lyDoChenh": "x"}]}), (409, 422))
    loi(may.patch(NAM, f"{u}/dong", {"dong": [{"id": a["id"], "soLuong": 9}]}), 403)
    khac = next(x for x in d if x["nguyenLieuId"] != 9)
    ok(may.patch(QLC_B, f"{u}/dong", {"dong": [{"id": a["id"], "soLuong": 12, "lyDoChenh": "Nổ 2 quả"}, {"id": khac["id"], "soLuong": 0}]}))
    truoc = {x["id"]: x["ton_so_sach"] for x in may.sql("SELECT id, ton_so_sach FROM nguyen_lieu")}
    ok(may.post(QLC_B, f"{u}/xac-nhan"))
    assert _ton(may, 9) == truoc[9] - 12 and _ton(may, khac["nguyenLieuId"]) == truoc[khac["nguyenLieuId"]]
    loi(may.patch(QLC_B, f"{u}/dong", {"dong": [{"id": a["id"], "soLuong": 1}]}), 409)


# =============================================================================================== kiểm kê
def test_bien_ban_mau_05(may_chung):
    """Mẫu 05: bia sổ 174 đếm 172, lệch −2; danh sách biên bản, bộ lọc dòng."""
    ds = ok(may_chung.get(QLC_B, "/kho/kiem-ke", params={"ngayKd": "2026-11-14"}))
    assert ds["tongSo"] == 1 and ds["duLieu"][0]["soBienBan"] == "KK-20261114-01"
    assert ok(may_chung.get(QLC_B, "/kho/kiem-ke", params={"loai": "Giữa ca"}))["duLieu"] == []
    b = ok(may_chung.get(QLC_B, "/kho/kiem-ke/1"))
    d = b["dong"][0]
    assert (d["tonSoSach"], d["soThucTe"], d["chenhLech"], d["giaTriChenhLech"]) == (174, 172, -2, -24444)
    for loc, dem in (("tat-ca", 7), ("co-chenh-lech", 2), ("da-duyet", 1), ("cho-chu-quan", 1)):
        assert len(ok(may_chung.get(QLC_B, "/kho/kiem-ke/1", params={"loc": loc}))["dong"]) == dem, loc
    can = ok(may_chung.get(QLC_B, "/kho/kiem-ke/1/can-dem"))
    can_dem = {x["nguyenLieuId"] for x in can}
    assert can_dem == {x["id"] for x in may_chung.sql("SELECT id FROM nguyen_lieu WHERE kiem_ke_hang_ngay = 1 AND dang_dung = 1")}


@pytest.mark.parametrize("loai,cau", [("Toàn bộ", "dang_dung = 1"), ("Cuối ngày", "kiem_ke_hang_ngay = 1 AND dang_dung = 1")])
def test_danh_sach_can_dem_theo_loai(ngay15, loai, cau):
    may = ngay15                                                                     # 14/11 đã có biên bản cuối ngày
    b = ok(may.post(QLC_B, "/kho/kiem-ke", {"loai": loai}), 201)
    assert {x["nguyenLieuId"] for x in b["danhSachCanDem"]} == {x["id"] for x in may.sql(f"SELECT id FROM nguyen_lieu WHERE {cau}")}
    loi(may.post(QLC_B, "/kho/kiem-ke", {"loai": "Cuối ngày", "ngayKd": "2026-11-14"}), 409)          # mỗi ngày một biên bản cuối ngày
    assert ok(may.get(QLC_B, f"/kho/kiem-ke/{b['id']}/can-dem")) and _dong(may, "bien_ban_kiem_ke", b["id"])["loai"] == loai


def _dem(may, b, nl, lech, ly_do="Vỡ"):
    so = next(x for x in ok(may.get(MAY_BAR, f"/kho/kiem-ke/{b}/can-dem")) if x["nguyenLieuId"] == nl)["tonSoSach"]
    r = ok(may.put(MAY_BAR, f"/kho/kiem-ke/{b}/dong", {"dong": [{"nguyenLieuId": nl, "soThucTe": so + lech, "lyDo": ly_do}]}))
    return so, next(d for d in r["dong"] if d["nguyenLieuId"] == nl)


def test_can_dem_tra_luong_da_ra_mon(may):
    """QT-KH-04: đếm đúng số trên kệ (tồn sổ trừ hàng đã ra bàn chưa thanh toán) thì không lệch, không cần lý do."""
    from tests.api.tien_ich import BIA, goi_mon, mo_ban
    b = _bb(may)
    nl = may.sql("SELECT nguyen_lieu_id FROM v_dinh_muc_hien_hanh WHERE mon_id = ?", (BIA,))[0]["nguyen_lieu_id"]

    def can():
        return next(x for x in ok(may.get(MAY_BAR, f"/kho/kiem-ke/{b}/can-dem")) if x["nguyenLieuId"] == nl)
    truoc = can()["luongDaRaMon"]
    d = goi_mon(may, mo_ban(may), {BIA: 6})
    assert can()["luongDaRaMon"] == truoc                                            # mới giữ, chai còn trên kệ
    ok(may.post(MAY_BAR, f"/bep/dong/{d[BIA]}/bat-dau"))
    c = can()
    assert c["luongDaRaMon"] == truoc + 6
    than = {"dong": [{"nguyenLieuId": nl, "soThucTe": c["tonSoSach"] - c["luongDaRaMon"]}]}
    x = next(x for x in ok(may.put(MAY_BAR, f"/kho/kiem-ke/{b}/dong", than))["dong"] if x["nguyenLieuId"] == nl)
    assert x["chenhLech"] == 0 and x["trangThai"] is None

def test_dem_khop_va_ra_soat(may):
    may.dat_gio("2026-11-14 23:00:00")
    b = _bb(may)
    _, d = _dem(may, b, 2, 0, None)
    assert d["trangThai"] is None and d["chenhLech"] == 0                            # không lệch
    _, d = _dem(may, b, 1, -1)
    assert d["trangThai"] == "Chờ duyệt" and not d["canChuQuanDuyet"]
    ok(may.post(QLC_B, f"/kho/kiem-ke/dong/{d['id']}/tu-choi", {"lyDo": "Đếm lại"}))
    r = _dong(may, "dong_kiem_ke", d["id"])
    assert (r["trang_thai"], r["ly_do_tu_choi"]) == ("Đếm lại", "Đếm lại")
    loi(may.post(QLC_B, f"/kho/kiem-ke/{b}/ra-soat"), 409)                            # còn dòng phải đếm lại
    may.dat_gio("2026-11-14 23:10:00")
    _, d = _dem(may, b, 1, -1)
    ton = _ton(may)
    ok(may.post(QLC_B, f"/kho/kiem-ke/dong/{d['id']}/duyet"))
    assert _ton(may) == ton - 1
    ok(may.post(QLC_B, f"/kho/kiem-ke/{b}/ra-soat"))
    assert _dong(may, "bien_ban_kiem_ke", b)["nguoi_ra_soat_id"] == 2


def test_ra_soat_khi_con_dong_cho_duyet(may):
    """9.11: chỉ rà soát xong khi mọi dòng lệch đã Đã duyệt (không còn Chờ duyệt, Đếm lại)."""
    may.dat_gio("2026-11-14 23:00:00")
    b = _bb(may)
    _dem(may, b, 1, -1)
    truoc = chup(may, "bien_ban_kiem_ke", "dong_kiem_ke")
    assert "1 dòng chờ duyệt" in loi(may.post(QLC_B, f"/kho/kiem-ke/{b}/ra-soat"), 409)["message"]
    khong_doi(may, truoc)


def test_dem_khop_roi_dem_lai_thay_lech(may):
    """9.11 bước 1: dòng "không lệch", cùng người đếm, thì được cập nhật số đếm. Đếm nhầm phải sửa được trên chính biên bản đó."""
    may.dat_gio("2026-11-14 23:00:00")
    b = _bb(may)
    _dem(may, b, 1, 0, None)
    _, d = _dem(may, b, 1, -1)
    assert (d["chenhLech"], d["trangThai"]) == (-1, "Chờ duyệt")
    ton = _ton(may)
    loi(may.post(QLC_B, f"/kho/kiem-ke/{b}/ra-soat"), 409)                            # sửa thành lệch thì vẫn phải qua duyệt
    ok(may.post(QLC_B, f"/kho/kiem-ke/dong/{d['id']}/duyet"))
    assert _ton(may) == ton - 1
    ok(may.post(QLC_B, f"/kho/kiem-ke/{b}/ra-soat"))
    truoc = chup(may, "dong_kiem_ke")
    loi(may.put(MAY_BAR, f"/kho/kiem-ke/{b}/dong", {"dong": [{"nguyenLieuId": 2, "soThucTe": 1, "lyDo": "x"}]}), 409)     # đã rà soát: khóa
    khong_doi(may, truoc)


@pytest.mark.parametrize("lech,vuot", [(-5, False), (5, False), (-6, True), (6, True)])
def test_nguong_kiem_ke_2_phan_tram(may, lech, vuot):
    """QT-KH-04: vượt khi |chênh| > 2% tồn sổ. Sổ cái bia lúc 20:00 là 277 chai, 2% là 5,54: 5 chai chưa vượt, 6 chai vượt."""
    b = _bb(may)
    so, d = _dem(may, b, 1, lech)
    assert (abs(lech) > so * 0.02) == vuot, f"tồn sổ {so} không còn hợp với ca thử"
    assert d["vuotNguong"] == vuot == d["canChuQuanDuyet"]


# =============================================================================================== điều chỉnh
def test_dieu_chinh_vong_doi(may):
    """Ca thử bắt buộc 9.16: PN-20261114-02 ghi 5 két, thực nhận 4: 120 → 96, sổ cái −24 giá 12.500."""
    g = ok(may.get(MAY_KHO, "/kho/phieu-dieu-chinh/chung-tu-goc", params={"loai": "phieu-nhap", "tuKhoa": "PN-20261114-02"}))["duLieu"]
    assert [x["so"] for x in g] == ["PN-20261114-02"] and g[0]["dong"][0]["soLuongKho"] == 120
    p = ok(may.post(MAY_KHO, "/kho/phieu-dieu-chinh", {"loai": "Sửa phiếu nhập", "phieuNhapId": 2, "lyDo": "Đếm lại",
                                                       "dong": [{"dongNhapId": 3, "soLuongSau": 100}]}), 201)
    u = f"/kho/phieu-dieu-chinh/{p['id']}"
    assert p["trangThai"] == "Nháp" and _ton(may) == 87
    r = ok(may.put(MAY_KHO, u, {"lyDo": "Thực nhận 4 két", "dong": [{"dongNhapId": 3, "soLuongSau": 96}]}))
    assert (r["lyDo"], r["dong"][0]["soLuongTruoc"], r["dong"][0]["soLuongSau"], r["dong"][0]["thayDoiTon"]) == ("Thực nhận 4 két", 120, 96, -24)
    assert p["id"] in [x["id"] for x in ok(may.get(MAY_KHO, "/kho/phieu-dieu-chinh", params={"trangThai": "Nháp"}))["duLieu"]]
    ok(may.post(MAY_KHO, f"{u}/ghi-so"))
    assert _ton(may) == 63
    sc = may.sql("SELECT * FROM giao_dich_kho ORDER BY id DESC LIMIT 1")[0]
    assert (sc["loai"], sc["so_luong"], sc["gia_von"]) == ("Điều chỉnh", -24, 12500)
    assert ok(may.get(MAY_KHO, u))["trangThai"] == "Đã ghi sổ"
    # số hiện hành của chứng từ gốc nay là 96 (9.16)
    g = ok(may.get(MAY_KHO, "/kho/phieu-dieu-chinh/chung-tu-goc", params={"loai": "phieu-nhap", "tuKhoa": "PN-20261114-02"}))["duLieu"]
    assert g[0]["dong"][0]["soLuongKho"] == 96


def test_dieu_chinh_gia_nhap_tom(may):
    """Ca thử bắt buộc 9.16: 380.000 → 370.000 × 3,0 kg: Điều chỉnh giá −30.000, tồn không đổi."""
    d = may.sql("SELECT d.id, d.phieu_nhap_id, d.nguyen_lieu_id FROM dong_nhap d WHERE d.don_gia = 380000")[0]
    ton = _ton(may, d["nguyen_lieu_id"])
    p = ok(may.post(MAY_KHO, "/kho/phieu-dieu-chinh", {"loai": "Sửa phiếu nhập", "phieuNhapId": d["phieu_nhap_id"], "lyDo": "Tính sai giá",
                                                       "dong": [{"dongNhapId": d["id"], "donGiaSau": 370000}]}), 201)
    assert p["dong"][0]["giaTriChenh"] == -30000
    ok(may.post(MAY_KHO, f"/kho/phieu-dieu-chinh/{p['id']}/ghi-so"))
    sc = may.sql("SELECT * FROM giao_dich_kho ORDER BY id DESC LIMIT 1")[0]
    assert (sc["loai"], sc["so_luong"], sc["gia_tri_dieu_chinh"]) == ("Điều chỉnh giá", 0, -30000) and _ton(may, d["nguyen_lieu_id"]) == ton


def test_dieu_chinh_phieu_kiem_ke_chi_doc(may):
    p = ok(may.get(CHU_QUAN, "/kho/phieu-dieu-chinh/1"))
    assert p["loai"] == "Kiểm kê" and p["bienBanKiemKe"]["soBienBan"] == "KK-20261114-01" and p["dong"][0]["thayDoiTon"] == -2
    truoc = chup(may, "phieu_dieu_chinh", "dong_dieu_chinh")
    loi(may.put(MAY_KHO, "/kho/phieu-dieu-chinh/1", {"lyDo": "x", "dong": [{"dongNhapId": 3, "soLuongSau": 1}]}), 409)
    loi(may.delete(MAY_KHO, "/kho/phieu-dieu-chinh/1"), 409)
    khong_doi(may, truoc)


def test_huy_het_han_theo_lo(may):
    """9.8: lô hết hạn hủy hết lô; lô còn hạn thì không dùng loại phiếu này."""
    loi(may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Hủy hết hạn", "gui": True, "dong": [{"nguyenLieuId": 1, "maLo": "BHN-260926", "soLuong": 1}]}), (409, 422))
    assert ok(may.get(MAY_KHO, "/kho/phieu-xuat/goi-y", params={"loai": "Hủy hết hạn"}))["duLieu"] == []
    loi(may.post(BEP_TRUONG, "/kho/phieu-xuat", {"loai": "Hủy hàng hỏng", "gui": True, "dong": [{"nguyenLieuId": 1, "soLuong": 1, "lyDo": "x"}]}), 403)
