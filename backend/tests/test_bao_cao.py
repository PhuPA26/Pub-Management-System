"""Ca thử F1.7 Báo cáo (thiết kế backend 11)."""
from tests.conftest import BEP_TRUONG, CHU_QUAN, MAY_KHO, QLC_A, QLC_B


def test_doanh_thu_ngay_da_chot(may):
    r = may.get(QLC_B, "/bao-cao/doanh-thu", params={"ngay": "2026-11-14"})
    assert r.status_code == 200, r.text
    r = r.json()
    assert r["tongQuan"]["doanhThuThuan"] == 48650000 and r["tongQuan"]["soHoaDon"] == 62
    assert r["trangThaiChot"] == {"2026-11-14": "Đã chốt 00:55"} and r["kySoSanh"]["tuNgay"] == "2026-11-07"
    assert {p["ma"]: p["soTien"] for p in r["theoPhuongThuc"]} == {"TM": 19200000, "CK": 26950000, "THE": 2500000}
    assert may.get(QLC_A, "/bao-cao/doanh-thu").status_code == 403              # quản lý ca ngoài ca


def test_doanh_thu_ngay_chua_chot(may):
    r = may.get(CHU_QUAN, "/bao-cao/doanh-thu", params={"ngay": "2026-11-15"}).json()
    v = may.sql("SELECT doanh_thu_thuan FROM v_doanh_thu_ngay WHERE ngay_kd = '2026-11-15'")[0]["doanh_thu_thuan"]
    assert r["tongQuan"]["doanhThuThuan"] == v and r["trangThaiChot"] == {}
    tuan = may.get(CHU_QUAN, "/bao-cao/doanh-thu", params={"ky": "tuan", "ngay": "2026-11-14"}).json()
    assert tuan["ky"]["tuNgay"] == "2026-11-09" and tuan["tongQuan"]["doanhThuThuan"] == 48650000 + v


def test_mon_ban_chay(may):
    r = may.get(QLC_B, "/bao-cao/mon-ban-chay", params={"ngay": "2026-11-14"}).json()
    assert r["duLieu"] and r["duLieu"][0]["hang"] == 1 and r["danhSachBanChay"] is None
    assert r["duLieu"][0]["banChay"]["trangThai"] == "Không vào danh sách"
    assert may.get(QLC_B, "/bao-cao/mon-ban-chay", params={"dinhDang": "xlsx"}).status_code == 200


def test_ton_kho_tong_hop(may):
    r = may.get(CHU_QUAN, "/bao-cao/ton-kho", params={"ngay": "2026-11-14"}).json()
    bia = next(x for x in r["duLieu"] if x["nguyenLieuId"] == 1)
    assert (bia["tonDau"], bia["nhap"], bia["xuatBan"], bia["dieuChinhDaDuyet"], bia["tonCuoi"]) == (240, 120, 186, -2, 172)
    assert r["tomTat"]["chenhLechChoDuyet"]["giaTri"] == -228000
    ba_chi = next(x for x in r["duLieu"] if x["nguyenLieuId"] == 8)
    assert "HC-20261114-01" in ba_chi["ghiChu"]
    assert may.get(QLC_B, "/bao-cao/ton-kho").status_code == 403


def test_that_thoat(may):
    r = may.get(CHU_QUAN, "/bao-cao/that-thoat", params={"ngay": "2026-11-14"}).json()
    khoan = {k["ma"]: k for k in r["khoan"]}
    assert khoan["huy-het-han"]["giaTri"] == 70000 and khoan["huy-hang-tuoi"]["giaTri"] == 56000
    assert khoan["chenh-chot-ca"]["giaTri"] == -20000
    ct = may.get(CHU_QUAN, "/bao-cao/that-thoat/chi-tiet", params={"khoan": "chenh-chot-ca", "ngay": "2026-11-14"}).json()
    assert ct["duLieu"][0]["nguoiThucHien"]["hoTen"] == "Lê Thị Hoa"
    assert may.get(QLC_B, "/bao-cao/that-thoat").status_code == 403


def test_ra_mon(may):
    r = may.get(BEP_TRUONG, "/bao-cao/ra-mon", params={"ngay": "2026-11-14"}).json()
    assert r["theoTram"] and r["caQuan"]["soMon"] >= 1
    r = may.get(MAY_KHO, "/bao-cao/ra-mon", params={"ngay": "2026-11-14"}).json()
    assert r["theoTram"] is None and isinstance(r["monBiChan"], list)


def test_bao_cao_ngay_va_chot(may):
    r = may.get(QLC_B, "/bao-cao/bao-cao-ngay/2026-11-14").json()
    assert r["trangThai"] == "Đã chốt" and r["soLieu"]["doanhThuThuan"] == 48650000 and r["viecConMo"] == []
    assert may.post(QLC_B, "/bao-cao/bao-cao-ngay/2026-11-14/chot").status_code == 409
    may.dat_gio("2026-11-15 23:30:00")
    may.vao_ca("2026-11-15")
    r = may.post(QLC_B, "/bao-cao/bao-cao-ngay/2026-11-15/chot")
    assert r.status_code == 409 and "Lê Thị Hoa" in r.json()["chiTiet"][0]["message"]
    may.sql("INSERT INTO phieu_chot_ca (so_phieu, phan_ca_id, ngay_kd, tien_dau_ca, so_hoa_don, thoi_diem_chot)"
            " VALUES ('CC-20261115-01', 18, '2026-11-15', 2000000, 1, '2026-11-15 23:00:00')")
    may.sql("UPDATE phieu_chot_ca SET trang_thai = 'Đã nhận', nguoi_nhan_id = 2, thoi_diem_nhan = '2026-11-15 23:05:00'"
            " WHERE so_phieu = 'CC-20261115-01'")
    assert may.put(QLC_B, "/bao-cao/bao-cao-ngay/2026-11-15/ghi-chu", {"ghiChu": "Tiệc P02 kết thúc 22:40"}).status_code == 200
    r = may.post(QLC_B, "/bao-cao/bao-cao-ngay/2026-11-15/chot")
    assert r.status_code == 200, r.text
    r = r.json()
    assert r["trangThai"] == "Đã chốt" and r["ghiChuQuanLy"] == "Tiệc P02 kết thúc 22:40"
    assert r["danhSachBanChay"]["daLap"] is False
    v = may.sql("SELECT doanh_thu_thuan FROM v_bao_cao_ngay WHERE ngay_kd = '2026-11-15'")[0]["doanh_thu_thuan"]
    assert r["soLieu"]["doanhThuThuan"] == v
    assert may.put(QLC_B, "/bao-cao/bao-cao-ngay/2026-11-15/ghi-chu", {"ghiChu": "x"}).status_code == 409


def test_lap_danh_sach_ban_chay_du_7_ngay(may):
    for i in range(1, 7):
        ngay = f"2026-11-{i + 7:02d}"
        may.sql("INSERT INTO bao_cao_ngay (ngay_kd, trang_thai) VALUES (?, 'Chưa chốt')", (ngay,))
        may.sql("UPDATE bao_cao_ngay SET so_hoa_don = 0, luot_khach = 0, tam_tinh = 0, giam_gia = 0, phu_thu = 0, phi_decor = 0,"
                " hoan_tien = 0, coc_bi_giu = 0, trang_thai = 'Đã chốt', thoi_diem_chot = ?, nguoi_chot_id = 2"
                " WHERE ngay_kd = ?", (f"{ngay} 23:59:00", ngay))
    from app.bao_cao.dich_vu import lap_danh_sach_ban_chay
    from app.chung.ket_noi import giao_dich, mo_ket_noi
    conn = mo_ket_noi(may.duong_dan)
    with giao_dich(conn):
        kq = lap_danh_sach_ban_chay(conn, "2026-11-14")
    conn.close()
    assert kq["daLap"] and kq["kyTu"] == "2026-11-08" and kq["mon"] == []        # chưa món nào bán đủ 30 phần
    assert may.sql("SELECT so_ngay_chot FROM ds_ban_chay")[0]["so_ngay_chot"] == 7
