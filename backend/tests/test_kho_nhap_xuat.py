"""Ca thử F1.4.1–F1.4.9 (thiết kế backend 9.1–9.10)."""
import pytest

from tests.conftest import BEP_TRUONG, CHU_QUAN, MAY_BAR, MAY_BEP, MAY_KHO, QLC_A, QLC_B


def test_nguyen_lieu(may):
    r = may.get(QLC_B, "/kho/nguyen-lieu").json()
    assert r["tongSo"] == 13 and r["demTheo"] == {"Có hạn sử dụng": 6, "Tươi trong ngày": 2, "Vật tư": 5}
    bia = may.get(QLC_B, "/kho/nguyen-lieu/1").json()
    assert bia["giaVonBinhQuan"] == 12222.22 and bia["quyDoi"] == [{"dvtNhap": "két", "heSo": 24.0}]
    r = may.post(MAY_KHO, "/kho/nguyen-lieu", {"ma": "NL009", "ten": "Nghêu", "loai": "Tươi trong ngày", "dvtKho": "kg",
                                             "tonToiThieu": 2})
    assert r.status_code == 201 and r.json()["tonToiThieu"] is None and r.json()["canhBao"]
    assert may.patch(MAY_KHO, "/kho/nguyen-lieu/1", {"loai": "Vật tư"}).status_code == 409
    assert may.post(QLC_B, "/kho/nguyen-lieu", {"ma": "X", "ten": "X", "loai": "Vật tư", "dvtKho": "cái"}).status_code == 403


def test_nha_cung_cap(may):
    r = may.get(MAY_KHO, "/kho/nha-cung-cap", params={"tuKhoa": "coca"}).json()
    assert r["tongSo"] == 1 and r["duLieu"][0]["ma"] == "NCC02"
    ncc = may.get(MAY_KHO, "/kho/nha-cung-cap/2").json()
    assert {p["soPhieu"] for p in ncc["phieuGanNhat"]} == {"PN-20261114-02"}
    assert may.post(MAY_KHO, "/kho/nha-cung-cap/2/ngung-giao-dich").json()["dangDung"] is False
    r = may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 2, "dong": [
        {"nguyenLieuId": 1, "dvtNhap": "két", "soLuongGiao": 1, "donGia": 300000}]})
    assert r.status_code == 409


def _phieu_bia_coca(may):
    return may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 2, "dong": [
        {"nguyenLieuId": 1, "dvtNhap": "két", "soLuongGiao": 2, "donGia": 312000, "maLo": "BHN-261115", "hanSuDung": "2027-11-01"},
        {"nguyenLieuId": 2, "dvtNhap": "thùng", "soLuongGiao": 1, "donGia": 220000}]})


def test_phieu_nhap_kho(may):
    r = _phieu_bia_coca(may)
    assert r.status_code == 201, r.text
    p = r.json()
    assert p["soPhieu"] == "PN-20261114-04" and p["tongTien"] == 844000
    assert len(p["kiemTra"]) == 1 and "Coca-Cola" in p["kiemTra"][0]["message"]
    gv = {g["nguyenLieuId"]: g for g in p["giaVonSauNhap"]}
    # tồn sổ sách hiện có 87 chai (gồm chứng từ mẫu tới 15/11): (87 × 12.222,22 + 48 × 13.000) / 135
    assert gv[1]["giaVonSau"] == pytest.approx(round((87 * 12222.22 + 48 * 13000) / 135, 2), abs=0.01)
    r = may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho")
    assert r.status_code == 409 and r.json()["chiTiet"]
    dong = [{**d, "dvtNhap": d["dvtNhap"]} for d in p["dong"]]
    body = {"nhaCungCapId": 2, "dong": [
        {"id": dong[0]["id"], "nguyenLieuId": 1, "dvtNhap": "két", "soLuongGiao": 2, "donGia": 312000,
         "maLo": "BHN-261115", "hanSuDung": "2027-11-01"},
        {"id": dong[1]["id"], "nguyenLieuId": 2, "dvtNhap": "thùng", "soLuongGiao": 1, "donGia": 220000,
         "maLo": "COC-261115", "hanSuDung": "2027-07-01"}]}
    r = may.put(MAY_KHO, f"/kho/phieu-nhap/{p['id']}", body)
    assert r.status_code == 200 and r.json()["kiemTra"] == []
    r = may.post(MAY_KHO, f"/kho/phieu-nhap/{p['id']}/nhap-kho")
    assert r.status_code == 200, r.text
    nl = may.sql("SELECT ton_so_sach, gia_von_binh_quan FROM nguyen_lieu WHERE id = 1")[0]
    assert nl["ton_so_sach"] == 135 and nl["gia_von_binh_quan"] == pytest.approx(gv[1]["giaVonSau"], abs=0.01)
    assert may.sql("SELECT ton_lo FROM lo_hang WHERE ma_lo = 'BHN-261115'")[0]["ton_lo"] == 48
    assert may.sql("SELECT gia_gan_nhat FROM ncc_nguyen_lieu WHERE nha_cung_cap_id = 2 AND nguyen_lieu_id = 1")[0][
        "gia_gan_nhat"] == 312000
    # phiếu đã nhập: không sửa, không xóa
    assert may.put(MAY_KHO, f"/kho/phieu-nhap/{p['id']}", body).status_code == 409
    assert may.delete(MAY_KHO, f"/kho/phieu-nhap/{p['id']}").status_code == 409
    # bar báo thiếu
    r = may.post(MAY_BAR, f"/kho/phieu-nhap/{p['id']}/xac-nhan-nhan", {"ketQua": "Thiếu hoặc hỏng"})
    assert r.status_code == 422
    r = may.post(MAY_BAR, f"/kho/phieu-nhap/{p['id']}/xac-nhan-nhan",
                 {"ketQua": "Thiếu hoặc hỏng", "ghiChu": "Thiếu 2 lon Coca"})
    assert r.status_code == 200 and r.json()["nhanHang"]["trangThai"] == "Báo thiếu/hỏng"
    tb = may.sql("SELECT nhan_vien_id FROM thong_bao WHERE loai = 'Báo thiếu hàng'")
    assert tb == [{"nhan_vien_id": 13}]


def test_xoa_phieu_nhap_nhap(may):
    p = _phieu_bia_coca(may).json()
    assert may.delete(MAY_KHO, f"/kho/phieu-nhap/{p['id']}").status_code == 204
    assert may.sql("SELECT count(*) AS n FROM lo_hang WHERE ma_lo = 'BHN-261115'")[0]["n"] == 0


def test_nhap_hang_tuoi_mo_ban_lai(may):
    # Mực nướng đang tạm ngưng vì hết tồn (20:31); nhập thêm mực thì tự mở bán lại
    may.dat_gio("2026-11-14 21:00:00")
    r = may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 1, "dong": [
        {"nguyenLieuId": 7, "dvtNhap": "kg", "soLuongGiao": 2, "donGia": 280000}]})
    r = may.post(MAY_KHO, f"/kho/phieu-nhap/{r.json()['id']}/nhap-kho").json()
    assert [m["ten"] for m in r["monMoBan"]] == ["Mực nướng sa tế"]
    het = may.sql("SELECT thoi_diem_co_lai FROM nhat_ky_het_ton WHERE nguyen_lieu_id = 7")
    assert het[0]["thoi_diem_co_lai"] is not None


def test_de_nghi_nhap(may):
    may.dat_gio("2026-11-14 21:00:00")
    r = may.post(MAY_BEP, "/kho/de-nghi-nhap", {"ngayCanHang": "2026-11-21", "dong": [
        {"nguyenLieuId": 7, "soLuong": 3.5}, {"nguyenLieuId": 8, "soLuong": 4.7}]})
    assert r.status_code == 201, r.text
    dn = r.json()
    assert dn["soPhieu"] == "DN-20261114-01" and "hết lúc 20:31" in dn["dong"][0]["goiY"]
    assert may.post(MAY_KHO, f"/kho/de-nghi-nhap/{dn['id']}/rut-lai").status_code == 403
    assert may.post(MAY_KHO, f"/kho/de-nghi-nhap/{dn['id']}/da-dat-hang").json()["trangThai"] == "Đã đặt hàng"
    pn = may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 1, "phieuDeNghiNhapId": dn["id"], "dong": [
        {"nguyenLieuId": 7, "dvtNhap": "kg", "soLuongGiao": 3.5, "donGia": 280000}]}).json()
    may.post(MAY_KHO, f"/kho/phieu-nhap/{pn['id']}/nhap-kho")
    assert may.get(MAY_BEP, f"/kho/de-nghi-nhap/{dn['id']}").json()["trangThai"] == "Đã nhận"


def test_huy_hang_hong(may):
    r = may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Hủy hàng hỏng", "dong": [{"nguyenLieuId": 1, "soLuong": 3}]})
    assert r.status_code == 409                                   # thiếu lý do dòng
    r = may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Hủy hàng hỏng", "gui": True, "dong": [
        {"nguyenLieuId": 1, "soLuong": 3, "lyDo": "Rơi két khi chuyển ra quầy bar"}]})
    assert r.status_code == 201, r.text
    p = r.json()
    assert p["soPhieu"] == "HU-20261114-01" and p["trangThai"] == "Chờ xác nhận"
    assert p["dong"][0]["maLo"] == "BHN-261114"                   # FEFO trên lô còn tồn (260926 đã hết)
    assert may.post(QLC_A, f"/kho/phieu-xuat/{p['id']}/xac-nhan").status_code == 403   # ngoài ca
    r = may.post(QLC_B, f"/kho/phieu-xuat/{p['id']}/tra-lai", {"lyDo": "Ghi rõ két nào"})
    assert r.json()["trangThai"] == "Nháp" and r.json()["traLai"]["lyDo"] == "Ghi rõ két nào"
    may.put(MAY_KHO, f"/kho/phieu-xuat/{p['id']}", {"dong": [
        {"nguyenLieuId": 1, "soLuong": 3, "lyDo": "Rơi két số 3 khi chuyển ra quầy bar"}]})
    may.post(MAY_KHO, f"/kho/phieu-xuat/{p['id']}/gui")
    r = may.post(QLC_B, f"/kho/phieu-xuat/{p['id']}/xac-nhan")
    assert r.status_code == 200 and r.json()["trangThai"] == "Đã xác nhận"
    assert may.sql("SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")[0]["ton_so_sach"] == 84
    gd = may.sql("SELECT loai, so_luong FROM giao_dich_kho ORDER BY id DESC LIMIT 1")[0]
    assert gd == {"loai": "Xuất hủy", "so_luong": -3.0}
    # vượt tồn
    r = may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Hủy hàng hỏng", "dong": [
        {"nguyenLieuId": 1, "soLuong": 500, "lyDo": "x"}]})
    assert r.status_code == 409


def test_tra_ncc_thu_kho_tu_xac_nhan(may):
    r = may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Trả nhà cung cấp", "nhaCungCapId": 2, "gui": True, "dong": [
        {"nguyenLieuId": 2, "maLo": "COC-261020", "soLuong": 19, "lyDo": "Cận hạn"}]})
    assert r.status_code == 201, r.text
    p = r.json()
    assert p["soPhieu"].startswith("TR-") and p["trangThai"] == "Đã xác nhận" and p["nguoiXacNhan"]["id"] == 13
    assert may.sql("SELECT ton_lo FROM lo_hang WHERE ma_lo = 'COC-261020'")[0]["ton_lo"] == 0


def test_huy_lo_het_han(may):
    assert may.get(MAY_KHO, "/kho/phieu-xuat/goi-y", params={"loai": "Hủy hết hạn"}).json()["duLieu"] == []
    r = may.post(MAY_KHO, "/kho/phieu-xuat", {"loai": "Hủy hết hạn", "dong": [{"nguyenLieuId": 4, "maLo": "NGO-261030"}]})
    assert r.status_code == 409 and "chưa hết hạn" in r.json()["chiTiet"][0]["message"]


def test_huy_hang_tuoi_cuoi_ngay(may):
    r = may.post(BEP_TRUONG, "/kho/phieu-xuat", {"loai": "Hủy hàng tươi cuối ngày", "dong": [
        {"nguyenLieuId": 8, "soCanThucTe": 4.5}]})
    assert r.status_code == 409                                   # 14/11 đã có HC-20261114-01
    may.sql("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id) VALUES (11, '2026-11-15', 4, 5)")
    # 15/11 dữ liệu mẫu chưa nhập hàng tươi: nhập 4,6 kg ba chỉ lúc 14:00 (thủ kho trong ca kho)
    may.dat_gio("2026-11-15 14:00:00")
    may.vao_ca("2026-11-15")
    pn = may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 1, "dong": [
        {"nguyenLieuId": 8, "dvtNhap": "kg", "soLuongGiao": 4.6, "donGia": 140000}]}).json()
    assert may.post(MAY_KHO, f"/kho/phieu-nhap/{pn['id']}/nhap-kho").status_code == 200
    may.dat_gio("2026-11-15 22:00:00")
    goi_y = may.get(BEP_TRUONG, "/kho/phieu-xuat/goi-y", params={"loai": "Hủy hàng tươi cuối ngày"}).json()["duLieu"]
    assert {g["ten"]: g["huyTheoSoSach"] for g in goi_y} == {"Mực ống tươi": 0, "Thịt ba chỉ": 4.6}   # mực đã bán hết
    r = may.post(BEP_TRUONG, "/kho/phieu-xuat", {"loai": "Hủy hàng tươi cuối ngày", "gui": True, "dong": [
        {"nguyenLieuId": 8, "soCanThucTe": 4.5}]})
    assert r.status_code == 201, r.text
    p = r.json()
    assert p["dong"][0]["soLuong"] == 4.6 and p["dong"][0]["lechKhiCan"] == -0.1
    r = may.post(QLC_B, f"/kho/phieu-xuat/{p['id']}/xac-nhan")
    assert r.status_code == 200, r.text
    assert [m["ten"] for m in r.json()["monTamNgung"]] == ["Ba chỉ nướng"]
    assert may.sql("SELECT ton_so_sach FROM nguyen_lieu WHERE id = 8")[0]["ton_so_sach"] == 0
    # DEF-094: cân lệch 0,1 kg ghi thành chênh lệch kiểm kê đã duyệt, giá trị 0 vì phiếu hủy đã tính
    kk = may.sql("SELECT chenh_lech, gia_tri_chenh_lech, trang_thai, nguoi_dem_id, nguoi_duyet_id FROM v_dong_kiem_ke"
                 " WHERE nguyen_lieu_id = 8 ORDER BY id DESC LIMIT 1")[0]
    assert kk == {"chenh_lech": -0.1, "gia_tri_chenh_lech": 0, "trang_thai": "Đã duyệt", "nguoi_dem_id": 11, "nguoi_duyet_id": 2}


def test_phieu_xuat_decor_da_co(may):
    from app.chung.ket_noi import mo_ket_noi
    from app.kho.dich_vu_phieu_xuat import lap_phieu_xuat_decor
    from app.chung.loi import LoiApi
    conn = mo_ket_noi(may.duong_dan)
    with pytest.raises(LoiApi):
        lap_phieu_xuat_decor(conn, 1)
    conn.close()


def test_ma_lo_chuan_hoa_va_trung(may):
    # KT-25: mã lô viết hoa, bỏ khoảng trắng; trùng mã cùng nguyên liệu bị chặn
    r = may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 2, "dong": [
        {"nguyenLieuId": 1, "dvtNhap": "két", "soLuongGiao": 1, "donGia": 300000, "maLo": " bhn-261120 ", "hanSuDung": "2027-11-01"}]})
    assert r.status_code == 201, r.text
    assert r.json()["dong"][0]["maLo"] == "BHN-261120"
    r = may.post(MAY_KHO, "/kho/phieu-nhap", {"nhaCungCapId": 2, "dong": [
        {"nguyenLieuId": 1, "dvtNhap": "két", "soLuongGiao": 1, "donGia": 300000, "maLo": "BHN-261114", "hanSuDung": "2027-11-01"}]})
    assert r.status_code == 409 and r.json()["quyTac"] == "QT-KH-07", r.text


def test_tra_ncc_theo_phieu_nhap_goc(may):
    """Thiết kế CSDL 12.2: có phiếu nhập gốc thì không ghi lặp nhà cung cấp; phiếu và lịch sử nhà cung cấp vẫn hiện đủ."""
    goc = may.sql("SELECT p.id, p.nha_cung_cap_id AS ncc, d.nguyen_lieu_id AS nl, l.ma_lo FROM phieu_nhap p JOIN dong_nhap d ON d.phieu_nhap_id = p.id"
                  " JOIN lo_hang l ON l.dong_nhap_id = d.id JOIN nguyen_lieu n ON n.id = d.nguyen_lieu_id"
                  " WHERE p.trang_thai = 'Đã nhập kho' AND l.ton_lo >= 1 AND l.trang_thai <> 'Hết hạn'"
                  " AND n.ton_so_sach - n.luong_dang_giu >= 1 LIMIT 1")[0]
    dong = [{"nguyenLieuId": goc["nl"], "maLo": goc["ma_lo"], "soLuong": 1}]
    than = {"loai": "Trả nhà cung cấp", "phieuNhapId": goc["id"], "lyDo": "Móp", "dong": dong}
    khac = may.sql("SELECT id FROM nha_cung_cap WHERE id <> ? LIMIT 1", (goc["ncc"],))[0]["id"]
    assert may.post(MAY_KHO, "/kho/phieu-xuat", {**than, "nhaCungCapId": khac}).status_code == 422
    p = may.post(MAY_KHO, "/kho/phieu-xuat", {**than, "nhaCungCapId": goc["ncc"]}).json()
    assert p["nhaCungCap"]["id"] == goc["ncc"] and p["phieuNhap"]["id"] == goc["id"]
    luu = lambda: may.sql("SELECT nha_cung_cap_id, phieu_nhap_id FROM phieu_xuat WHERE id = ?", (p["id"],))[0]
    assert luu() == {"nha_cung_cap_id": None, "phieu_nhap_id": goc["id"]}
    r = may.put(MAY_KHO, f"/kho/phieu-xuat/{p['id']}", {"lyDo": "Móp vỏ", "dong": dong})       # không gửi lại nhà cung cấp
    assert r.status_code == 200 and r.json()["nhaCungCap"]["id"] == goc["ncc"], r.text
    r = may.put(MAY_KHO, f"/kho/phieu-xuat/{p['id']}", {"lyDo": "Móp vỏ", "nhaCungCapId": goc["ncc"], "dong": dong})   # bỏ phiếu gốc
    assert r.status_code == 200 and luu() == {"nha_cung_cap_id": goc["ncc"], "phieu_nhap_id": None}, r.text
    may.put(MAY_KHO, f"/kho/phieu-xuat/{p['id']}", {**than, "nhaCungCapId": goc["ncc"]})
    for buoc in ("gui", "xac-nhan"):
        r = may.post(MAY_KHO, f"/kho/phieu-xuat/{p['id']}/{buoc}")
        assert r.status_code == 200, r.text
    ncc = may.get(MAY_KHO, f"/kho/nha-cung-cap/{goc['ncc']}").json()
    assert p["soPhieu"] in [x["soPhieu"] for x in ncc["phieuGanNhat"]]
