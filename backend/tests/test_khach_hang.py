"""Ca thử F1.8 Khách hàng thân thiết (thiết kế backend 20)."""
from tests.conftest import CHU_QUAN, QLC_B

TN_BAN, TN_TT, NAM = "may-thu-ngan@TB01#nv005", "may-thu-ngan@TB09#nv006", "may-phuc-vu@TB02#nv007"


def _hd(token):
    return {"Authorization": f"Bearer {token}"}


def test_dang_ky_tao_nhanh_kich_hoat_va_doi_diem(may):
    c = may.client
    # thu ngân tạo nhanh → khách tích điểm ngay → tự kích hoạt trên app, giữ điểm
    k = may.post(TN_TT, "/khach-hang/tao-nhanh", {"sdt": "0912 345 678"}).json()
    assert k["trangThai"] == "Chưa kích hoạt" and k["maThanhVien"] == "TV-000002"
    o = may.post(TN_BAN, "/ban/B02/xep", {"soKhach": 2}).json()["order"]["id"]
    may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": 7, "soLuong": 4}]})
    h = may.post(TN_TT, f"/order/{o}/hoa-don", {"sdt": "0912345678"}).json()[0]
    may.post(TN_TT, f"/hoa-don/{h['id']}/thanh-toan", {"phienBan": h["phienBan"], "khoan": [{"ma": "TM", "soTien": h["tongPhaiTra"]}]})
    assert may.sql("SELECT diem_hien_co FROM tai_khoan_khach WHERE sdt = '0912345678'")[0]["diem_hien_co"] == 106
    otp = c.post("/api/app-khach/otp", json={"sdt": "0912345678"}).json()["maThu"]
    r = c.post("/api/app-khach/dang-ky", json={"sdt": "0912345678", "maOtp": "000000" if otp != "000000" else "111111",
                                                "matKhau": "khach2026", "hoTen": "Phạm Hà", "dongYDieuKhoan": True})
    assert r.status_code == 409
    r = c.post("/api/app-khach/dang-ky", json={"sdt": "0912345678", "maOtp": otp, "matKhau": "khach2026", "hoTen": "Phạm Hà",
                                                "ngaySinh": "1995-12-03", "dongYDieuKhoan": True})
    assert r.status_code == 201, r.text
    tk = r.json()
    assert tk["taiKhoan"]["trangThai"] == "Hoạt động" and tk["taiKhoan"]["diemHienCo"] == 106
    toi = c.get("/api/app-khach/toi", headers=_hd(tk["token"])).json()
    assert toi["hang"]["ten"] == "Thành viên" and toi["lenHang"] == {"hang": "Bạc", "conThieu": 5000000 - 1064000}
    r = c.post("/api/app-khach/doi-diem/1", headers=_hd(tk["token"]))
    assert r.status_code == 201 and r.json()["mucGiam"] == 50000
    assert c.get("/api/app-khach/toi", headers=_hd(tk["token"])).json()["diemHienCo"] == 6
    assert c.post("/api/app-khach/doi-diem/1", headers=_hd(tk["token"])).status_code == 409   # không đủ điểm
    assert c.get("/api/app-khach/toi", headers=_hd("nv001")).status_code == 401                # token nhân viên


def test_dat_ban_online_va_xac_nhan(may):
    c = may.client
    r = c.post("/api/app-khach/dat-ban", json={"gioHen": "2026-11-14 20:30:00", "soKhach": 4, "tenKhach": "Anh Minh",
                                                "sdtKhach": "0987654321"})
    assert r.status_code == 409                                                     # dưới 60 phút
    r = c.post("/api/app-khach/dat-ban", json={"gioHen": "2026-11-14 22:00:00", "soKhach": 4, "tenKhach": "Anh Minh",
                                                "sdtKhach": "0987654321"})
    assert r.status_code == 201 and r.json()["trangThai"] == "Chờ xác nhận" and r.json()["loaiBan"] == "Thường"
    d = r.json()
    assert may.post(QLC_B, f"/dat-ban/{d['id']}/xac-nhan", {"banId": 3}).status_code == 403   # bàn thường: thu ngân
    r = may.post(TN_BAN, f"/dat-ban/{d['id']}/xac-nhan", {"banId": 3})
    assert r.status_code == 200 and r.json()["trangThai"] == "Chờ đến" and r.json()["ban"] == "B03"
    # khách không tài khoản hủy bằng OTP
    otp = c.post("/api/app-khach/otp", json={"sdt": "0987654321", "mucDich": "Hủy đặt bàn", "datBanId": d["id"]}).json()["maThu"]
    r = c.post(f"/api/app-khach/dat-ban/{d['id']}/huy", json={"sdt": "0987654321", "maOtp": otp})
    assert r.status_code == 200 and r.json()["trangThai"] == "Đã hủy" and r.json()["benHuy"] == "Khách"


def test_goi_mon_qr(may):
    c = may.client
    qr = may.sql("SELECT ma_qr FROM ban WHERE ma = 'B05'")[0]["ma_qr"]
    assert c.post(f"/api/app-khach/ban/{qr}/goi-mon", json={"dong": [{"monId": 8, "soLuong": 2}]}).status_code == 409
    may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 4})
    trang = c.get(f"/api/app-khach/ban/{qr}").json()
    assert trang["ban"] == "B05" and all(m["trangThai"] == "Đang bán" for n in trang["thucDon"] for m in n["mon"])
    r = c.post(f"/api/app-khach/ban/{qr}/goi-mon", json={"dong": [{"monId": 8, "soLuong": 2}, {"monId": 10, "soLuong": 1}]})
    assert r.status_code == 200 and len(r.json()["daGui"]) == 2
    dong = {d["ten"]: d for d in r.json()["ban"]["order"]["dong"]}
    assert dong["Coca-Cola lon"]["trangThai"] == "Chờ xác nhận"
    assert may.sql("SELECT count(*) AS n FROM thong_bao WHERE loai = 'Gọi món QR' AND nhan_vien_id = 7")[0]["n"] == 1
    r = c.post(f"/api/app-khach/ban/{qr}/dong/{dong['Coca-Cola lon']['id']}/huy")
    assert "Coca-Cola lon" not in {d["ten"] for d in r.json()["order"]["dong"]}
    bia = dong["Bia Hà Nội chai 450 ml"]["id"]
    o = may.get(NAM, "/ban/B05/order").json()["id"]
    assert may.post(TN_TT, f"/order/{o}/hoa-don").status_code == 409              # còn dòng QR chờ xác nhận
    assert may.post(NAM, f"/order/dong/{bia}/xac-nhan-qr").json()["dong"][0]["trangThai"] == "Chờ làm"
    r = c.post(f"/api/app-khach/ban/{qr}/goi-thanh-toan")
    assert r.json()["order"]["dangGoiThanhToan"] is True
    assert may.get(NAM, "/phuc-vu/ban-cua-toi").json()["ban"][4]["order"]["khachGoiThanhToan"] is True
    assert c.post(f"/api/app-khach/ban/{qr}/huy-goi-thanh-toan").json()["order"]["dangGoiThanhToan"] is False


def test_chinh_sach_mau_dot_phat_bao_cao_va_xet_hang(may):
    r = may.post(CHU_QUAN, "/chinh-sach-diem", {"soTienMoiDiem": 20000, "hanDiemThang": 6, "soThangXetHang": 12, "ngayXetHang": 1,
                                                "hieuLucTu": "2026-12-01", "nguong": [
                                                    {"hangId": 1, "chiTieuToiThieu": 0}, {"hangId": 2, "chiTieuToiThieu": 1000000},
                                                    {"hangId": 3, "chiTieuToiThieu": 10000000, "mauVoucherLenHangId": 4}]})
    assert r.status_code == 201 and r.json()["trangThai"] == "Nháp"
    assert may.post(CHU_QUAN, f"/chinh-sach-diem/{r.json()['id']}/ban-hanh").json()["trangThai"] == "Đã ban hành"
    r = may.post(CHU_QUAN, "/mau-voucher", {"ma": "MV06", "ten": "Tri ân 20%", "loaiGiam": "%", "mucGiam": 20, "giamToiDa": 100000,
                                            "phamVi": "Món ăn", "soNgayHieuLuc": 10, "nguon": "Đợt phát"})
    assert r.status_code == 201
    d = may.post(CHU_QUAN, "/dot-phat", {"mauVoucherId": r.json()["id"], "hanDung": "2026-11-30", "loiNhan": "Tri ân"}).json()
    assert [k["maThanhVien"] for k in d["khachDuKien"]] == ["TV-000001"]
    r = may.post(CHU_QUAN, f"/dot-phat/{d['id']}/phat").json()
    assert r["trangThai"] == "Đã phát" and r["soKhachNhan"] == 1
    assert may.sql("SELECT count(*) AS n FROM thong_bao WHERE tai_khoan_khach_id = 1 AND loai = 'Voucher mới'")[0]["n"] == 1
    bc = may.get(CHU_QUAN, "/khach-hang/bao-cao", params={"tuNgay": "2026-11-14", "denNgay": "2026-11-14"}).json()
    assert bc["doanhThuThanhVien"]["soHoaDon"] == 1 and bc["thanhVienTheoHang"][0]["soThanhVien"] == 1
    assert may.get(QLC_B, "/khach-hang", params={"tuKhoa": "0900"}).json()["tongSo"] == 1
    assert may.post(QLC_B, "/khach-hang/1/khoa", {"lyDo": "x"}).status_code == 403
    # xét hạng tháng 12 theo chính sách mới: khách mẫu chi 630.000 → vẫn Thành viên
    may.dat_gio("2026-12-01 06:30:00")
    r = may.post(CHU_QUAN, "/he-thong/viec-tu-dong/khach_hang.xet_hang/chay").json()
    assert r["trangThai"] == "Xong" and r["ketQua"]["ky"] == "2026-12"
    assert may.sql("SELECT hang_moi_id, chi_tieu_12_thang FROM lich_su_hang WHERE tai_khoan_khach_id = 1")[0]["hang_moi_id"] == 1
    r = may.post(CHU_QUAN, "/he-thong/viec-tu-dong/khach_hang.het_han/chay").json()
    assert r["ketQua"]["voucherHetHan"] == 1                                           # voucher đợt phát hạn 30/11


def test_phat_voucher_dich_danh(may):
    """QT-KQ-05: chủ quán bớt, thêm từng khách trước khi phát; tài khoản bị khóa không nhận."""
    c = may.client
    ids = []
    for sdt, ten in (("0911000001", "Khách Một"), ("0911000002", "Khách Hai")):
        otp = c.post("/api/app-khach/otp", json={"sdt": sdt}).json()["maThu"]
        ids.append(c.post("/api/app-khach/dang-ky", json={"sdt": sdt, "maOtp": otp, "matKhau": "khach2026", "hoTen": ten,
                                                          "dongYDieuKhoan": True}).json()["taiKhoan"]["id"])
    mau = next(m for m in may.get(CHU_QUAN, "/mau-voucher").json() if m["nguon"] == "Đợt phát")["id"]
    d = may.post(CHU_QUAN, "/dot-phat", {"mauVoucherId": mau, "hanDung": "2026-12-30"}).json()
    assert len(d["khachDuKien"]) == 3
    url = f"/dot-phat/{d['id']}/phat"
    assert may.post(CHU_QUAN, url, {"khachIds": []}).status_code == 409
    assert may.post(CHU_QUAN, url, {"khachIds": [9999]}).status_code == 404
    may.post(CHU_QUAN, f"/khach-hang/{ids[0]}/khoa", {"lyDo": "Vi phạm"})
    assert may.post(CHU_QUAN, url, {"khachIds": ids[:1]}).status_code == 409       # chỉ có khách bị khóa; có khách khác thì bỏ qua người bị khóa
    r = may.post(CHU_QUAN, url, {"khachIds": [ids[1], ids[1]]}).json()
    assert r["soKhachNhan"] == 1 and [k["hoTen"] for k in r["khachNhan"]] == ["Khách Hai"]


def test_thuc_don_cong_khai_va_tra_cuu_dat_ban(may):
    c = may.client
    td = c.get("/api/app-khach/thuc-don").json()
    assert td["nhom"] and all("soPhanConBan" not in m for n in td["nhom"] for m in n["mon"])
    d = c.post("/api/app-khach/dat-ban", json={"gioHen": "2026-11-16 19:00:00", "soKhach": 4, "tenKhach": "Anh Tra",
                                               "sdtKhach": "0911000003"}).json()
    # chỉ biết số điện thoại thì không xem được (NFR-10): phải có mã gửi về số đó
    assert c.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0911000003"}).status_code == 422
    assert c.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0911000003", "maOtp": "000000"}).status_code == 409
    ma = c.post("/api/app-khach/otp", json={"sdt": "0911000003", "mucDich": "Tra cứu đặt bàn"}).json()["maThu"]
    sai = "111111" if ma != "111111" else "222222"
    assert c.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0911000003", "maOtp": sai}).status_code == 409
    r = c.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0911000003", "maOtp": ma}).json()
    assert [x["id"] for x in r] == [d["id"]] and "tenKhach" not in r[0]
    # mã dùng lại được trong 5 phút (xem lại sau khi hủy), nhưng chỉ cho đúng số điện thoại đó
    assert c.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0911000003", "maOtp": ma}).status_code == 200
    assert c.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0911000004", "maOtp": ma}).status_code == 409
    may.dat_gio("2026-11-14 20:06:00")
    assert c.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0911000003", "maOtp": ma}).status_code == 409   # hết hạn


def test_thuc_don_co_mo_ta_va_thoi_gian_ra_mon(may):
    """Khách xem được mô tả và thời gian chế biến: trung bình lượt thật, ít hơn 5 lượt thì lấy thời gian chuẩn."""
    mon = {m["id"]: m for n in may.client.get("/api/app-khach/thuc-don").json()["nhom"] for m in n["mon"]}
    assert all(m["moTa"] and m["thoiGianPhut"] >= 1 for m in mon.values())
    luot = {r["id"]: (r["so"], r["tb"], r["chuan"]) for r in may.sql(
        "SELECT m.id, count(v.ma) AS so, avg(v.so_phut) AS tb, m.thoi_gian_chuan_phut AS chuan FROM mon m LEFT JOIN v_thoi_gian_ra_mon v ON v.ma = m.ma GROUP BY m.id")}
    du = [i for i in mon if luot[i][0] >= 5]
    thieu = [i for i in mon if luot[i][0] < 5]
    assert du and thieu
    assert all(mon[i]["laTrungBinh"] and abs(mon[i]["thoiGianPhut"] - luot[i][1]) <= 0.5 for i in du if luot[i][1] >= 1)
    assert all(not mon[i]["laTrungBinh"] and mon[i]["thoiGianPhut"] == luot[i][2] for i in thieu)


def test_nang_cap_dien_mo_ta_nhung_khong_ghi_de(tmp_path):
    import sqlite3
    from tao_csdl import nang_cap, tao
    f = tao(tmp_path / "a.db")
    with sqlite3.connect(f) as c:
        c.execute("UPDATE mon SET mo_ta = NULL")
    c.close()
    assert nang_cap(f)[0] == ["điền mô tả cho 47 món mẫu"]
    with sqlite3.connect(f) as c:
        c.execute("UPDATE mon SET mo_ta = NULL WHERE id <> 1")
        c.execute("UPDATE mon SET mo_ta = 'Quán tự viết' WHERE id = 1")
    c.close()
    assert nang_cap(f) == ([], None)                  # quán đã có mô tả riêng thì không điền lại


def test_che_so_dien_thoai_voi_quan_ly_ca(may):
    assert may.get(QLC_B, "/khach-hang/1").json()["sdt"] == "0900***001"                                  # NFR-10
    assert may.get(CHU_QUAN, "/khach-hang/1").json()["sdt"] == "0900000001"


def test_dong_ho_chay_tiep_sau_khi_khoi_dong_lai(may):
    """Khởi động lại trên CSDL đang dùng dở thì giờ giả lập không lùi về GIO_GIA_LAP."""
    from app.chung import dong_ho
    from app.chung.ket_noi import mo_ket_noi
    may.dat_gio("2026-11-14 21:30:00")
    conn = mo_ket_noi(may.duong_dan)
    dong_ho.ghi_moc(conn)
    assert dong_ho.moc_tiep_tuc(conn, "2026-11-14 20:00:00") >= "2026-11-14 21:31:00"
    assert dong_ho.moc_tiep_tuc(conn, "2026-11-20 08:00:00") == "2026-11-20 08:00:00"
    assert dong_ho.moc_tiep_tuc(conn, None) is None
    conn.close()
