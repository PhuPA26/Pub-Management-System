"""P0 – Đăng nhập, token, OTP, dữ liệu cá nhân và truy cập dữ liệu của người khác.

Căn cứ: NFR-02, NFR-03, NFR-10, QT-NV-01, QT-NV-07, QT-KQ-01, QT-KQ-02, QT-KQ-07.
"""
from __future__ import annotations

import base64
import json

import pytest

from tests.api.tien_ich import (CHU_QUAN, MAI, MAT_KHAU_KHACH, NAM, QLC_B, SDT_MAU, TN_BAN, TN_TT, ban_da_tra, chup, dang_nhap, hd,
                                khach_moi, khong_doi, loi, mat_khau_mau, mot_gt, ok, pin_mau)


# =============================================================================================== đăng nhập nhân viên
@pytest.mark.parametrize("ten,mk", [("nv002", "sai-mat-khau1"), ("khong-co-ai", "sai-mat-khau1"), ("nv002", ""),
                                    ("' OR '1'='1", "x"), ("may-kho", None)],
                         ids=["sai-mat-khau", "khong-ton-tai", "mat-khau-rong", "chen-sql", "tai-khoan-may"])
def test_dang_nhap_sai(may_that, ten, mk):
    r = may_that.client.post("/api/auth/dang-nhap", json={"tenDangNhap": ten, "matKhau": mat_khau_mau() if mk is None else mk})
    loi(r, (401, 422))
    assert "token" not in r.json()


def test_sai_ten_va_sai_mat_khau_bao_giong_nhau(may_that):
    """Không để lộ tên đăng nhập nào có thật."""
    a, b = dang_nhap(may_that, "nv002", "sai12345"), dang_nhap(may_that, "nv999", "sai12345")
    assert (a.status_code, a.json()) == (b.status_code, b.json())


@pytest.mark.parametrize("than", [{}, {"tenDangNhap": "nv002"}, {"matKhau": "x"}, {"tenDangNhap": None, "matKhau": None},
                                  {"tenDangNhap": 1, "matKhau": 2}, {"tenDangNhap": "nv002", "matKhau": "x", "vaiTro": "CHU_QUAN"}, []],
                         ids=["rong", "thieu-mk", "thieu-ten", "null", "kieu-so", "truong-thua", "mang"])
def test_dang_nhap_than_sai_dang(may_that, than):
    r = loi(may_that.client.post("/api/auth/dang-nhap", json=than), 422, "KHONG_HOP_LE")
    assert r["chiTiet"]


def test_dang_nhap_khong_tra_bi_mat(may_that):
    r = dang_nhap(may_that, "nv002")
    ok(r)
    assert "pbkdf2" not in r.text and "matKhau" not in r.text and "maPin" not in r.text


def test_tai_khoan_bi_khoa_mat_hieu_luc_ngay(may_that):
    cu = ok(dang_nhap(may_that, "nv007"))["token"]
    cq = ok(dang_nhap(may_that, "nv001"))["token"]
    ok(may_that.post(cq, "/quan-tri/tai-khoan/7/khoa", {"lyDo": "Kiểm thử"}))
    loi(may_that.get(cu, "/auth/toi"), 401)
    loi(dang_nhap(may_that, "nv007"), 401)
    ok(may_that.post(cq, "/quan-tri/tai-khoan/7/mo-khoa"))
    ok(dang_nhap(may_that, "nv007"))


def test_nhan_vien_nghi_viec_khong_vao_duoc(may_that):
    """QT-NV-01: tài khoản khóa từ ngày nghỉ việc."""
    cu = ok(dang_nhap(may_that, "nv012"))["token"]
    cq = ok(dang_nhap(may_that, "nv001"))["token"]
    may_that.dat_gio("2026-11-15 08:00:00")
    ok(may_that.patch(cq, "/nhan-vien/ho-so/12", {"ngayNghiViec": "2026-11-15"}))
    loi(may_that.get(cu, "/auth/toi"), 401)
    loi(dang_nhap(may_that, "nv012"), 401)


def test_token_het_han(may_that, monkeypatch):
    monkeypatch.setenv("GIO_HET_HAN_TOKEN", "-1")
    het_han = ok(dang_nhap(may_that, "nv001"))["token"]
    monkeypatch.setenv("GIO_HET_HAN_TOKEN", "12")
    loi(may_that.get(het_han, "/auth/toi"), 401)


def test_sua_noi_dung_token_bi_phat_hien(may_that):
    """Đổi id tài khoản trong token phục vụ thành chủ quán, giữ chữ ký cũ."""
    noi_dung, ky = ok(dang_nhap(may_that, "nv007"))["token"].split(".")
    d = json.loads(base64.urlsafe_b64decode(noi_dung + "=" * (-len(noi_dung) % 4)))
    d["tk"] = 1
    gia = base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()
    for t in (f"{gia}.{ky}", f"{gia}.", gia, f"{noi_dung}.{ky[:-2]}AA"):
        loi(may_that.get(t, "/quan-tri/tai-khoan"), 401)


def test_token_khach_va_nhan_vien_khong_dung_lan(may_that):
    khach = khach_moi(may_that, "0911222333")["token"]
    nv = ok(dang_nhap(may_that, "nv001"))["token"]
    loi(may_that.get(khach, "/auth/toi"), 401)
    loi(may_that.get(khach, "/quan-tri/tai-khoan"), 401)
    loi(may_that.get(khach, "/khach-hang/1"), 401)
    loi(may_that.get(nv, "/app-khach/toi"), 401)
    loi(may_that.get(nv, "/app-khach/voucher"), 401)


@pytest.mark.parametrize("mk,hop_le", [("abcdef1", False), ("abcdefg1", True), ("12345678", False), ("abcdefgh", False), ("", False)],
                         ids=["7-ky-tu", "8-ky-tu", "chi-so", "chi-chu", "rong"])
def test_do_manh_mat_khau_nhan_vien(may_that, mk, hop_le):
    tk = ok(dang_nhap(may_that, "nv007"))["token"]
    r = may_that.post(tk, "/auth/doi-mat-khau", {"matKhauCu": mat_khau_mau(), "matKhauMoi": mk})
    if hop_le:
        ok(r)
        ok(dang_nhap(may_that, "nv007", mk))
    else:
        loi(r, 422)
        ok(dang_nhap(may_that, "nv007"))


def test_doi_mat_khau_sai_mat_khau_cu(may_that):
    tk = ok(dang_nhap(may_that, "nv007"))["token"]
    truoc = chup(may_that, "tai_khoan")
    loi(may_that.post(tk, "/auth/doi-mat-khau", {"matKhauCu": "sai-roi-1", "matKhauMoi": "matkhau2026"}), (401, 409, 422))
    khong_doi(may_that, truoc)


@pytest.mark.parametrize("pin,hop_le", [("123", False), ("1234", True), ("654321", True), ("1234567", False), ("12a4", False),
                                        ("١٢٣٤", False)], ids=["3", "4", "6", "7", "co-chu", "chu-so-a-rap"])
def test_do_dai_ma_pin(may_that, pin, hop_le):
    tk = ok(dang_nhap(may_that, "nv007"))["token"]
    r = may_that.post(tk, "/auth/doi-pin", {"matKhau": mat_khau_mau(), "maPinMoi": pin})
    assert r.status_code == (200 if hop_le else 422), r.text


def test_mat_khau_va_pin_luu_dang_bam(may_that):
    tk = ok(dang_nhap(may_that, "nv007"))["token"]
    ok(may_that.post(tk, "/auth/doi-pin", {"matKhau": mat_khau_mau(), "maPinMoi": "4826"}))
    d = may_that.sql("SELECT mat_khau_bam, ma_pin_bam FROM tai_khoan WHERE id = 7")[0]
    assert "4826" != d["ma_pin_bam"] and d["ma_pin_bam"].startswith("pbkdf2") and d["mat_khau_bam"].startswith("pbkdf2")


# ------------------------------------------------------------------------------------------------- máy dùng chung (QT-NV-07)
def _mo_may(may, ma="DEV-POS-01", ten="may-thu-ngan", **kw):
    return may.client.post("/api/auth/may", json={"may": ten, "maDinhDanh": ma, "matKhau": mat_khau_mau(), **kw})


def test_thiet_bi_cua_may_khac_khong_mo_duoc(may_that):
    """NFR-02: tài khoản máy chỉ đăng nhập trên thiết bị đã gắn. Máy bếp không mở được tài khoản thu ngân."""
    loi(_mo_may(may_that, "DEV-KDS-BEP"), (401, 403))


def test_thiet_bi_ngung_dung_thi_token_cu_het_hieu_luc(may_that):
    may = ok(_mo_may(may_that))["token"]
    cq = ok(dang_nhap(may_that, "nv001"))["token"]
    ok(may_that.patch(cq, "/quan-tri/thiet-bi/1", {"dangDung": False}))
    loi(may_that.get(may, "/auth/toi"), 401)
    loi(_mo_may(may_that), (401, 403))


def test_nhan_may_ghi_dung_nguoi_truc(may_that):
    """QT-NV-07: PIN của người này không nhận máy thay người kia; nhận xong thì thao tác theo người trực."""
    m = ok(_mo_may(may_that))["token"]
    ok(may_that.post(ok(dang_nhap(may_that, "nv005"))["token"], "/auth/doi-pin", {"matKhau": mat_khau_mau(), "maPinMoi": "7391"}))
    loi(may_that.post(m, "/auth/may/nhan-may", {"tenDangNhap": "nv005", "maPin": pin_mau()}), 401)
    r = ok(may_that.post(m, "/auth/may/nhan-may", {"tenDangNhap": "nv005", "maPin": "7391"}))
    assert r["nguoiThaoTac"]["id"] == 5
    loi(may_that.post(m, "/auth/mo-khoa", {"maPin": pin_mau()}), 401)
    may_that.dat_gio("2026-11-14 20:05:00")
    ok(may_that.post(m, "/auth/may/giao-may"))
    loi(may_that.post(m, "/ban/B05/xep", {"soKhach": 2}), 403)


# =============================================================================================== OTP và tài khoản khách
def _otp(may, sdt, muc_dich=None, **kw):
    return may.client.post("/api/app-khach/otp", json={"sdt": sdt, **({"mucDich": muc_dich} if muc_dich else {}), **kw})


def _dk(may, sdt, otp, mk=MAT_KHAU_KHACH, **kw):
    return may.client.post("/api/app-khach/dang-ky", json={"sdt": sdt, "maOtp": otp, "matKhau": mk, "hoTen": "Khách Thử",
                                                            "dongYDieuKhoan": True, **kw})


def _khac(otp: str) -> str:
    return "000000" if otp != "000000" else "111111"


def test_otp_het_han_sau_5_phut(may):
    otp = ok(_otp(may, "0911000111"))["maThu"]
    may.dat_gio("2026-11-14 20:06:00")
    loi(_dk(may, "0911000111", otp), 409)
    assert mot_gt(may, "SELECT count(*) FROM tai_khoan_khach WHERE sdt = '0911000111'") == 0


def test_otp_sai_5_lan_thi_ma_dung_cung_bi_khoa(may):
    otp = ok(_otp(may, "0911000111"))["maThu"]
    for _ in range(5):
        loi(_dk(may, "0911000111", _khac(otp)), 409)
    loi(_dk(may, "0911000111", otp), 409)


def test_otp_dung_mot_lan(may):
    ok(_dk(may, "0911000111", (otp := ok(_otp(may, "0911000111"))["maThu"])), 201)
    r = may.client.post("/api/app-khach/quen-mat-khau", json={"sdt": "0911000111", "maOtp": otp, "matKhauMoi": "matkhau99"})
    loi(r, 409)
    ok(may.client.post("/api/app-khach/dang-nhap", json={"sdt": "0911000111", "matKhau": MAT_KHAU_KHACH}))


def test_otp_dang_ky_khong_dung_de_doi_mat_khau(may):
    """Mã xin cho mục đích này không dùng được cho mục đích khác."""
    khach_moi(may, "0911000111")
    sai = ok(_otp(may, "0911000112"))["maThu"]
    loi(may.client.post("/api/app-khach/quen-mat-khau", json={"sdt": "0911000111", "maOtp": sai, "matKhauMoi": "matkhau99"}), 409)


def test_otp_gioi_han_so_lan_gui(may):
    for _ in range(3):
        ok(_otp(may, "0911000111"))
    loi(_otp(may, "0911000111"), 409)


def test_otp_khong_luu_ma_goc(may):
    otp = ok(_otp(may, "0911000111"))["maThu"]
    assert mot_gt(may, "SELECT ma_bam FROM ma_xac_nhan_sms ORDER BY id DESC LIMIT 1") != otp


def test_tat_hien_ma_otp_thi_phan_hoi_khong_co_ma(may, monkeypatch):
    monkeypatch.setenv("HIEN_MA_OTP", "0")
    r = _otp(may, "0911000111")
    ok(r)
    assert not r.json().get("maThu")


def test_mac_dinh_phan_hoi_khong_duoc_chua_ma_otp(may, monkeypatch):
    """Quyết định khi duyệt kế hoạch (câu 4): coi là bản chạy thật nên cấu hình mặc định không được trả OTP cho người gọi.

    Ai biết số điện thoại của khách cũng đặt lại được mật khẩu và chiếm tài khoản.
    """
    monkeypatch.delenv("HIEN_MA_OTP", raising=False)
    monkeypatch.setattr("app.chung.cau_hinh._doc_file_env", dict)
    khach_moi_otp = _otp(may, SDT_MAU, "Quên mật khẩu")
    ok(khach_moi_otp)
    assert not khach_moi_otp.json().get("maThu"), "API trả mã OTP trong phản hồi khi không cấu hình gì"


@pytest.mark.parametrize("mk", ["abcdef1", "12345678", "abcdefgh", ""], ids=["7-ky-tu", "chi-so", "chi-chu", "rong"])
def test_khach_mat_khau_yeu_bi_chan(may, mk):
    otp = ok(_otp(may, "0911000111"))["maThu"]
    loi(_dk(may, "0911000111", otp, mk), 422)
    assert mot_gt(may, "SELECT count(*) FROM tai_khoan_khach") == 1


@pytest.mark.parametrize("than", [{"dongYDieuKhoan": False}, {"hoTen": ""}, {"hoTen": "   "}, {"ngaySinh": "2026-11-15"}, {"ngaySinh": "31/12/1990"},
                                  {"ngaySinh": "1990-02-30"}],
                         ids=["khong-dong-y", "ten-rong", "ten-khoang-trang", "ngay-sinh-tuong-lai", "sai-dinh-dang", "ngay-khong-co"])
def test_dang_ky_input_sai(may, than):
    otp = ok(_otp(may, "0911000111"))["maThu"]
    loi(_dk(may, "0911000111", otp, **than), (409, 422))
    assert mot_gt(may, "SELECT count(*) FROM tai_khoan_khach") == 1


@pytest.mark.parametrize("sdt", ["", "abc", "12345", "09000000011111", "0900 000", "+1 555 000 1111"])
def test_sdt_sai_dinh_dang(may, sdt):
    loi(_otp(may, sdt), 422)


def test_dang_ky_trung_so_da_hoat_dong(may):
    """QT-KQ-01: số đã có tài khoản Hoạt động thì chặn, chuyển sang đăng nhập."""
    loi(_otp(may, SDT_MAU, "Đăng ký"), 409)


def test_khach_quen_mat_khau_doi_xong_token_cu_het_hieu_luc(may):
    cu = khach_moi(may, "0911000111")["token"]
    otp = ok(_otp(may, "0911000111", "Quên mật khẩu"))["maThu"]
    moi = ok(may.client.post("/api/app-khach/quen-mat-khau", json={"sdt": "0911000111", "maOtp": otp, "matKhauMoi": "matkhau99"}))
    loi(may.get(cu, "/app-khach/toi"), 401)
    ok(may.get(moi["token"], "/app-khach/toi"))
    loi(may.client.post("/api/app-khach/dang-nhap", json={"sdt": "0911000111", "matKhau": MAT_KHAU_KHACH}), 401)


def test_khach_bi_khoa_khong_vao_duoc(may):
    k = khach_moi(may, "0911000111")
    ok(may.post(CHU_QUAN, f"/khach-hang/{k['taiKhoan']['id']}/khoa", {"lyDo": "Kiểm thử"}))
    loi(may.get(k["token"], "/app-khach/toi"), 401)
    loi(may.client.post("/api/app-khach/dang-nhap", json={"sdt": "0911000111", "matKhau": MAT_KHAU_KHACH}), (401, 403, 409))


def test_xoa_tai_khoan_can_dung_mat_khau_va_huy_diem_voucher(may):
    """QT-KQ-01: xóa phải nhập lại mật khẩu; điểm, voucher hủy; hóa đơn giữ nhưng bỏ liên kết với số điện thoại."""
    k = khach_moi(may, "0911000111")
    kid = k["taiKhoan"]["id"]
    h = ban_da_tra(may, "B05", {8: 60}, {"sdt": "0911000111"})
    assert mot_gt(may, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = ?", (kid,)) > 100
    ok(may.post(k["token"], "/app-khach/doi-diem/1"), 201)
    for than in (None, {}, {"matKhau": "sai-mat-khau1"}):
        r = may.client.request("DELETE", "/api/app-khach/toi", headers=hd(k["token"]), json=than)
        loi(r, (401, 409, 422))
    assert mot_gt(may, "SELECT trang_thai FROM tai_khoan_khach WHERE id = ?", (kid,)) == "Hoạt động"
    r = may.client.request("DELETE", "/api/app-khach/toi", headers=hd(k["token"]), json={"matKhau": MAT_KHAU_KHACH})
    assert r.status_code == 204, r.text
    d = may.sql("SELECT sdt, ho_ten, ngay_sinh, mat_khau_bam, diem_hien_co FROM tai_khoan_khach WHERE id = ?", (kid,))[0]
    assert "0911000111" not in str(d) and d["diem_hien_co"] == 0 and d["ho_ten"] != "Khách Thử", d
    assert mot_gt(may, "SELECT count(*) FROM voucher WHERE tai_khoan_khach_id = ? AND trang_thai = 'Còn hiệu lực'", (kid,)) == 0
    assert mot_gt(may, "SELECT trang_thai FROM hoa_don WHERE id = ?", (h["id"],)) == "Đã thanh toán"
    loi(may.get(k["token"], "/app-khach/toi"), 401)
    ok(_otp(may, "0911000111"))                           # số được đăng ký lại


# =============================================================================================== dữ liệu của khách khác
def test_khach_khong_dung_duoc_du_lieu_khach_khac(may):
    a, b = khach_moi(may, "0911000111", "Khách A"), khach_moi(may, "0911000222", "Khách B")
    d = ok(may.post(a["token"], "/app-khach/dat-ban", {"gioHen": "2026-11-16 19:00:00", "soKhach": 4}), 201)
    truoc = chup(may, "dat_ban")
    loi(may.post(b["token"], f"/app-khach/dat-ban/{d['id']}/huy"), (403, 404))
    loi(may.client.post(f"/api/app-khach/dat-ban/{d['id']}/huy"), (401, 404, 409, 422))
    loi(may.client.post(f"/api/app-khach/dat-ban/{d['id']}/huy", json={"sdt": "0911000111", "maOtp": "123456"}), 409)
    khong_doi(may, truoc)
    assert ok(may.get(b["token"], "/app-khach/dat-ban")) == []
    assert [x["id"] for x in ok(may.get(a["token"], "/app-khach/dat-ban"))] == [d["id"]]
    assert "Khách A" not in may.get(b["token"], "/app-khach/thong-bao").text


def test_huy_dat_ban_bang_otp_cua_dat_ban_khac(may):
    """OTP hủy đặt bàn 1 không hủy được đặt bàn 2 của cùng số."""
    than = {"soKhach": 4, "tenKhach": "Anh Minh", "sdtKhach": "0987654321"}
    d1 = ok(may.client.post("/api/app-khach/dat-ban", json={**than, "gioHen": "2026-11-16 19:00:00"}), 201)
    d2 = ok(may.client.post("/api/app-khach/dat-ban", json={**than, "gioHen": "2026-11-17 19:00:00"}), 201)
    otp = ok(_otp(may, "0987654321", "Hủy đặt bàn", datBanId=d1["id"]))["maThu"]
    loi(may.client.post(f"/api/app-khach/dat-ban/{d2['id']}/huy", json={"sdt": "0987654321", "maOtp": otp}), 409)
    assert mot_gt(may, "SELECT trang_thai FROM dat_ban WHERE id = ?", (d2["id"],)) == "Chờ xác nhận"


def test_otp_huy_dat_ban_cua_so_khac_bi_tu_choi(may):
    d = ok(may.client.post("/api/app-khach/dat-ban", json={"gioHen": "2026-11-16 19:00:00", "soKhach": 4, "tenKhach": "Anh Minh",
                                                           "sdtKhach": "0987654321"}), 201)
    loi(_otp(may, "0911000999", "Hủy đặt bàn", datBanId=d["id"]), 404)


def test_tra_cuu_dat_ban_khong_lo_ten_va_so(may):
    ok(may.client.post("/api/app-khach/dat-ban", json={"gioHen": "2026-11-16 19:00:00", "soKhach": 4, "tenKhach": "Anh Minh",
                                                       "sdtKhach": "0987654321", "ghiChu": "Bàn yên tĩnh"}), 201)
    otp = ok(_otp(may, "0987654321", "Tra cứu đặt bàn"))["maThu"]
    r = may.client.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0987654321", "maOtp": otp})
    ok(r)
    assert len(r.json()) == 1 and "Anh Minh" not in r.text and "0987654321" not in r.text


def test_tra_cuu_dat_ban_sai_ma_5_lan_thi_khoa_ma(may):
    """Dò mã: mỗi lần sai phải được đếm dù yêu cầu bị từ chối, quá 5 lần thì mã đúng cũng không dùng được."""
    otp = ok(_otp(may, "0987654321", "Tra cứu đặt bàn"))["maThu"]
    sai = f"{(int(otp) + 1) % 10 ** 6:06d}"
    tra = lambda ma: may.client.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0987654321", "maOtp": ma})
    ok(tra(otp))
    for lan in range(1, 6):
        loi(tra(sai), 409)
        assert mot_gt(may, "SELECT so_lan_thu FROM ma_xac_nhan_sms ORDER BY id DESC LIMIT 1") == lan
    loi(tra(otp), 409)


@pytest.mark.parametrize("muc_dich", ["Đăng ký", "Hủy đặt bàn"])
def test_ma_muc_dich_khac_khong_tra_cuu_duoc(may, muc_dich):
    d = ok(may.client.post("/api/app-khach/dat-ban", json={"gioHen": "2026-11-16 19:00:00", "soKhach": 4, "tenKhach": "Anh Minh",
                                                           "sdtKhach": "0987654321"}), 201)
    otp = ok(_otp(may, "0987654321", muc_dich, **({"datBanId": d["id"]} if muc_dich == "Hủy đặt bàn" else {})))["maThu"]
    loi(may.client.post("/api/app-khach/dat-ban/tra-cuu", json={"sdt": "0987654321", "maOtp": otp}), 409)


# =============================================================================================== dữ liệu của nhân viên khác
def test_nguoi_ngoai_khong_xem_chi_tiet_phieu_doi_ca(may):
    """Danh sách đổi ca chỉ hiện phiếu của mình; chi tiết phiếu của hai người khác cũng không được xem."""
    p = ok(may.post("nv007", "/nhan-vien/doi-ca", {"phanCaXinId": 22, "nguoiNhanId": 9, "lyDo": "Khám bệnh riêng tư"}), 201)
    assert p["id"] not in [x["id"] for x in ok(may.get("nv012", "/nhan-vien/doi-ca"))["duLieu"]]
    ok(may.get("nv009", f"/nhan-vien/doi-ca/{p['id']}"))
    r = may.get("nv012", f"/nhan-vien/doi-ca/{p['id']}")
    loi(r, (403, 404))
    assert "riêng tư" not in r.text
    ok(may.get("nv007", f"/nhan-vien/doi-ca/{p['id']}"))         # người xin
    ok(may.get(QLC_B, f"/nhan-vien/doi-ca/{p['id']}"))           # quản lý ca xem mọi phiếu


@pytest.mark.parametrize("viec", ["dong-y", "tu-choi-nhan", "rut-lai", "duyet", "tu-choi"])
def test_nguoi_ngoai_khong_xu_ly_phieu_doi_ca(may, viec):
    p = ok(may.post("nv007", "/nhan-vien/doi-ca", {"phanCaXinId": 22, "nguoiNhanId": 9, "lyDo": "Việc riêng"}), 201)
    truoc = chup(may, "phieu_doi_ca", "phan_ca")
    loi(may.post("nv012", f"/nhan-vien/doi-ca/{p['id']}/{viec}", {"lyDo": "x"} if "tu-choi" in viec else None), 403)
    khong_doi(may, truoc)


def test_khong_doi_ca_thay_nguoi_khac(may):
    truoc = chup(may, "phieu_doi_ca")
    loi(may.post("nv010", "/nhan-vien/doi-ca", {"phanCaXinId": 22, "nguoiNhanId": 9, "lyDo": "x"}), (403, 404, 409))
    khong_doi(may, truoc)


def test_thong_bao_cua_nguoi_khac(may):
    ok(may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 4}))         # báo bàn mới cho Nam (nv007)
    tb = mot_gt(may, "SELECT id FROM thong_bao WHERE nhan_vien_id = 7 ORDER BY id DESC LIMIT 1")
    assert tb not in [x["id"] for x in ok(may.get("nv010", "/thong-bao"))["duLieu"]]
    loi(may.post("nv010", f"/thong-bao/{tb}/da-doc"), (403, 404))
    assert mot_gt(may, "SELECT da_doc FROM thong_bao WHERE id = ?", (tb,)) == 0
    ok(may.post("nv010", "/thong-bao/da-doc-het"))
    assert mot_gt(may, "SELECT da_doc FROM thong_bao WHERE id = ?", (tb,)) == 0
    ok(may.post("nv007", f"/thong-bao/{tb}/da-doc"))
    assert mot_gt(may, "SELECT da_doc FROM thong_bao WHERE id = ?", (tb,)) == 1


def test_phuc_vu_khu_khac_khong_thao_tac_order(may):
    """QT-BG-08: phục vụ khu sân không đụng được order tầng 1."""
    from tests.api.tien_ich import goi_mon, mo_ban
    o = mo_ban(may)
    dong = goi_mon(may, o, {8: 2})[8]
    truoc = chup(may, "dong_order", "don_goi_mon", "giu_ton", "huy_mon")
    for duong, than in ((f"/order/{o}/gui-mon", {"dong": [{"monId": 8, "soLuong": 1}]}), (f"/order/dong/{dong}/huy", {"soLuong": 1, "lyDo": "x"}),
                        (f"/order/dong/{dong}/da-phuc-vu", None), ("/ban/B05/yeu-cau-thanh-toan", None)):
        loi(may.post(MAI, duong, than), 403)
    khong_doi(may, truoc)


# =============================================================================================== CCCD, số điện thoại
def test_cccd_che_va_ghi_nhat_ky_khi_xem(may):
    from app.chung.ket_noi import mo_ket_noi
    conn = mo_ket_noi(may.duong_dan)
    conn.execute("UPDATE nhan_vien SET so_cccd = '001203004789' WHERE id = 7")
    conn.close()
    assert "001203004789" not in may.get(CHU_QUAN, "/nhan-vien/ho-so").text
    assert "001203004789" not in may.get(CHU_QUAN, "/nhan-vien/ho-so/7").text
    truoc = mot_gt(may, "SELECT count(*) FROM nhat_ky_thao_tac")
    assert ok(may.get(CHU_QUAN, "/nhan-vien/ho-so/7/cccd"))["soCccd"] == "001203004789"
    assert mot_gt(may, "SELECT count(*) FROM nhat_ky_thao_tac") == truoc + 1


SDT_KIN = "0988777666"


@pytest.fixture
def co_dat_phong(may):
    ok(may.post(QLC_B, "/dat-phong", {"kenh": "Điện thoại", "tenKhach": "Chị Hương", "sdtKhach": SDT_KIN, "soKhach": 10,
                                      "gioHen": "2026-11-15 19:00:00", "banId": 29, "goiDecorId": 1}), 201)
    return may


@pytest.mark.parametrize("token,duong", [
    (TN_BAN, "/dat-ban"), (TN_TT, "/dat-ban"), (TN_BAN, "/dat-ban?ngay=2026-11-15"), (TN_BAN, "/ban"), (NAM, "/ban/P03"),
    (TN_TT, "/coc/cho-thu"), (QLC_B, "/decor/lich"), (QLC_B, "/decor/lich?ngay=2026-11-15"), (QLC_B, "/khach-hang"), (QLC_B, "/hoan-coc")])
def test_nhan_vien_chi_thay_sdt_da_che(co_dat_phong, token, duong):
    """NFR-10: nhân viên chỉ thấy số điện thoại khách đã che một phần, trừ chủ quán và người xử lý đặt bàn đó."""
    r = co_dat_phong.get(token, duong)
    ok(r)
    assert SDT_KIN not in r.text and SDT_MAU not in r.text


def test_chi_tiet_dat_ban_che_sdt(co_dat_phong):
    did = mot_gt(co_dat_phong, "SELECT id FROM dat_ban WHERE sdt_khach = ?", (SDT_KIN,))
    for token in (TN_BAN, TN_TT):
        r = co_dat_phong.get(token, f"/dat-ban/{did}")
        ok(r)
        assert SDT_KIN not in r.text
    for token in (CHU_QUAN, QLC_B):                                 # quản lý ca xử lý phòng VIP nên gọi được cho khách
        assert SDT_KIN in co_dat_phong.get(token, f"/dat-ban/{did}").text


def test_thu_ngan_phu_trach_ban_thay_du_sdt_dat_ban_thuong(may):
    r = may.post(TN_BAN, "/dat-ban", {"kenh": "Zalo", "tenKhach": "Anh Tùng", "sdtKhach": "0912000111", "soKhach": 4,
                                      "gioHen": "2026-11-14 22:00:00", "banId": 10})
    did = ok(r, 201)["id"]
    assert "0912000111" in may.patch(TN_BAN, f"/dat-ban/{did}", {"soKhach": 3}).text
    assert "0912000111" not in may.get(TN_TT, f"/dat-ban/{did}").text and "0912000111" not in may.get(QLC_B, f"/dat-ban/{did}").text


def test_hoa_don_gan_khach_khong_lo_sdt(may):
    h = ban_da_tra(may, "B05", None, {"sdt": SDT_MAU})
    for token in (TN_TT, QLC_B):
        assert SDT_MAU not in may.get(token, f"/hoa-don/{h['id']}").text
        assert SDT_MAU not in may.get(token, "/hoa-don").text


# ------------------------------------------------------------------------------------------------- mã QR thành viên (QT-KQ-02)
def test_tra_cuu_bang_sdt_khong_tra_ma_qr_thanh_vien(may):
    """QT-KQ-02: muốn dùng voucher phải quét QR trên app của khách. Tra bằng số điện thoại mà trả luôn mã QR thì quét thành thừa."""
    r = ok(may.get(TN_TT, "/khach-hang/tra-cuu", params={"sdt": SDT_MAU}))
    assert "." not in str(r.get("maQr") or ""), f"thu ngân nhận được mã QR đã ký: {sorted(r)}"


def test_tao_nhanh_khong_tra_ma_qr_thanh_vien(may):
    r = ok(may.post(TN_TT, "/khach-hang/tao-nhanh", {"sdt": "0911000111"}), 201)
    assert "." not in str(r.get("maQr") or "")


def test_tra_cuu_khong_co_khach(may):
    # thiết kế 4.5 chỉ quy định 404 cho id trong đường dẫn; tra bằng tham số thì 404 hay 422 đều được, miễn báo rõ
    assert "Không tìm thấy" in loi(may.get(TN_TT, "/khach-hang/tra-cuu", params={"sdt": "0999999999"}), (404, 422))["message"]
    loi(may.get(TN_TT, "/khach-hang/tra-cuu", params={"maThanhVien": "TV-999999"}), (404, 422))
    loi(may.get(TN_TT, "/khach-hang/tra-cuu"), 422)


def test_bam_mat_khau_khong_lo_o_dau(may):
    khach_moi(may, "0911000111")
    for duong in ("/quan-tri/tai-khoan", "/quan-tri/tai-khoan/7", "/nhan-vien/ho-so", "/nhan-vien/ho-so/7", "/khach-hang", "/khach-hang/1",
                  "/quan-tri/tham-so/nhat-ky", "/auth/toi"):
        r = may.get(CHU_QUAN, duong)
        assert r.status_code == 200, (duong, r.text[:200])
        assert "pbkdf2" not in r.text and "matKhauBam" not in r.text, duong
