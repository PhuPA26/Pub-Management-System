"""Ca thử F1.5 Hóa đơn và thanh toán (thiết kế backend 19), kèm tách bàn (F1.1.4) và decor (F1.1.6–F1.1.8)."""
import io

from tests.api.tien_ich import nhan_dau_ca
from tests.conftest import CHU_QUAN, QLC_B

TN_BAN, TN_TT = "may-thu-ngan@TB01#nv005", "may-thu-ngan@TB09#nv006"
NAM, MAI = "may-phuc-vu@TB02#nv007", "may-phuc-vu@TB03#nv010"


def _order_b05(may):
    """Lẩu thái 2 × 280.000, gà rang muối 2 × 180.000, bia 10 × 18.000: tạm tính 1.100.000, món ăn 920.000."""
    o = may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 6}).json()["order"]["id"]
    r = may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": 7, "soLuong": 2}, {"monId": 4, "soLuong": 2},
                                                       {"monId": 8, "soLuong": 10}]})
    assert r.status_code == 200 and not r.json()["biChan"], r.text
    return o, {d["monId"]: d["id"] for d in r.json()["order"]["dong"]}


def _tra(may, h, khoan):
    return may.post(TN_TT, f"/hoa-don/{h['id']}/thanh-toan", {"phienBan": h["phienBan"], "khoan": khoan})


def test_thanh_toan_km11_tich_diem(may):
    o, _ = _order_b05(may)
    assert may.post(TN_BAN, f"/order/{o}/hoa-don").status_code == 403                     # vai phụ trách bàn
    r = may.post(TN_TT, f"/order/{o}/hoa-don", {"sdt": "0900000001"})
    assert r.status_code == 201, r.text
    h = r.json()[0]
    assert h["tamTinh"] == 1100000 and h["chuongTrinh"]["ma"] == "KM-11" and h["tienGiamUuDai"] == 46000
    assert h["tongPhaiTra"] == 1054000 and h["khach"]["cachGan"] == "SĐT"
    assert _tra(may, h, [{"ma": "TM", "soTien": 500000}]).status_code == 409               # chưa đủ tổng
    r = _tra(may, h, [{"ma": "TM", "soTien": 500000, "tienKhachDua": 500000},
                      {"ma": "CK", "soTien": 554000, "maGiaoDich": "FT2611140001"}])
    assert r.status_code == 200, r.text
    kq = r.json()
    assert kq["trangThai"] == "Đã thanh toán" and kq["diemCong"] == 105 and kq["orderDaDong"]
    assert may.get(TN_BAN, "/ban/B05").json()["trangThai"] == "Chờ dọn"
    assert may.sql("SELECT diem_hien_co FROM tai_khoan_khach WHERE id = 1")[0]["diem_hien_co"] == 63 + 105
    xuat = may.sql("SELECT nguyen_lieu_id, sum(so_luong) AS sl FROM giao_dich_kho WHERE dong_hoa_don_id IN"
                   " (SELECT id FROM dong_hoa_don WHERE hoa_don_id = ?) GROUP BY nguyen_lieu_id ORDER BY 1", (h["id"],))
    assert xuat == [{"nguyen_lieu_id": 1, "sl": -10.0}, {"nguyen_lieu_id": 3, "sl": -0.2}]
    assert may.sql("SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1")[0]["luong_dang_giu"] == 0
    assert _tra(may, h, [{"ma": "TM", "soTien": 1054000}]).status_code == 409             # đã thanh toán


def test_voucher_qr_va_tach_hoa_don(may):
    o, dong = _order_b05(may)
    # voucher 50.000 lợi hơn KM-11 46.000 – chỉ khi quét QR thành viên
    assert may.post(TN_TT, f"/order/{o}/hoa-don", {"sdt": "0900000001", "voucherId": 1}).status_code == 409
    assert may.post(TN_TT, f"/order/{o}/hoa-don", {"maThanhVien": "TV-000001", "voucherId": 1}).status_code == 409      # gõ tay
    from tests.api.tien_ich import qr_khach
    h = may.post(TN_TT, f"/order/{o}/hoa-don", {"maThanhVien": qr_khach(may), "voucherId": 1}).json()[0]
    assert h["loaiUuDai"] == "Voucher" and h["tienGiamUuDai"] == 50000 and h["tongPhaiTra"] == 1050000
    assert may.sql("SELECT trang_thai FROM voucher WHERE id = 1")[0]["trang_thai"] == "Đang dùng"
    # tách hai hóa đơn: voucher trả về ví
    r = may.post(TN_TT, f"/order/{o}/hoa-don", {"tach": [
        [{"dongOrderId": dong[7], "soLuong": 2}, {"dongOrderId": dong[8], "soLuong": 5}],
        [{"dongOrderId": dong[4], "soLuong": 2}, {"dongOrderId": dong[8], "soLuong": 5}]]})
    assert r.status_code == 201, r.text
    h1, h2 = r.json()
    assert may.sql("SELECT trang_thai FROM voucher WHERE id = 1")[0]["trang_thai"] == "Còn hiệu lực"
    assert (h1["tienGiamUuDai"], h2["tienGiamUuDai"]) == (28000, 18000) and h1["tongPhaiTra"] == 622000
    assert _tra(may, h1, [{"ma": "THE", "soTien": 622000, "maGiaoDich": "POS1"}]).json()["orderDaDong"] is False
    r = _tra(may, h2, [{"ma": "TM", "soTien": 432000, "tienKhachDua": 500000}]).json()
    assert r["khoan"][0]["tienThua"] == 68000 and r["orderDaDong"] is True


def test_giam_gia_ngoai_chuong_trinh_va_hoan_tien(may):
    o, dong = _order_b05(may)
    r = may.post(TN_TT, f"/order/{o}/de-nghi-giam-gia", {"loaiGiam": "%", "mucGiam": 10, "nhomLyDo": "Phục vụ chậm",
                                                         "lyDoChiTiet": "Lẩu ra trễ 25 phút"})
    assert r.status_code == 201 and r.json()["soTienGiam"] == 110000 and r.json()["capDuyet"] == "Quản lý ca"
    g = r.json()
    assert may.post(TN_TT, f"/giam-gia/{g['id']}/duyet").status_code == 403
    assert may.post(QLC_B, f"/giam-gia/{g['id']}/duyet").json()["trangThai"] == "Đã duyệt"
    h = may.post(TN_TT, f"/order/{o}/hoa-don").json()[0]
    assert h["tienGiamUuDai"] == 46000 and h["tienGiamNgoaiCt"] == 110000 and h["tongPhaiTra"] == 944000
    h = _tra(may, h, [{"ma": "CK", "soTien": 944000, "maGiaoDich": "FT1"}]).json()
    # hoàn 1 chai bia chưa phục vụ: hoàn nhập kho 1 chai
    bia = next(d for d in h["dong"] if d["dongOrderId"] == dong[8])
    r = may.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 2, "lyDo": "Bia ra thừa 1 chai",
                                                         "dong": [{"dongHoaDonId": bia["id"], "soLuong": 1}]})
    assert r.status_code == 201, r.text
    p = r.json()
    # dòng bia gánh 18.000 của 110.000 giảm ngoài chương trình: khách đã trả 162.000 cho 10 chai, 16.200 làm tròn (QT-HD-04)
    assert p["soTienHoan"] == 16000 and p["dong"][0]["hoanNhapKho"] and p["capDuyet"] == "Quản lý ca"
    ton = may.sql("SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")[0]["ton_so_sach"]
    assert may.post(QLC_B, f"/hoan-tien/{p['id']}/duyet").status_code == 200
    assert may.post(TN_TT, f"/hoan-tien/{p['id']}/chi").status_code == 409                # chuyển khoản chưa có mã giao dịch
    r = may.post(TN_TT, f"/hoan-tien/{p['id']}/chi", {"maGiaoDich": "FT-HOAN-1"}).json()
    assert (r["trangThai"], r["maGiaoDich"]) == ("Đã duyệt", "FT-HOAN-1")
    assert may.sql("SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")[0]["ton_so_sach"] == ton + 1
    assert may.sql("SELECT loai, so_luong FROM giao_dich_kho ORDER BY id DESC LIMIT 1")[0] == {"loai": "Hoàn nhập", "so_luong": 1.0}


def test_tach_ban(may):
    o, dong = _order_b05(may)
    r = may.post(TN_BAN, "/ban/B05/tach", {"banDich": "B08", "soKhach": 2, "dong": [{"dongOrderId": dong[8], "soLuong": 4}]})
    assert r.status_code == 200, r.text
    moi = r.json()["banDich"]["order"]["id"]
    d_moi = may.get(NAM, f"/order/{moi}").json()["dong"]
    assert len(d_moi) == 1 and d_moi[0]["soLuongGoi"] == 4 and d_moi[0]["tachTuDongId"] == dong[8]
    assert may.sql("SELECT luong_giu FROM giu_ton WHERE dong_order_id = ?", (dong[8],))[0]["luong_giu"] == 6
    assert may.sql("SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1")[0]["luong_dang_giu"] == 10
    assert may.post(TN_BAN, "/ban/B08/tach", {"banDich": "B09", "soKhach": 1,
                                             "dong": [{"dongOrderId": d_moi[0]["id"], "soLuong": 4}]}).status_code == 409


def test_coc_decor_va_viec_decor(may):
    d = may.post(QLC_B, "/dat-phong", {"kenh": "Điện thoại", "tenKhach": "Chị Hương", "sdtKhach": "0988777666",
                                       "soKhach": 10, "gioHen": "2026-11-15 19:00:00", "banId": 29, "goiDecorId": 1,
                                       "chuTheHien": "MỪNG THĂNG CHỨC", "mauChuDao": "hồng",
                                       "phuKien": [{"phuKienDecorId": 1, "soLuong": 1}]}).json()
    y = d["yeuCauDecor"]
    assert (y["phiDecor"], y["tienCoc"], y["gioBatDauChuanBi"]) == (400000, 200000, "2026-11-15 17:30:00")
    assert [c["soPhieu"] for c in may.get(TN_TT, "/coc/cho-thu").json()] == [y["soPhieu"]]
    r = may.post(TN_TT, f"/yeu-cau-decor/{y['id']}/thu-coc", {"phuongThucTtId": 1})
    assert r.status_code == 201, r.text
    assert r.json()["trangThai"] == "Đã xác nhận" and r.json()["phieuThuCoc"]["soTien"] == 200000
    v = next(x for x in may.get(QLC_B, "/decor/lich", params={"ngay": "2026-11-15"}).json()
             if x["yeuCauDecor"]["id"] == y["id"])
    assert [h["noiDung"] for h in v["hangMuc"]] == ["Khăn trải bàn, nến bàn", "Bóng bay hồng theo bàn",
                                                    "Phụ kiện: Bóng số cỡ lớn × 1"]
    assert may.put(QLC_B, f"/decor/viec/{v['id']}/phan-cong", {"nhanVienIds": [6]}).status_code == 409   # không phải phục vụ
    may.put(QLC_B, f"/decor/viec/{v['id']}/phan-cong", {"nhanVienIds": [7]})
    assert may.post(MAI, f"/decor/viec/{v['id']}/bat-dau").status_code == 403
    r = may.post(NAM, f"/decor/viec/{v['id']}/bat-dau")
    assert r.status_code == 200 and r.json()["phieuXuat"]["trangThai"] == "Chờ xác nhận"
    for h in r.json()["hangMuc"]:
        may.post(NAM, f"/decor/hang-muc/{h['id']}")
    assert may.post(NAM, f"/decor/viec/{v['id']}/bao-xong").status_code == 409            # chưa có ảnh
    r = may.client.post(f"/api/decor/viec/{v['id']}/anh", headers={"Authorization": f"Bearer {NAM}"},
                        files={"tep": ("phong.jpg", io.BytesIO(b"\xff\xd8\xff" + b"0" * 100), "image/jpeg")})
    assert r.status_code == 200 and len(r.json()["anh"]) == 1
    assert may.post(NAM, f"/decor/viec/{v['id']}/bao-xong").status_code == 200
    r = may.post(QLC_B, f"/decor/viec/{v['id']}/hoan-tat")
    assert r.status_code == 200 and r.json()["yeuCauDecor"]["trangThai"] == "Hoàn tất"
    # khách đến: hóa đơn có phí decor 400.000 và trừ cọc 200.000; phụ thu phòng riêng 10% chỉ trên tiền món
    may.dat_gio("2026-11-15 19:05:00")
    may.vao_ca("2026-11-15")
    r = may.post(QLC_B, "/ban/P03/xep", {"soKhach": 10, "nhanDatTruoc": True})
    assert r.status_code == 200, r.text
    o = r.json()["order"]["id"]
    may.post(QLC_B, f"/order/{o}/gui-mon", {"dong": [{"monId": 31, "soLuong": 2}]})
    h = may.post(TN_TT, f"/order/{o}/hoa-don").json()[0]
    assert (h["tamTinh"], h["phuThuPhongRieng"], h["phiDecor"], h["truCoc"]) == (260000, 26000, 400000, 200000)
    assert h["tongPhaiTra"] == 260000 + 26000 + 400000 - 200000
    r = _tra(may, h, [{"ma": "TM", "soTien": h["tongPhaiTra"]}])
    assert r.status_code == 200, r.text
    assert may.sql("SELECT trang_thai FROM phieu_thu_coc WHERE yeu_cau_decor_id = ?", (y["id"],))[0]["trang_thai"] \
        == "Đã trừ vào hóa đơn"


def test_chot_ca(may):
    may.dat_gio("2026-11-15 17:00:00")                    # ca B 15/11: Hoa thanh toán, Mai và Nam phục vụ
    may.vao_ca("2026-11-15")
    o = may.post(QLC_B, "/ban/B01/xep", {"soKhach": 2}).status_code
    assert o == 403                                      # bàn thường: thu ngân phụ trách bàn ca B 15/11 (Hằng)
    o = may.post(TN_BAN, "/ban/B01/xep", {"soKhach": 2}).json()["order"]["id"]
    may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": 8, "soLuong": 2}]})
    h = may.post(TN_TT, f"/order/{o}/hoa-don").json()[0]
    nhan_dau_ca(may)
    truoc = may.get(TN_TT, "/chot-ca/xem-truoc").json()   # dữ liệu mẫu có hóa đơn tối 15/11
    tm0 = next(d for d in truoc["dong"] if d["ma"] == "TM")["soHeThong"]
    _tra(may, h, [{"ma": "TM", "soTien": 36000, "tienKhachDua": 50000}])
    xt = may.get(TN_TT, "/chot-ca/xem-truoc").json()
    tm = next(d for d in xt["dong"] if d["ma"] == "TM")["soHeThong"]
    assert xt["soHoaDon"] == truoc["soHoaDon"] + 1 and tm == tm0 + 36000
    dem = {d["ma"]: d["soHeThong"] for d in xt["dong"]}
    assert may.post(TN_TT, "/chot-ca", {"soThucTe": {**dem, "TM": tm - 20000}}).status_code == 409
    r = may.post(TN_TT, "/chot-ca", {"soThucTe": {**dem, "TM": tm - 20000}, "lyDoChenhLech": "Thối nhầm"})
    assert r.status_code == 201, r.text
    c = r.json()
    assert c["chenhLech"] == -20000 and c["trangThai"] == "Chờ nhận" and not c["daBaoChuQuan"]
    r = may.post(QLC_B, f"/chot-ca/{c['id']}/tra-lai", {"lyDo": "Đếm lại két"})
    assert r.status_code == 200, r.text
    assert r.json()["trangThai"] == "Trả lại"
    r = may.put(TN_TT, f"/chot-ca/{c['id']}", {"soThucTe": dem})
    assert r.status_code == 200, r.text
    assert r.json()["trangThai"] == "Chờ nhận" and r.json()["chenhLech"] == 0
    assert may.post(QLC_B, f"/chot-ca/{c['id']}/nhan").json()["trangThai"] == "Đã nhận"
