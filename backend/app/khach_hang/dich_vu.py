"""F1.8 Khách hàng thân thiết (QT-KQ-01…09): tài khoản khách và OTP, điểm, hạng, voucher, đặt bàn online, gọi món QR,
hồ sơ khách, chính sách điểm, mẫu voucher, đợt phát, báo cáo.

Token khách tách riêng với token nhân viên (loại `kh`). Chưa có cổng SMS: mã OTP băm lưu ở ma_xac_nhan_sms; khi
HIEN_MA_OTP=1 thì trả mã trong phản hồi để demo.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
from app.ban.chung import tham_so
from app.chung import cau_hinh, dong_ho, mat_khau, nhat_ky, so_chung_tu, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import mau_like, nguoi as kieu_nguoi
from app.chung.loi import LoiApi, chua_dang_nhap, khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, tao_token


# --------------------------------------------------------------------------- tiện ích
def chuan_sdt(sdt: str) -> str:
    s = "".join(c for c in (sdt or "") if c.isdigit())
    if s.startswith("84") and len(s) == 11:
        s = "0" + s[2:]
    if not (len(s) == 10 and s.startswith("0")):
        raise khong_hop_le("Số điện thoại gồm 10 chữ số, bắt đầu bằng 0", [{"truong": "sdt", "message": "Không hợp lệ"}])
    return s


def _ma_thanh_vien(conn) -> str:
    so = gia_tri(conn, "SELECT max(CAST(substr(ma_thanh_vien, 4) AS INTEGER)) FROM tai_khoan_khach WHERE ma_thanh_vien LIKE 'TV-%'")
    return f"TV-{(so or 0) + 1:06d}"


def ma_qr_thanh_vien(k: dict) -> str:
    """Nội dung mã QR thành viên: mã thành viên kèm chữ ký của máy chủ, không suy ra được từ số thứ tự (QT-KQ-02)."""
    from app.chung import cau_hinh as ch
    ky = hmac.new(ch.lay().bi_mat_token.encode(), f"qr:{k['id']}:{k['ma_thanh_vien']}".encode(), hashlib.sha256).hexdigest()
    return f"{k['ma_thanh_vien']}.{ky[:16].upper()}"


def _hang_thap_nhat(conn) -> int:
    return gia_tri(conn, "SELECT id FROM hang_thanh_vien ORDER BY thu_tu LIMIT 1")


def gui_thong_bao_khach(conn, khach_id: int, loai: str, noi_dung: str, bang: str | None = None, ban_ghi: int | None = None) -> None:
    conn.execute("INSERT INTO thong_bao (tai_khoan_khach_id, loai, noi_dung, bang_lien_quan, ban_ghi_lien_quan_id, thoi_diem)"
                 " VALUES (?, ?, ?, ?, ?, ?)", (khach_id, loai, noi_dung, bang, ban_ghi, dong_ho.bay_gio(conn)))


def chinh_sach_hien_hanh(conn, ngay_kd: str | None = None) -> dict | None:
    """Chính sách điểm áp dụng cho một ngày kinh doanh, mặc định là ngày đang mở."""
    return mot(conn, "SELECT * FROM chinh_sach_diem WHERE trang_thai = 'Đã ban hành' AND hieu_luc_tu <= ?"
                     " ORDER BY hieu_luc_tu DESC LIMIT 1", (ngay_kd or dong_ho.ngay_kd(conn),))


def chi_tieu_12_thang(conn, khach_id: int, den: str | None = None) -> int:
    """QT-KQ-04: Σ (tổng phải trả − phí decor + trừ cọc) trong 12 tháng − tiền hoàn đã duyệt của các hóa đơn đó."""
    den = den or dong_ho.bay_gio(conn)
    tu = dong_ho.cong_phut(den, -365 * 24 * 60)
    tieu = gia_tri(conn, "SELECT coalesce(sum(tong_phai_tra - phi_decor + tru_coc), 0) FROM v_hoa_don WHERE tai_khoan_khach_id = ?"
                         " AND trang_thai = 'Đã thanh toán' AND thoi_diem_thanh_toan BETWEEN ? AND ?", (khach_id, tu, den))
    hoan = gia_tri(conn, "SELECT coalesce(sum(p.so_tien_hoan), 0) FROM phieu_hoan_tien p JOIN hoa_don h ON h.id = p.hoa_don_id"
                         " WHERE h.tai_khoan_khach_id = ? AND p.trang_thai = 'Đã duyệt' AND h.thoi_diem_thanh_toan BETWEEN ? AND ?",
                   (khach_id, tu, den))
    return max(0, tieu - hoan)


def _ma_voucher(conn, ngay: str) -> str:
    goc = f"VC-{ngay.replace('-', '')}-"
    so = [int(r["m"][len(goc):]) for r in nhieu(conn, "SELECT ma_voucher AS m FROM voucher WHERE ma_voucher LIKE ?", (goc + "%",))
          if r["m"][len(goc):].isdigit()]
    return f"{goc}{(max(so) if so else 0) + 1:04d}"


def _phat_voucher(conn, khach_id: int, mau: dict, han_dung: str | None = None) -> int:
    bay_gio = dong_ho.bay_gio(conn)
    ngay = bay_gio[:10]
    han = han_dung or dong_ho.cong_phut(f"{ngay} 00:00:00", mau["so_ngay_hieu_luc"] * 24 * 60)[:10]
    return them(conn, "voucher", {
        "ma_voucher": _ma_voucher(conn, ngay),
        "tai_khoan_khach_id": khach_id, "mau_voucher_id": mau["id"], "loai_giam": mau["loai_giam"], "muc_giam": mau["muc_giam"],
        "giam_toi_da": mau["giam_toi_da"], "hoa_don_toi_thieu": mau["hoa_don_toi_thieu"], "pham_vi": mau["pham_vi"],
        "nhom_mon_id": mau["nhom_mon_id"], "nguon": mau["nguon"], "ngay_phat": ngay, "han_dung": han})


# --------------------------------------------------------------------------- F1.8.1 đăng ký, đăng nhập, OTP
def gui_otp(conn, sdt: str, muc_dich: str, dat_ban_id: int | None = None) -> dict:
    sdt = chuan_sdt(sdt)
    k = mot(conn, "SELECT * FROM tai_khoan_khach WHERE sdt = ?", (sdt,))
    if muc_dich == "Đăng ký" and k and k["trang_thai"] == "Hoạt động":
        raise xung_dot("Số điện thoại đã có tài khoản; đăng nhập hoặc lấy lại mật khẩu")
    if muc_dich == "Quên mật khẩu" and (k is None or k["trang_thai"] != "Hoạt động"):
        raise khong_tim_thay("tài khoản đang hoạt động với số điện thoại này")
    if muc_dich == "Hủy đặt bàn":
        d = mot(conn, "SELECT * FROM dat_ban WHERE id = ?", (dat_ban_id,))
        if d is None or d["sdt_khach"] != sdt:
            raise khong_tim_thay("đặt bàn của số điện thoại này")
    ma = f"{secrets.randbelow(10 ** 6):06d}"
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        if gia_tri(conn, "SELECT count(*) FROM ma_xac_nhan_sms WHERE sdt = ? AND thoi_diem_gui > ?",
                   (sdt, dong_ho.cong_phut(bay_gio, -10))) >= 3:
            raise vi_pham("NFR-02", "Đã gửi quá 3 mã trong 10 phút, thử lại sau")
        them(conn, "ma_xac_nhan_sms", {"sdt": sdt, "muc_dich": muc_dich, "dat_ban_id": dat_ban_id,
                                       "ma_bam": mat_khau.bam(ma, mat_khau.SO_VONG_OTP), "thoi_diem_gui": bay_gio,
                                       "het_han": dong_ho.cong_phut(bay_gio, 5)})
    kq = {"daGui": True, "hetHanSauPhut": 5}
    if cau_hinh.lay().hien_ma_otp:
        kq["maThu"] = ma
    return kq


def _doi_chieu_otp(conn, sdt: str, muc_dich: str, ma: str, dat_ban_id: int | None = None) -> int:
    """Kiểm mã gửi gần nhất. Gọi ngoài giao dịch của nghiệp vụ: lần nhập sai phải được lưu lại dù yêu cầu bị từ chối."""
    with giao_dich(conn):
        r = mot(conn, "SELECT * FROM ma_xac_nhan_sms WHERE sdt = ? AND muc_dich = ? AND dat_ban_id IS ? AND da_dung_luc IS NULL"
                      " AND het_han > ? ORDER BY id DESC LIMIT 1", (sdt, muc_dich, dat_ban_id, dong_ho.bay_gio(conn)))
        con_luot = r is not None and r["so_lan_thu"] < 5
        dung = con_luot and mat_khau.kiem(r["ma_bam"], ma)
        if con_luot and not dung:
            conn.execute("UPDATE ma_xac_nhan_sms SET so_lan_thu = so_lan_thu + 1 WHERE id = ?", (r["id"],))
    if r is None:
        raise vi_pham("QT-KQ-01", "Mã xác nhận hết hạn hoặc đã dùng; gửi mã mới")
    if not con_luot:
        raise vi_pham("QT-KQ-01", "Đã nhập sai mã quá 5 lần; gửi mã mới")
    if not dung:
        raise vi_pham("QT-KQ-01", "Mã xác nhận không đúng")
    return r["id"]


def _dung_otp(conn, otp_id: int) -> None:
    """Gọi trong giao dịch của nghiệp vụ: mã dùng một lần, nghiệp vụ lỗi thì mã còn dùng được."""
    if conn.execute("UPDATE ma_xac_nhan_sms SET da_dung_luc = ? WHERE id = ? AND da_dung_luc IS NULL",
                    (dong_ho.bay_gio(conn), otp_id)).rowcount != 1:
        raise vi_pham("QT-KQ-01", "Mã xác nhận đã dùng; gửi mã mới")


def dang_ky(conn, d: dict) -> tuple[str, int]:
    sdt = chuan_sdt(d["sdt"])
    if not d.get("dong_y_dieu_khoan"):
        raise khong_hop_le("Cần đồng ý điều khoản (NFR-10)")
    loi = mat_khau.kiem_tra_do_manh(d["mat_khau"])
    if loi:
        raise khong_hop_le(loi, [{"truong": "matKhau", "message": loi}])
    if d.get("ngay_sinh") and d["ngay_sinh"] > dong_ho.bay_gio(conn)[:10]:
        raise khong_hop_le("Ngày sinh ở tương lai", [{"truong": "ngaySinh", "message": "Ngày sinh ở tương lai"}])
    otp_id = _doi_chieu_otp(conn, sdt, "Đăng ký", d["ma_otp"])
    with giao_dich(conn):
        _dung_otp(conn, otp_id)
        bay_gio = dong_ho.bay_gio(conn)
        bam = mat_khau.bam(d["mat_khau"])
        k = mot(conn, "SELECT * FROM tai_khoan_khach WHERE sdt = ?", (sdt,))
        if k and k["trang_thai"] == "Chưa kích hoạt":       # thu ngân tạo nhanh: kích hoạt, giữ điểm đã tích
            conn.execute("UPDATE tai_khoan_khach SET ho_ten = ?, ngay_sinh = ?, mat_khau_bam = ?, dong_y_dieu_khoan_luc = ?,"
                         " trang_thai = 'Hoạt động' WHERE id = ?", (d["ho_ten"], d.get("ngay_sinh"), bam, bay_gio, k["id"]))
            kid = k["id"]
        elif k:
            raise xung_dot(f"Số điện thoại thuộc tài khoản {k['trang_thai'].lower()}")
        else:
            kid = them(conn, "tai_khoan_khach", {
                "ma_thanh_vien": _ma_thanh_vien(conn), "sdt": sdt, "ho_ten": d["ho_ten"], "ngay_sinh": d.get("ngay_sinh"),
                "mat_khau_bam": bam, "dong_y_dieu_khoan_luc": bay_gio, "kenh_tao": "Tự đăng ký", "ngay_dang_ky": bay_gio,
                "trang_thai": "Hoạt động", "hang_thanh_vien_id": _hang_thap_nhat(conn)})
        nhat_ky.ghi(conn, None, "tai_khoan_khach", kid, "Đăng ký")
    return tao_token("kh", kid, bam), kid


def dang_nhap(conn, sdt: str, mk: str) -> tuple[str, int]:
    k = mot(conn, "SELECT * FROM tai_khoan_khach WHERE sdt = ?", (chuan_sdt(sdt),))
    if k is None or not mat_khau.kiem(k["mat_khau_bam"], mk):
        raise chua_dang_nhap("Sai số điện thoại hoặc mật khẩu")
    if k["trang_thai"] != "Hoạt động":
        raise chua_dang_nhap(f"Tài khoản {k['trang_thai'].lower()}. Liên hệ quán để được hỗ trợ")
    return tao_token("kh", k["id"], k["mat_khau_bam"]), k["id"]


def dat_lai_mat_khau(conn, sdt: str, ma_otp: str, mk_moi: str) -> tuple[str, int]:
    sdt = chuan_sdt(sdt)
    loi = mat_khau.kiem_tra_do_manh(mk_moi)
    if loi:
        raise khong_hop_le(loi)
    otp_id = _doi_chieu_otp(conn, sdt, "Quên mật khẩu", ma_otp)
    with giao_dich(conn):
        k = mot(conn, "SELECT * FROM tai_khoan_khach WHERE sdt = ? AND trang_thai = 'Hoạt động'", (sdt,))
        if k is None:
            raise khong_tim_thay("tài khoản đang hoạt động với số điện thoại này")
        _dung_otp(conn, otp_id)
        bam = mat_khau.bam(mk_moi)
        conn.execute("UPDATE tai_khoan_khach SET mat_khau_bam = ? WHERE id = ?", (bam, k["id"]))
    return tao_token("kh", k["id"], bam), k["id"]


def xoa_tai_khoan(conn, khach_id: int, mk: str | None) -> None:
    """QT-KQ-01, NFR-10: xóa thông tin cá nhân, hủy điểm còn lại; giữ hóa đơn cũ để báo cáo."""
    with giao_dich(conn):
        k = mot(conn, "SELECT * FROM tai_khoan_khach WHERE id = ?", (khach_id,))
        if not mk or not mat_khau.kiem(k["mat_khau_bam"], mk):
            raise khong_hop_le("Mật khẩu không đúng" if mk else "Nhập mật khẩu để xác nhận xóa tài khoản",
                               [{"truong": "matKhau", "message": "Không đúng" if mk else "Thiếu"}])
        if gia_tri(conn, "SELECT 1 FROM hoa_don WHERE tai_khoan_khach_id = ? AND trang_thai = 'Tạm'", (khach_id,)):
            raise vi_pham("QT-KQ-01", "Bạn còn hóa đơn đang chờ thanh toán; thanh toán xong rồi xóa tài khoản")
        bay_gio = dong_ho.bay_gio(conn)
        if k["diem_hien_co"] > 0:
            them(conn, "giao_dich_diem", {"tai_khoan_khach_id": khach_id, "thoi_diem": bay_gio, "loai": "Hủy do xóa tài khoản",
                                          "so_diem": -k["diem_hien_co"]})
            conn.execute("UPDATE giao_dich_diem SET diem_con_lai = 0 WHERE tai_khoan_khach_id = ? AND loai = 'Tích'", (khach_id,))
        conn.execute("UPDATE voucher SET trang_thai = 'Hết hạn' WHERE tai_khoan_khach_id = ? AND trang_thai = 'Còn hiệu lực'",
                     (khach_id,))
        conn.execute("UPDATE tai_khoan_khach SET sdt = NULL, ho_ten = NULL, ngay_sinh = NULL, mat_khau_bam = NULL,"
                     " trang_thai = 'Đã xóa', thoi_diem_xoa = ? WHERE id = ?", (bay_gio, khach_id))
        nhat_ky.ghi(conn, None, "tai_khoan_khach", khach_id, "Xóa tài khoản")


def tao_nhanh(conn, ng: NguoiGoi, sdt: str) -> int:
    """F1.5.1: thu ngân tạo nhanh tài khoản Chưa kích hoạt để khách tích điểm ngay (QT-KQ-01)."""
    sdt = chuan_sdt(sdt)
    with giao_dich(conn):
        k = mot(conn, "SELECT id, trang_thai FROM tai_khoan_khach WHERE sdt = ?", (sdt,))
        if k:
            raise xung_dot(f"Số điện thoại đã có tài khoản ({k['trang_thai']})")
        kid = them(conn, "tai_khoan_khach", {"ma_thanh_vien": _ma_thanh_vien(conn), "sdt": sdt, "kenh_tao": "Thu ngân tạo nhanh",
                                             "nguoi_tao_id": ng.nhan_vien_id, "ngay_dang_ky": dong_ho.bay_gio(conn),
                                             "trang_thai": "Chưa kích hoạt", "hang_thanh_vien_id": _hang_thap_nhat(conn)})
        nhat_ky.ghi(conn, ng, "tai_khoan_khach", kid, "Tạo nhanh", moi={"sdt": sdt[:3] + "•••" + sdt[-3:]})
    return kid


# --------------------------------------------------------------------------- F1.8.2 tài khoản của tôi, F1.8.6 hồ sơ khách
def ho_so(conn, khach_id: int, day_du: bool = True, kem_ma_qr: bool = False) -> dict:
    """kem_ma_qr chỉ bật cho app của chính khách: nhân viên có mã đã ký thì dùng được voucher mà không cần khách (QT-KQ-02)."""
    k = mot(conn, "SELECT k.*, h.ten AS hang, h.thu_tu, h.la_khach_quen FROM tai_khoan_khach k JOIN hang_thanh_vien h"
                  " ON h.id = k.hang_thanh_vien_id WHERE k.id = ?", (khach_id,))
    if k is None:
        raise khong_tim_thay("tài khoản khách")
    cs = chinh_sach_hien_hanh(conn)
    chi_tieu = chi_tieu_12_thang(conn, khach_id)
    hang_sau = mot(conn, "SELECT h.ten, n.chi_tieu_toi_thieu FROM nguong_hang n JOIN hang_thanh_vien h ON h.id = n.hang_thanh_vien_id"
                         " WHERE n.chinh_sach_diem_id = ? AND h.thu_tu > ? ORDER BY h.thu_tu LIMIT 1",
                   (cs["id"] if cs else -1, k["thu_tu"]))
    kq = {"id": k["id"], "maThanhVien": k["ma_thanh_vien"], "sdt": k["sdt"], "hoTen": k["ho_ten"], "ngaySinh": k["ngay_sinh"],
          "trangThai": k["trang_thai"], "kenhTao": k["kenh_tao"], "ngayDangKy": k["ngay_dang_ky"],
          "hang": {"id": k["hang_thanh_vien_id"], "ten": k["hang"], "laKhachQuen": bool(k["la_khach_quen"])},
          "diemHienCo": k["diem_hien_co"], "chiTieu12Thang": chi_tieu, "lanGheGanNhat": k["lan_ghe_gan_nhat"],
          "lenHang": {"hang": hang_sau["ten"], "conThieu": max(0, hang_sau["chi_tieu_toi_thieu"] - chi_tieu)} if hang_sau else None}
    if kem_ma_qr:
        kq["maQr"] = ma_qr_thanh_vien(k)
    if day_du:
        kq["soDiem"] = [{"thoiDiem": r["thoi_diem"], "loai": r["loai"], "soDiem": r["so_diem"], "hanDiem": r["han_diem"],
                         "diemConLai": r["diem_con_lai"]} for r in nhieu(
            conn, "SELECT * FROM giao_dich_diem WHERE tai_khoan_khach_id = ? ORDER BY thoi_diem DESC, id DESC LIMIT 100", (khach_id,))]
        kq["hoaDon"] = [{"soHoaDon": r["so_hoa_don"], "ngayKd": r["ngay_kd"], "tongPhaiTra": r["tong_phai_tra"],
                         "diemCong": r["diem_cong"]} for r in nhieu(
            conn, "SELECT * FROM v_hoa_don WHERE tai_khoan_khach_id = ? AND trang_thai = 'Đã thanh toán'"
                  " ORDER BY thoi_diem_thanh_toan DESC LIMIT 50", (khach_id,))]
        kq["voucher"] = vi_voucher(conn, khach_id)
    return kq


def tim_khach(conn, tu_khoa: str | None, hang_id: int | None, lau_chua_quay_lai_ngay: int | None,
              trang_thai: str | None = None) -> list[dict]:
    dk, ts = ["k.trang_thai <> 'Đã xóa'"], []
    if trang_thai:
        dk.append("k.trang_thai = ?"); ts.append(trang_thai)
    if tu_khoa:
        dk.append("(k.sdt LIKE ? ESCAPE '\\' OR k.ma_thanh_vien LIKE ? ESCAPE '\\' OR k.ho_ten LIKE ? ESCAPE '\\')")
        ts += [mau_like(tu_khoa.strip())] * 3
    if hang_id:
        dk.append("k.hang_thanh_vien_id = ?"); ts.append(hang_id)
    if lau_chua_quay_lai_ngay:
        dk.append("(k.lan_ghe_gan_nhat IS NULL OR date(k.lan_ghe_gan_nhat, '-6 hours') <= date(?, '-' || ? || ' days'))")
        ts += [dong_ho.ngay_kd(conn), lau_chua_quay_lai_ngay]      # đếm theo ngày kinh doanh, không theo giờ ghé
    return [ho_so(conn, r["id"], False) for r in nhieu(conn, "SELECT k.id FROM tai_khoan_khach k WHERE " + " AND ".join(dk)
                                                        + " ORDER BY k.id", ts)]


def khoa_khach(conn, ng: NguoiGoi, khach_id: int, khoa: bool, ly_do: str | None) -> None:
    k = mot(conn, "SELECT * FROM tai_khoan_khach WHERE id = ?", (khach_id,))
    if k is None:
        raise khong_tim_thay("tài khoản khách")
    with giao_dich(conn):
        if khoa:
            if k["trang_thai"] not in ("Hoạt động", "Chưa kích hoạt"):
                raise xung_dot(f"Tài khoản {k['trang_thai'].lower()}")
            conn.execute("UPDATE tai_khoan_khach SET trang_thai = 'Đã khóa', thoi_diem_khoa = ?, ly_do_khoa = ?, nguoi_khoa_id = ?"
                         " WHERE id = ?", (dong_ho.bay_gio(conn), ly_do, ng.nhan_vien_id, khach_id))
        else:
            if k["trang_thai"] != "Đã khóa":
                raise xung_dot("Tài khoản không bị khóa")
            moi = "Hoạt động" if k["mat_khau_bam"] else "Chưa kích hoạt"
            conn.execute("UPDATE tai_khoan_khach SET trang_thai = ?, thoi_diem_khoa = NULL, ly_do_khoa = NULL, nguoi_khoa_id = NULL"
                         " WHERE id = ?", (moi, khach_id))
        nhat_ky.ghi(conn, ng, "tai_khoan_khach", khach_id, "Khóa" if khoa else "Mở khóa", ly_do=ly_do)


# --------------------------------------------------------------------------- F1.8.3 ví voucher, đổi điểm
def vi_voucher(conn, khach_id: int) -> list[dict]:
    ngay = dong_ho.ngay_kd(conn)
    return [{"id": v["id"], "ma": v["ma_voucher"], "ten": v["ten"], "loaiGiam": v["loai_giam"], "mucGiam": v["muc_giam"],
             "giamToiDa": v["giam_toi_da"], "hoaDonToiThieu": v["hoa_don_toi_thieu"], "phamVi": v["ten_nhom"] or v["pham_vi"],
             "nguon": v["nguon"],
             "ngayPhat": v["ngay_phat"], "hanDung": v["han_dung"],
             "trangThai": "Hết hạn" if v["trang_thai"] == "Còn hiệu lực" and v["han_dung"] < ngay else v["trang_thai"],
             "tienGiamThucTe": v["tien_giam_thuc_te"]} for v in nhieu(
        conn, "SELECT v.*, m.ten, n.ten AS ten_nhom FROM voucher v JOIN mau_voucher m ON m.id = v.mau_voucher_id"
              " LEFT JOIN nhom_mon n ON n.id = v.nhom_mon_id WHERE v.tai_khoan_khach_id = ?"
              " ORDER BY v.trang_thai, v.han_dung DESC", (khach_id,))]


def mau_doi_diem(conn) -> list[dict]:
    return [{"id": m["id"], "ma": m["ma"], "ten": m["ten"], "soDiemDoi": m["so_diem_doi"], "loaiGiam": m["loai_giam"],
             "mucGiam": m["muc_giam"], "hoaDonToiThieu": m["hoa_don_toi_thieu"], "soNgayHieuLuc": m["so_ngay_hieu_luc"]}
            for m in nhieu(conn, "SELECT * FROM mau_voucher WHERE nguon = 'Đổi điểm' AND dang_dung = 1 ORDER BY so_diem_doi")]


def doi_diem(conn, khach_id: int, mau_id: int) -> int:
    m = mot(conn, "SELECT * FROM mau_voucher WHERE id = ? AND nguon = 'Đổi điểm' AND dang_dung = 1", (mau_id,))
    if m is None:
        raise khong_tim_thay("mẫu voucher đổi điểm")
    with giao_dich(conn):
        k = mot(conn, "SELECT * FROM tai_khoan_khach WHERE id = ?", (khach_id,))
        if k["trang_thai"] != "Hoạt động":
            raise vi_pham("QT-KQ-05", "Kích hoạt tài khoản trước khi đổi điểm")
        if k["diem_hien_co"] < m["so_diem_doi"]:
            raise vi_pham("QT-KQ-05", f"Cần {m['so_diem_doi']} điểm, bạn có {k['diem_hien_co']}")
        v_id = _phat_voucher(conn, khach_id, m)
        them(conn, "giao_dich_diem", {"tai_khoan_khach_id": khach_id, "thoi_diem": dong_ho.bay_gio(conn), "loai": "Đổi voucher",
                                      "so_diem": -m["so_diem_doi"], "voucher_id": v_id})
        from app.hoa_don.dich_vu import _tieu_diem
        _tieu_diem(conn, khach_id, m["so_diem_doi"])
    return v_id


# --------------------------------------------------------------------------- F1.8.4 đặt bàn online
def dat_ban_online(conn, khach_id: int | None, d: dict) -> int:
    bay_gio = dong_ho.bay_gio(conn)
    if d["gio_hen"] < dong_ho.cong_phut(bay_gio[:16] + ":00", tham_so(conn, "PHUT_DAT_ONLINE_TOI_THIEU", 60)):
        raise vi_pham("QT-KQ-07", f"Đặt online trước ít nhất {int(tham_so(conn, 'PHUT_DAT_ONLINE_TOI_THIEU', 60))} phút")
    ten, sdt = d.get("ten_khach"), d.get("sdt_khach")
    if khach_id:
        k = mot(conn, "SELECT ho_ten, sdt FROM tai_khoan_khach WHERE id = ?", (khach_id,))
        ten, sdt = ten or k["ho_ten"], sdt or k["sdt"]
    if not ten or not sdt:
        raise khong_hop_le("Nhập họ tên và số điện thoại")
    from app.ban.dich_vu_dat_ban import kiem_dat_truoc_goi, ngoai_gio_mo_cua
    gio = ngoai_gio_mo_cua(conn, d["gio_hen"])
    if gio:
        raise khong_hop_le(f"Quán mở cửa {gio}, chọn giờ hẹn trong khung này", [{"truong": "gioHen", "message": "Ngoài giờ mở cửa"}])
    if d.get("goi_decor_id"):
        kiem_dat_truoc_goi(conn, d["goi_decor_id"], d["gio_hen"], bay_gio)
    with giao_dich(conn):
        loai_ban = d.get("loai_ban") or ("VIP" if d.get("goi_decor_id") else None)
        khu = d.get("khu_vuc_mong_muon_id")
        if khu:
            loai_khu = gia_tri(conn, "SELECT loai_xep FROM khu_vuc WHERE id = ? AND dang_dung = 1", (khu,))
            if loai_khu is None:
                raise khong_hop_le("Khu vực không có", [{"truong": "khuVucMongMuonId", "message": "Không có"}])
            if loai_ban and (loai_ban == "VIP") != (loai_khu == "VIP"):
                raise khong_hop_le("Khu vực mong muốn không có loại bàn đã chọn",
                                   [{"truong": "khuVucMongMuonId", "message": f"Khu này không có bàn {loai_ban}"}])
            loai_ban = None
        elif not loai_ban:
            loai_ban = "Thường"
        id_ = them(conn, "dat_ban", {
            "so_phieu": so_chung_tu.cap_so(conn, "DP" if (loai_ban == "VIP" or (khu and gia_tri(
                conn, "SELECT loai_xep FROM khu_vuc WHERE id = ?", (khu,)) == "VIP")) else "DB", dong_ho.ngay_kd_cua(bay_gio), "dat_ban"),
            "loai": "Đặt trước", "kenh": "Web", "loai_ban_yeu_cau": loai_ban, "tai_khoan_khach_id": khach_id, "ten_khach": ten,
            "sdt_khach": chuan_sdt(sdt), "so_khach": d["so_khach"], "khu_vuc_mong_muon_id": khu,
            "goi_decor_mong_muon_id": d.get("goi_decor_id"), "gio_hen": d["gio_hen"], "trang_thai": "Chờ xác nhận",
            "thoi_diem_gui": bay_gio[:16] + ":00" if d.get("goi_decor_id") else bay_gio,     # trigger kiểm thời gian đặt trước tới giây
            "ghi_chu": d.get("ghi_chu")})
        loai = gia_tri(conn, "SELECT loai_ban FROM v_dat_ban WHERE id = ?", (id_,))
        if loai == "VIP":
            nhan = thong_bao.nguoi_theo_vi_tri(conn, "QUAN_LY_CA", chi_trong_ca=True)
        else:
            from app.ban.chung import thu_ngan_trong_ca
            nhan = thu_ngan_trong_ca(conn, "Phụ trách bàn", "Cả hai")
        thong_bao.gui(conn, nhan, "Đặt bàn online", f"Yêu cầu đặt {loai} {d['so_khach']} khách lúc {d['gio_hen'][11:16]}"
                      f" {d['gio_hen'][8:10]}/{d['gio_hen'][5:7]} chờ xác nhận", "dat_ban", id_)
    return id_


def _coc_neu_huy(conn, d: dict) -> dict | None:
    """Báo trước cho khách: hủy lúc này thì được hoàn hay mất cọc (QT-BG-11)."""
    if d["trangThai"] != "Chờ đến":
        return None
    tien = gia_tri(conn, "SELECT sum(c.so_tien) FROM phieu_thu_coc c JOIN yeu_cau_decor y ON y.id = c.yeu_cau_decor_id"
                         " WHERE y.dat_ban_id = ? AND c.trang_thai = 'Đang giữ'", (d["id"],))
    if not tien:
        return None
    gio = int(tham_so(conn, "GIO_HUY_HOAN_COC", 24))
    hoan = dong_ho.bay_gio(conn)[:16] <= dong_ho.cong_phut(d["gioHen"], -gio * 60)[:16]
    so = f"{tien:,}đ".replace(",", ".")
    return {"soTien": tien, "duocHoan": hoan,
            "thongBao": f"Hủy lúc này được hoàn đủ cọc {so}" if hoan else
            f"Còn chưa tới {gio} giờ là đến giờ hẹn: hủy lúc này sẽ mất cọc {so}, quán không hoàn"}


def tra_cuu_dat_ban(conn, sdt: str, ma_otp: str) -> list[dict]:
    """Khách không có tài khoản tra cứu đặt bàn bằng số điện thoại và mã gửi về số đó (S9, NFR-10): ai chỉ biết
    số điện thoại thì không xem được lịch đặt bàn của người khác. Mã dùng được nhiều lần trong 5 phút."""
    from app.ban.dich_vu_dat_ban import chi_tiet
    sdt = chuan_sdt(sdt)
    _doi_chieu_otp(conn, sdt, "Tra cứu đặt bàn", ma_otp)       # không gọi _dung_otp: xem lại được sau khi hủy
    giu = ("id", "soPhieu", "loaiBan", "soKhach", "gioHen", "ban", "trangThai", "lyDoTuChoi", "goiDecorMongMuonId")
    ds = [chi_tiet(conn, r["id"]) for r in nhieu(
        conn, "SELECT id FROM dat_ban WHERE sdt_khach = ? AND gio_hen >= ? ORDER BY gio_hen",
        (sdt, dong_ho.cong_phut(dong_ho.bay_gio(conn), -24 * 60)))]
    return [{**{k: d[k] for k in giu}, "coDecor": bool(d["yeuCauDecor"]), "cocNeuHuy": _coc_neu_huy(conn, d)} for d in ds]


def dat_ban_cua_toi(conn, khach_id: int) -> list[dict]:
    from app.ban.dich_vu_dat_ban import chi_tiet
    ds = [chi_tiet(conn, r["id"]) for r in nhieu(conn, "SELECT id FROM dat_ban WHERE tai_khoan_khach_id = ? ORDER BY gio_hen DESC",
                                                 (khach_id,))]
    return [{**d, "cocNeuHuy": _coc_neu_huy(conn, d)} for d in ds]


def huy_dat_ban_online(conn, khach_id: int | None, dat_id: int, sdt: str | None, ma_otp: str | None) -> dict:
    d = mot(conn, "SELECT * FROM dat_ban WHERE id = ?", (dat_id,))
    if d is None:
        raise khong_tim_thay("đặt bàn")
    if khach_id:
        if d["tai_khoan_khach_id"] != khach_id:
            raise khong_tim_thay("đặt bàn của bạn")
    else:
        if not sdt or not ma_otp:
            raise khong_hop_le("Nhập số điện thoại và mã xác nhận để hủy")
        otp_id = _doi_chieu_otp(conn, chuan_sdt(sdt), "Hủy đặt bàn", ma_otp, dat_id)
        with giao_dich(conn):
            _dung_otp(conn, otp_id)
    from app.ban.dich_vu_dat_ban import huy
    return huy(conn, None, dat_id, "Khách hủy trên app", "Khách app")


# --------------------------------------------------------------------------- F1.8.5 gọi món QR tại bàn
def ban_qr(conn, ma_qr: str) -> tuple[dict, dict | None]:
    b = mot(conn, "SELECT b.*, k.ten AS ten_khu FROM ban b JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE b.ma_qr = ?", (ma_qr,))
    if b is None or not b["dang_dung"]:
        raise LoiApi(404, "KHONG_TIM_THAY", "Mã QR này không còn dùng được. Mời quét lại mã đang dán trên bàn hoặc gọi phục vụ")
    o = mot(conn, "SELECT o.* FROM v_ban_dang_mo m JOIN don_goi_mon o ON o.id = m.don_goi_mon_id WHERE m.ban_id = ?", (b["id"],))
    return b, o


SO_LUOT_TINH_TRUNG_BINH = 5       # ít lượt hơn thì số trung bình chưa đáng tin, dùng thời gian chuẩn


def thuc_don_khach(conn) -> dict:
    """Thực đơn khách xem: thêm ảnh, mô tả, thời gian ra món và lý do bán chạy; bỏ số phần còn lại, chỉ báo còn hay hết.
    Thời gian là trung bình các lượt ra món 30 ngày gần nhất, tính từ lúc món được gửi bếp hoặc bar đến lúc làm xong."""
    from app.goi_mon.dich_vu import thuc_don
    them_ = {r["id"]: r for r in nhieu(conn, "SELECT id, hinh_anh, mo_ta, thoi_gian_chuan_phut FROM mon")}
    trung_binh = {r["ma"]: max(1, round(r["tb"])) for r in nhieu(
        conn, "SELECT ma, avg(so_phut) AS tb FROM v_thoi_gian_ra_mon WHERE ngay_kd > date(?, '-30 days')"
              " GROUP BY ma HAVING count(*) >= ?", (dong_ho.ngay_kd(conn), SO_LUOT_TINH_TRUNG_BINH))}
    ban_chay = {r["mon_id"]: r for r in nhieu(conn, "SELECT b.* FROM v_ban_chay_hien_hanh b JOIN mon m ON m.id = b.mon_id"
                                                    " WHERE m.an_khoi_ban_chay = 0")}
    nhom = [{"nhom": n["nhom"], "loai": n["loai"], "mon": [
        {"id": m["id"], "ten": m["ten"], "donViBan": m["donViBan"], "gia": m["gia"], "anh": them_[m["id"]]["hinh_anh"],
         "moTa": them_[m["id"]]["mo_ta"],
         "thoiGianPhut": trung_binh.get(m["ma"], them_[m["id"]]["thoi_gian_chuan_phut"]), "laTrungBinh": m["ma"] in trung_binh,
         "conBan": m["trangThai"] == "Đang bán" and m["soPhanConBan"] != 0,
         "banChay": ban_chay[m["id"]]["ly_do_hien_thi"] if m["id"] in ban_chay else None}
        for m in n["mon"] if m["trangThai"] in ("Đang bán", "Tạm ngưng") and m["gia"] is not None]} for n in thuc_don(conn)]
    tat_ca = {m["id"]: m for n in nhom for m in n["mon"]}
    return {"nhom": [n for n in nhom if n["mon"]],
            "banChay": [{**tat_ca[r["mon_id"]], "loaiNhom": r["loai_nhom"], "thuHang": r["thu_hang"]}
                        for r in sorted(ban_chay.values(), key=lambda r: (r["loai_nhom"] != "Món ăn", r["thu_hang"]))
                        if r["mon_id"] in tat_ca]}


def trang_ban_qr(conn, ma_qr: str) -> dict:
    b, o = ban_qr(conn, ma_qr)
    from app.goi_mon.dich_vu import chi_tiet_order, thuc_don
    kq = {"ban": b["ma"], "khuVuc": b["ten_khu"], "dangPhucVu": o is not None and b["trang_thai"] != "Chờ thanh toán",
          "choThanhToan": b["trang_thai"] == "Chờ thanh toán",
          "thucDon": [{**n, "mon": [m for m in n["mon"] if m["trangThai"] == "Đang bán"]} for n in thuc_don(conn)]}
    if o:
        ct = chi_tiet_order(conn, o["id"])
        kq["order"] = {"soOrder": ct["soOrder"], "tamTinh": ct["tamTinh"],
                       "dong": [{k: d[k] for k in ("id", "ten", "soLuongTinh", "gia", "thanhTien", "trangThai", "nguon")}
                                for d in ct["dong"] if d["trangThai"] not in ("Đã hủy", "Hủy sau chế biến")],
                       "dongBiTuChoi": [{"id": r["id"], "ten": r["ten"], "soLuong": r["so_luong"], "trangThai": "Đã hủy",
                                         "lyDo": r["ly_do"], "thoiDiem": r["thoi_diem_de_nghi"]} for r in nhieu(
                           conn, "SELECT h.id, h.so_luong, h.ly_do, h.thoi_diem_de_nghi, m.ten FROM huy_mon h"
                                 " JOIN dong_order d ON d.id = h.dong_order_id JOIN mon m ON m.id = d.mon_id"
                                 " WHERE d.don_goi_mon_id = ? AND h.giai_doan = 'Phục vụ từ chối dòng QR' ORDER BY h.id", (o["id"],))],
                       "dangGoiThanhToan": bool(gia_tri(conn, "SELECT 1 FROM thong_bao WHERE loai = 'Khách gọi thanh toán'"
                                                              " AND bang_lien_quan = 'don_goi_mon' AND ban_ghi_lien_quan_id = ?"
                                                              " AND da_huy = 0", (o["id"],)))}
    return kq


def _order_qr(conn, ma_qr: str) -> tuple[dict, dict]:
    b, o = ban_qr(conn, ma_qr)
    if o is None:
        raise vi_pham("QT-KQ-08", "Bàn chưa được xếp khách; nhờ thu ngân xếp bàn trước khi gọi món")
    return b, o


def goi_mon_qr(conn, ma_qr: str, khach_id: int | None, dong: list[dict], so_order: str | None = None) -> dict:
    b, o = _order_qr(conn, ma_qr)
    if b["trang_thai"] == "Chờ thanh toán":
        raise vi_pham("QT-KQ-08", "Bàn đang chờ thanh toán, chưa gọi thêm được; nhờ phục vụ nếu muốn gọi tiếp")
    if so_order and so_order != o["so_order"]:
        raise vi_pham("QT-KQ-08", "Trang này thuộc lượt khách trước; quét lại mã QR trên bàn để gọi món")
    from app.goi_mon.dich_vu import gui_mon
    return gui_mon(conn, None, o["id"], dong, "QR", khach_id)


def huy_dong_qr(conn, ma_qr: str, dong_id: int) -> None:
    _, o = _order_qr(conn, ma_qr)
    from app.goi_mon.dich_vu import khach_huy_qr
    khach_huy_qr(conn, dong_id, o["id"])


def goi_thanh_toan(conn, ma_qr: str, goi: bool) -> None:
    b, o = _order_qr(conn, ma_qr)
    from app.ban.chung import ban_cua_order, phuc_vu_khu
    with giao_dich(conn):
        dang = nhieu(conn, "SELECT id FROM thong_bao WHERE loai = 'Khách gọi thanh toán' AND bang_lien_quan = 'don_goi_mon'"
                           " AND ban_ghi_lien_quan_id = ? AND da_huy = 0", (o["id"],))
        if goi:
            if dang:
                raise xung_dot("Đã gọi thanh toán, phục vụ đang tới")
            khu = {x["khu_vuc_id"] for x in ban_cua_order(conn, o["id"])}
            n = thong_bao.gui(conn, phuc_vu_khu(conn, khu) or thong_bao.nguoi_theo_vi_tri(conn, "QUAN_LY_CA", chi_trong_ca=True),
                              "Khách gọi thanh toán", f"Bàn {b['ma']} gọi thanh toán", "don_goi_mon", o["id"])
            if not n:
                raise vi_pham("QT-KQ-08", "Chưa có nhân viên trong ca nhận yêu cầu")
        else:
            if not dang:
                raise xung_dot("Chưa gọi thanh toán")
            conn.execute("UPDATE thong_bao SET da_huy = 1, thoi_diem_huy = ? WHERE loai = 'Khách gọi thanh toán'"
                         " AND bang_lien_quan = 'don_goi_mon' AND ban_ghi_lien_quan_id = ? AND da_huy = 0",
                         (dong_ho.bay_gio(conn), o["id"]))


# --------------------------------------------------------------------------- F1.8.7 chính sách điểm, F1.8.8 mẫu voucher
def chinh_sach(conn, id_: int | None = None) -> list[dict]:
    return [{"id": c["id"], "soTienMoiDiem": c["so_tien_moi_diem"], "hanDiemThang": c["han_diem_thang"],
             "soThangXetHang": c["so_thang_xet_hang"], "ngayXetHang": c["ngay_xet_hang"], "trangThai": c["trang_thai"],
             "hieuLucTu": c["hieu_luc_tu"], "thoiDiemBanHanh": c["thoi_diem_ban_hanh"],
             "nguong": [{"hangId": n["hang_thanh_vien_id"], "hang": n["ten"], "chiTieuToiThieu": n["chi_tieu_toi_thieu"],
                         "mauVoucherLenHangId": n["mau_voucher_len_hang_id"], "hienTrenHdDatBan": bool(n["hien_tren_hd_dat_ban"])}
                        for n in nhieu(conn, "SELECT n.*, h.ten FROM nguong_hang n JOIN hang_thanh_vien h ON h.id = n.hang_thanh_vien_id"
                                             " WHERE n.chinh_sach_diem_id = ? ORDER BY h.thu_tu", (c["id"],))]}
            for c in nhieu(conn, "SELECT * FROM chinh_sach_diem" + (" WHERE id = ?" if id_ is not None else "") + " ORDER BY id DESC",
                           (id_,) if id_ is not None else ())]


def ghi_chinh_sach(conn, ng: NguoiGoi, id_: int | None, d: dict) -> int:
    with giao_dich(conn):
        gt = {k: d[k] for k in ("so_tien_moi_diem", "han_diem_thang", "so_thang_xet_hang", "ngay_xet_hang", "hieu_luc_tu") if k in d}
        if id_ is None:
            id_ = them(conn, "chinh_sach_diem", {**gt, "trang_thai": "Nháp", "nguoi_lap_id": ng.nhan_vien_id})
        else:
            c = mot(conn, "SELECT * FROM chinh_sach_diem WHERE id = ?", (id_,))
            if c is None:
                raise khong_tim_thay("chính sách điểm")
            if c["trang_thai"] != "Nháp":
                raise vi_pham("F1.8.7", "Chính sách đã ban hành không sửa; lập chính sách mới")
            if gt:
                conn.execute("UPDATE chinh_sach_diem SET " + ", ".join(f"{k} = ?" for k in gt) + " WHERE id = ?", (*gt.values(), id_))
        if d.get("nguong") is not None:
            # ngưỡng không xóa (trg_xoa_nguong_hang): ghi một lần cho bản nháp, theo ngưỡng tăng dần
            if gia_tri(conn, "SELECT 1 FROM nguong_hang WHERE chinh_sach_diem_id = ?", (id_,)):
                raise vi_pham("F1.8.7", "Bản nháp đã có ngưỡng; lập bản nháp mới để đổi ngưỡng")
            for n in sorted(d["nguong"], key=lambda x: x["chi_tieu_toi_thieu"]):
                them(conn, "nguong_hang", {"chinh_sach_diem_id": id_, "hang_thanh_vien_id": n["hang_id"],
                                           "chi_tieu_toi_thieu": n["chi_tieu_toi_thieu"],
                                           "mau_voucher_len_hang_id": n.get("mau_voucher_len_hang_id"),
                                           "hien_tren_hd_dat_ban": int(n.get("hien_tren_hd_dat_ban", True))})
        nhat_ky.ghi(conn, ng, "chinh_sach_diem", id_, "Ghi", moi=d)
    return id_


def ban_hanh_chinh_sach(conn, ng: NguoiGoi, id_: int) -> None:
    c = mot(conn, "SELECT * FROM chinh_sach_diem WHERE id = ?", (id_,))
    if c is None:
        raise khong_tim_thay("chính sách điểm")
    if c["trang_thai"] != "Nháp":
        raise xung_dot("Chính sách đã ban hành")
    thieu = [r["ten"] for r in nhieu(conn, "SELECT ten FROM hang_thanh_vien WHERE id NOT IN (SELECT hang_thanh_vien_id FROM nguong_hang"
                                           " WHERE chinh_sach_diem_id = ?) ORDER BY thu_tu", (id_,))]
    if thieu:
        raise vi_pham("QT-KQ-04", "Chính sách chưa có ngưỡng chi tiêu cho hạng: " + ", ".join(thieu))
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        hieu_luc = c["hieu_luc_tu"] or dong_ho.ngay_kd(conn)
        if hieu_luc < dong_ho.ngay_kd(conn):
            raise vi_pham("F1.8.7", "Ngày hiệu lực phải từ hôm nay trở đi")
        conn.execute("UPDATE chinh_sach_diem SET trang_thai = 'Đã ban hành', hieu_luc_tu = ?, nguoi_ban_hanh_id = ?,"
                     " thoi_diem_ban_hanh = ? WHERE id = ?", (hieu_luc, ng.nhan_vien_id, bay_gio, id_))
        nhat_ky.ghi(conn, ng, "chinh_sach_diem", id_, "Ban hành")


def mau_voucher(conn, id_: int | None = None) -> list[dict]:
    return [{"id": m["id"], "ma": m["ma"], "ten": m["ten"], "loaiGiam": m["loai_giam"], "mucGiam": m["muc_giam"],
             "giamToiDa": m["giam_toi_da"], "hoaDonToiThieu": m["hoa_don_toi_thieu"], "phamVi": m["ten_nhom"] or m["pham_vi"],
             "soNgayHieuLuc": m["so_ngay_hieu_luc"], "nguon": m["nguon"], "soDiemDoi": m["so_diem_doi"],
             "dangDung": bool(m["dang_dung"]),
             "daPhat": gia_tri(conn, "SELECT count(*) FROM voucher WHERE mau_voucher_id = ?", (m["id"],))}
            for m in nhieu(conn, "SELECT m.*, n.ten AS ten_nhom FROM mau_voucher m LEFT JOIN nhom_mon n ON n.id = m.nhom_mon_id"
                                 + (" WHERE m.id = ?" if id_ is not None else "") + " ORDER BY m.id",
                           (id_,) if id_ is not None else ())]


PHAM_VI_CHUNG = ("Tất cả", "Món ăn", "Đồ uống")


def _pham_vi(conn, ten: str) -> dict:
    """phamVi của API là một trong ba phạm vi chung, hoặc tên một nhóm món (QT-KQ-05)."""
    if ten in PHAM_VI_CHUNG:
        return {"pham_vi": ten, "nhom_mon_id": None}
    nhom = gia_tri(conn, "SELECT id FROM nhom_mon WHERE ten = ?", (ten,))
    if nhom is None:
        raise khong_hop_le(f"Không có phạm vi {ten}", [{"truong": "phamVi", "message": "Chọn Tất cả, Món ăn, Đồ uống hoặc một nhóm món"}])
    return {"pham_vi": "Nhóm món", "nhom_mon_id": nhom}


def ghi_mau_voucher(conn, ng: NguoiGoi, id_: int | None, d: dict) -> int:
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        if gt.get("pham_vi") is not None:
            gt.update(_pham_vi(conn, gt["pham_vi"]))
        cu = mot(conn, "SELECT loai_giam, muc_giam FROM mau_voucher WHERE id = ?", (id_,)) if id_ is not None else {}
        if cu is None:
            raise khong_tim_thay("mẫu voucher")
        loai, muc = gt.get("loai_giam", cu.get("loai_giam")), gt.get("muc_giam", cu.get("muc_giam"))
        if loai == "Số tiền" and muc and muc != int(muc):
            raise khong_hop_le("Mức giảm theo số tiền là số nguyên đồng", [{"truong": "mucGiam", "message": "Không có phần lẻ"}])
        if id_ is None:
            id_ = them(conn, "mau_voucher", {**gt, "nguoi_ban_hanh_id": ng.nhan_vien_id, "tao_boi": ng.nhan_vien_id, "tao_luc": bay_gio})
        else:
            if not gt:
                return id_
            conn.execute("UPDATE mau_voucher SET " + ", ".join(f"{k} = ?" for k in gt) + ", sua_boi = ?, sua_luc = ? WHERE id = ?",
                         (*gt.values(), ng.nhan_vien_id, bay_gio, id_))
        nhat_ky.ghi(conn, ng, "mau_voucher", id_, "Ghi", moi=d)
    return id_


# --------------------------------------------------------------------------- F1.8.9 đợt phát voucher
def _khach_cua_dot(conn, dot: dict) -> list[dict]:
    dk, ts = ["k.trang_thai = 'Hoạt động'"], []
    if dot["dk_hang_tu_id"]:
        dk.append("h.thu_tu >= (SELECT thu_tu FROM hang_thanh_vien WHERE id = ?)"); ts.append(dot["dk_hang_tu_id"])
    if dot["dk_khong_ghe_tu"]:
        dk.append("(k.lan_ghe_gan_nhat IS NULL OR k.lan_ghe_gan_nhat < ?)"); ts.append(dot["dk_khong_ghe_tu"])
    ds = nhieu(conn, "SELECT k.id, k.ma_thanh_vien, k.sdt, k.ho_ten, h.ten AS hang, k.lan_ghe_gan_nhat FROM tai_khoan_khach k"
                     " JOIN hang_thanh_vien h ON h.id = k.hang_thanh_vien_id WHERE " + " AND ".join(dk) + " ORDER BY k.id", ts)
    if dot["dk_chi_tieu_tu"]:
        ds = [k for k in ds if chi_tieu_12_thang(conn, k["id"]) >= dot["dk_chi_tieu_tu"]]
    return ds


def dot_phat(conn, id_: int | None = None) -> list[dict]:
    kq = []
    for d in nhieu(conn, "SELECT d.*, m.ten AS ten_mau FROM dot_phat_voucher d JOIN mau_voucher m ON m.id = d.mau_voucher_id"
                         + (" WHERE d.id = ?" if id_ is not None else "") + " ORDER BY d.id DESC", (id_,) if id_ is not None else ()):
        x = {"id": d["id"], "soDot": d["so_dot"], "mauVoucher": {"id": d["mau_voucher_id"], "ten": d["ten_mau"]},
             "dkHangTuId": d["dk_hang_tu_id"], "dkChiTieuTu": d["dk_chi_tieu_tu"], "dkKhongGheTu": d["dk_khong_ghe_tu"],
             "hanDung": d["han_dung"], "loiNhan": d["loi_nhan"], "trangThai": d["trang_thai"],
             "thoiDiemPhat": d["thoi_diem_phat"], "soKhachNhan": d["so_khach_nhan"]}
        if d["trang_thai"] == "Nháp":
            x["khachDuKien"] = [{"id": k["id"], "maThanhVien": k["ma_thanh_vien"], "sdt": k["sdt"], "hoTen": k["ho_ten"],
                                 "hang": k["hang"], "chiTieu12Thang": chi_tieu_12_thang(conn, k["id"]), "lanGheGanNhat": k["lan_ghe_gan_nhat"]} for k in _khach_cua_dot(conn, d)]
        else:
            x["khachNhan"] = [{"id": r["tai_khoan_khach_id"], "hoTen": r["ho_ten"], "maVoucher": r["ma_voucher"]} for r in nhieu(
                conn, "SELECT x.tai_khoan_khach_id, k.ho_ten, v.ma_voucher FROM dong_dot_phat x JOIN tai_khoan_khach k"
                      " ON k.id = x.tai_khoan_khach_id JOIN voucher v ON v.id = x.voucher_id WHERE x.dot_phat_voucher_id = ?",
                (d["id"],))]
        kq.append(x)
    return kq


def ghi_dot_phat(conn, ng: NguoiGoi, id_: int | None, d: dict) -> int:
    with giao_dich(conn):
        if id_ is not None and not gia_tri(conn, "SELECT 1 FROM dot_phat_voucher WHERE id = ?", (id_,)):
            raise khong_tim_thay("đợt phát voucher")
        if gia_tri(conn, "SELECT nguon FROM mau_voucher WHERE id = ?", (d.get("mau_voucher_id"),)) not in (None, "Đợt phát"):
            raise vi_pham("QT-KQ-05", "Đợt phát dùng mẫu voucher có nguồn Đợt phát")
        gt = {k: d[k] for k in ("mau_voucher_id", "dk_hang_tu_id", "dk_chi_tieu_tu", "dk_khong_ghe_tu", "han_dung", "loi_nhan")
              if k in d}
        if gt.get("han_dung") and gt["han_dung"] < dong_ho.bay_gio(conn)[:10]:
            raise vi_pham("F1.8.9", "Hạn dùng của đợt đã qua", [{"truong": "hanDung", "message": "Phải từ hôm nay trở đi"}])
        if id_ is None:
            id_ = them(conn, "dot_phat_voucher", {**gt, "so_dot": so_chung_tu.cap_so(conn, "DPV", dong_ho.ngay_kd(conn),
                                                                                    "dot_phat_voucher", "so_dot"),
                                                  "nguoi_lap_id": ng.nhan_vien_id})
        else:
            if gia_tri(conn, "SELECT trang_thai FROM dot_phat_voucher WHERE id = ?", (id_,)) != "Nháp":
                raise vi_pham("F1.8.9", "Đợt đã phát không sửa")
            if not gt:
                return id_
            conn.execute("UPDATE dot_phat_voucher SET " + ", ".join(f"{k} = ?" for k in gt) + " WHERE id = ?", (*gt.values(), id_))
        nhat_ky.ghi(conn, ng, "dot_phat_voucher", id_, "Ghi", moi=d)
    return id_


def _khach_chon(conn, khach_ids: list[int]) -> tuple[list[dict], list[str]]:
    """Khách do chủ quán chọn đích danh: bớt khỏi danh sách lọc hoặc thêm bằng số điện thoại (QT-KQ-05).
    Trả (khách nhận được, câu báo các khách bỏ qua vì tài khoản không còn Hoạt động)."""
    ds, bo_qua = [], []
    for kid in dict.fromkeys(khach_ids):
        k = mot(conn, "SELECT id, ho_ten, ma_thanh_vien, trang_thai FROM tai_khoan_khach WHERE id = ?", (kid,))
        if k is None:
            raise khong_tim_thay("khách hàng")
        if k["trang_thai"] != "Hoạt động":
            bo_qua.append(f"{k['ho_ten'] or k['ma_thanh_vien']}: tài khoản {k['trang_thai'].lower()}, không nhận voucher")
            continue
        ds.append(k)
    return ds, bo_qua


def phat_dot(conn, ng: NguoiGoi, id_: int, khach_ids: list[int] | None = None) -> list[str]:
    d = mot(conn, "SELECT * FROM dot_phat_voucher WHERE id = ?", (id_,))
    if d is None:
        raise khong_tim_thay("đợt phát voucher")
    if d["trang_thai"] != "Nháp":
        raise xung_dot("Đợt đã phát")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        if d["han_dung"] < bay_gio[:10]:
            raise vi_pham("F1.8.9", "Hạn dùng của đợt đã qua")
        khach, bo_qua = (_khach_cua_dot(conn, d), []) if khach_ids is None else _khach_chon(conn, khach_ids)
        if not khach and bo_qua:
            raise vi_pham("QT-KQ-05", "; ".join(bo_qua))
        if not khach:
            raise vi_pham("F1.8.9", "Không có khách thỏa điều kiện" if khach_ids is None else "Chọn ít nhất một khách")
        conn.execute("UPDATE dot_phat_voucher SET trang_thai = 'Đã phát', thoi_diem_phat = ? WHERE id = ?", (bay_gio, id_))
        mau = mot(conn, "SELECT * FROM mau_voucher WHERE id = ?", (d["mau_voucher_id"],))
        for k in khach:
            v = _phat_voucher(conn, k["id"], mau, d["han_dung"])
            them(conn, "dong_dot_phat", {"dot_phat_voucher_id": id_, "tai_khoan_khach_id": k["id"], "voucher_id": v,
                                         "da_gui_thong_bao": 1})
            gui_thong_bao_khach(conn, k["id"], "Voucher mới", d["loi_nhan"] or f"Bạn nhận voucher {mau['ten']}", "voucher", v)
        nhat_ky.ghi(conn, ng, "dot_phat_voucher", id_, "Phát", moi={"soKhach": len(khach), "chonDichDanh": khach_ids is not None, "boQua": bo_qua})
    return bo_qua


# --------------------------------------------------------------------------- F1.8.10 báo cáo khách hàng thân thiết
def bao_cao(conn, tu: str, den: str, khong_ghe_ngay: int) -> dict:
    tu_tg, den_tg = f"{tu} 06:00:00", dong_ho.cong_phut(f"{den} 06:00:00", 24 * 60)
    theo_hang = [{"hang": r["ten"], "soThanhVien": r["n"]} for r in nhieu(
        conn, "SELECT h.ten, count(k.id) AS n FROM hang_thanh_vien h LEFT JOIN tai_khoan_khach k ON k.hang_thanh_vien_id = h.id"
              " AND k.trang_thai = 'Hoạt động' GROUP BY h.id ORDER BY h.thu_tu")]
    diem = {r["loai"]: r["s"] for r in nhieu(conn, "SELECT loai, sum(so_diem) AS s FROM giao_dich_diem WHERE thoi_diem >= ?"
                                                   " AND thoi_diem < ? GROUP BY loai", (tu_tg, den_tg))}
    vc_phat = gia_tri(conn, "SELECT count(*) FROM voucher WHERE ngay_phat BETWEEN ? AND ?", (tu, den))
    vc_dung = mot(conn, "SELECT count(*) AS n, coalesce(sum(v.tien_giam_thuc_te), 0) AS giam FROM voucher v JOIN hoa_don h"
                        " ON h.id = v.hoa_don_id WHERE v.trang_thai = 'Đã dùng' AND h.ngay_kd BETWEEN ? AND ?", (tu, den))
    dt = mot(conn, "SELECT count(*) AS so_hd, coalesce(sum(tong_phai_tra - phi_decor + tru_coc), 0) AS dt FROM v_hoa_don"
                   " WHERE trang_thai = 'Đã thanh toán' AND tai_khoan_khach_id IS NOT NULL AND ngay_kd BETWEEN ? AND ?", (tu, den))
    tong = gia_tri(conn, "SELECT coalesce(sum(tong_phai_tra - phi_decor + tru_coc), 0) FROM v_hoa_don WHERE trang_thai = 'Đã thanh toán'"
                         " AND ngay_kd BETWEEN ? AND ?", (tu, den))
    # QT-BC-01: doanh thu thuần trừ tiền hoàn đã duyệt, tính vào ngày hoàn như F1.7.1
    hoan = mot(conn, "SELECT coalesce(sum(p.so_tien_hoan), 0) AS het, coalesce(sum(CASE WHEN h.tai_khoan_khach_id IS NOT NULL"
                     " THEN p.so_tien_hoan END), 0) AS tv FROM phieu_hoan_tien p JOIN hoa_don h ON h.id = p.hoa_don_id"
                     " WHERE p.trang_thai = 'Đã duyệt' AND p.ngay_kd BETWEEN ? AND ?", (tu, den))
    dt["dt"] -= hoan["tv"]
    tong -= hoan["het"]
    chua_kich_hoat = gia_tri(conn, "SELECT count(*) FROM tai_khoan_khach WHERE trang_thai = 'Chưa kích hoạt'")
    lau = tim_khach(conn, None, None, khong_ghe_ngay)
    return {"tuNgay": tu, "denNgay": den, "thanhVienTheoHang": theo_hang, "chuaKichHoat": chua_kich_hoat,
            "diem": {"phat": diem.get("Tích", 0), "tieuDoiVoucher": -diem.get("Đổi voucher", 0),
                     "truHoanTien": -diem.get("Trừ do hoàn tiền", 0), "hetHan": -diem.get("Hết hạn", 0)},
            "voucher": {"phat": vc_phat, "dung": vc_dung["n"], "giaTriGiam": vc_dung["giam"]},
            "doanhThuThanhVien": {"soHoaDon": dt["so_hd"], "doanhThu": dt["dt"],
                                  "tyLe": round(dt["dt"] * 100 / tong, 1) if tong else 0},
            "khachQuenLauChuaQuayLai": [k for k in lau if k["hang"]["laKhachQuen"]]}

