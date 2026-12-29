"""Áp sql/bo-sung.sql, đổi 8 chỗ lấy giờ thật trong view, trigger sang v_bay_gio (S1) và khối S8, S9, S10 (thiết kế backend 7.0, 7.7).

S8 viết bằng Python vì phải dùng chung cho CSDL tạo mới và CSDL đang có dữ liệu: nang_cap() chạy lại nhiều lần vẫn cho
cùng một kết quả, chỉ nới ràng buộc, thêm cột và đổi trigger. Dòng đang có
không đổi, trừ phiếu hoàn tiền đã duyệt từ trước S10 được điền giờ chi vào cột mới.
"""
from __future__ import annotations

import re
import sqlite3

from . import cau_hinh

THAY_THE = [
    ("date('now', 'localtime', '-6 hours')", "(SELECT ngay_kd FROM v_bay_gio)"),
    ("datetime('now', 'localtime')", "(SELECT bay_gio FROM v_bay_gio)"),
    ("date('now', 'localtime')", "(SELECT date(bay_gio) FROM v_bay_gio)"),
]
SO_CHO_CAN_DOI = 8


def ap_dung(conn) -> int:
    conn.executescript((cau_hinh.THU_MUC_BACKEND / "sql" / "bo-sung.sql").read_text(encoding="utf-8"))
    doi = 0
    doi_tuong = conn.execute(
        "SELECT type, name, sql FROM sqlite_master WHERE type IN ('view', 'trigger') AND name <> 'v_bay_gio'"
        " AND sql LIKE '%''now''%'").fetchall()
    for loai, ten, sql in doi_tuong:
        moi = sql
        for cu, thay in THAY_THE:
            doi += moi.count(cu)
            moi = moi.replace(cu, thay)
        conn.execute(f"DROP {loai.upper()} {ten}")
        conn.execute(moi)
    if doi != SO_CHO_CAN_DOI:
        raise RuntimeError(f"S1: mong đổi {SO_CHO_CAN_DOI} chỗ lấy giờ thật trong view, trigger nhưng đổi {doi}."
                           " Schema đã thay đổi, xem lại bo_sung_csdl.THAY_THE.")
    nang_cap(conn)
    return doi


# --------------------------------------------------------------------------- S8
COT_MOI = [
    ("dong_nhap", "ly_do_tra_lai", "TEXT"),                    # QT-KH-02
    ("phieu_hoan_tien", "ma_giao_dich", "TEXT"),                  # hoàn bằng chuyển khoản, thẻ (QT-HD-05)
    ("phieu_hoan_tien", "ly_do_tu_choi", "TEXT"),
    # S10: duyệt rồi thu ngân mới chi (QT-HD-05). Đã duyệt mà trống giờ chi là chưa chi; người chi là chủ của phan_ca_id
    ("phieu_hoan_tien", "thoi_diem_chi", "TEXT CHECK (datetime(thoi_diem_chi) IS thoi_diem_chi)"),
    ("phieu_hoan_coc", "ly_do_tu_choi", "TEXT"),                  # phiếu bị từ chối thì lập lại được (QT-HD-11)
    ("mau_voucher", "nhom_mon_id",                                # phạm vi một nhóm món, ví dụ Lẩu (QT-KQ-05)
     "INTEGER REFERENCES nhom_mon(id) CHECK ((pham_vi = 'Nhóm món') = (nhom_mon_id IS NOT NULL))"),
    ("voucher", "nhom_mon_id",
     "INTEGER REFERENCES nhom_mon(id) CHECK ((pham_vi = 'Nhóm món') = (nhom_mon_id IS NOT NULL))"),
    # S10: khách trả món đã bưng ra thì làm lại hoặc bỏ khỏi hóa đơn (QT-BG-14); trống: đề nghị hủy món thường
    ("huy_mon", "cach_xu_ly", "TEXT CHECK (cach_xu_ly IN ('Làm lại', 'Bỏ khỏi hóa đơn', 'Khách bỏ về'))"),
    # S10: dời tiệc sau mốc 24 giờ thì giữ cọc cho tiệc mới, khách hủy sau đó không được hoàn (QT-BG-11)
    ("dat_ban", "qua_moc_hoan_coc", "INTEGER NOT NULL DEFAULT 0 CHECK (qua_moc_hoan_coc IN (0, 1))"),
    # S10: nhân viên báo nghỉ đột xuất, quản lý ca xếp người thay ngay trên phiếu; 0: nhân viên tự xin đổi (QT-NV-05)
    # Người xếp cũng là người duyệt nên chỉ ghi cờ, người thì lấy ở nguoi_duyet_id
    ("phieu_doi_ca", "xep_thay", "INTEGER NOT NULL DEFAULT 0 CHECK (xep_thay IN (0, 1))"),
    # S10: hạ gói decor nên cọc nhiều hơn tổng hóa đơn, phần dư trả lại khách bằng tiền mặt tại quầy (QT-HD-09)
    ("hoa_don", "coc_du_tra_khach", "INTEGER NOT NULL DEFAULT 0 CHECK (coc_du_tra_khach >= 0)"),
]
# Cột suy được từ cột khác hoặc từ chứng từ gốc nên bỏ để giữ BCNF (thiết kế CSDL mục 12.2). Ba cột đầu do bản S10 đầu tiên thêm
COT_BO = [("phieu_hoan_tien", "cho_chi"), ("phieu_hoan_tien", "nguoi_chi_id"), ("phieu_doi_ca", "quan_ly_xep_id"),
          ("khoan_thanh_toan", "thoi_diem"), ("khoan_thanh_toan", "thu_ngan_id"), ("phieu_thu_coc", "thu_ngan_id"),
          ("phieu_thu_coc", "hoa_don_id"), ("giu_ton", "thoi_diem_giu")]
# Trước khi bỏ, mọi dòng phải khớp chứng từ gốc; câu truy vấn trả số dòng lệch
LECH_GOC = {
    ("khoan_thanh_toan", "thoi_diem"): "SELECT count(*) FROM khoan_thanh_toan k JOIN hoa_don h ON h.id = k.hoa_don_id"
                                       " WHERE k.thoi_diem IS NOT h.thoi_diem_thanh_toan",
    ("khoan_thanh_toan", "thu_ngan_id"): "SELECT count(*) FROM khoan_thanh_toan k JOIN hoa_don h ON h.id = k.hoa_don_id"
                                         " LEFT JOIN phan_ca p ON p.id = h.phan_ca_id WHERE k.thu_ngan_id IS NOT p.nhan_vien_id",
    ("phieu_thu_coc", "thu_ngan_id"): "SELECT count(*) FROM phieu_thu_coc t JOIN phan_ca p ON p.id = t.phan_ca_id"
                                      " WHERE t.thu_ngan_id <> p.nhan_vien_id",
    # cọc bù khi đổi gói là phiếu thứ hai của cùng hóa đơn; mỗi yêu cầu decor chỉ có một hóa đơn chưa hủy
    ("phieu_thu_coc", "hoa_don_id"): "SELECT count(*) FROM phieu_thu_coc t WHERE t.hoa_don_id IS NOT NULL AND t.hoa_don_id"
                                     " IS NOT (SELECT h.id FROM hoa_don h WHERE h.yeu_cau_decor_id = t.yeu_cau_decor_id"
                                     " AND h.trang_thai <> 'Đã hủy')",
    ("giu_ton", "thoi_diem_giu"): "SELECT count(*) FROM giu_ton g JOIN dong_order d ON d.id = g.dong_order_id"
                                  " WHERE g.thoi_diem_giu <> d.thoi_diem_goi",
}
THAM_SO_MOI = [("PHUT_CHOT_CA_SAU_GIO", "30", "QT-HD-07")]          # thu ngân chốt ca được thêm bao lâu sau giờ kết thúc
_PV_CU, _PV_MOI = "('Tất cả', 'Món ăn', 'Đồ uống')", "('Tất cả', 'Món ăn', 'Đồ uống', 'Nhóm món')"
# (bảng, đoạn cũ, đoạn mới): mọi dòng hợp lệ theo đoạn cũ đều hợp lệ theo đoạn mới
_CK_GIO = (",\n    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)\n"
           "    CHECK (datetime({cot}) IS {cot})")
CHECK_NOI = [
    ("khoan_thanh_toan", _CK_GIO.format(cot="thoi_diem"), ""),               # bỏ kèm cột, xem COT_BO
    ("giu_ton", _CK_GIO.format(cot="thoi_diem_giu"), ""),
    ("phieu_thu_coc", "    CHECK ((trang_thai = 'Đã trừ vào hóa đơn') = (hoa_don_id IS NOT NULL)),\n", ""),
    # phiếu trả ghi phiếu nhập gốc hoặc nhà cung cấp, không cả hai; dòng cũ do _bo_ncc_trung sửa trong cùng giao dịch
    ("phieu_xuat", "CHECK ((loai = 'Trả nhà cung cấp') = (nha_cung_cap_id IS NOT NULL))",
     "CHECK ((loai = 'Trả nhà cung cấp') = ((nha_cung_cap_id IS NULL) <> (phieu_nhap_id IS NULL)))"),
    ("dong_nhap", "CHECK (so_luong_tra_lai < so_luong_giao)", "CHECK (so_luong_tra_lai <= so_luong_giao)"),
    ("dong_xuat", "CHECK (so_luong > 0)", "CHECK (so_luong > 0 OR (so_luong = 0 AND nguon IS NOT NULL))"),
    ("phu_thu", "CHECK (gia_tri > 0)", "CHECK (gia_tri >= 0)"),
    ("mau_voucher", _PV_CU, _PV_MOI),
    ("voucher", _PV_CU, _PV_MOI),
    # S9: khách không có tài khoản tra cứu đặt bàn phải có mã gửi về số điện thoại đó (QT-KQ-07, NFR-10)
    ("ma_xac_nhan_sms", "('Đăng ký', 'Quên mật khẩu', 'Hủy đặt bàn')", "('Đăng ký', 'Quên mật khẩu', 'Hủy đặt bàn', 'Tra cứu đặt bàn')"),
    # S10: khách đi mà không trả tiền thì order vẫn đóng được, có lý do riêng (QT-HD-12)
    ("don_goi_mon", "('Thanh toán', 'Gộp bàn')", "('Thanh toán', 'Gộp bàn', 'Khách đi, chưa gọi món', 'Khách bỏ về không trả tiền')"),
    # S10: phục vụ, bếp, bar ở lại sau giờ kết thúc ca để làm nốt các bàn cuối (QT-NV-04)
    ("dong_dong_quan", "'Hủy hàng tươi cuối ngày', 'Duyệt và chốt báo cáo')", "'Hủy hàng tươi cuối ngày', 'Duyệt và chốt báo cáo', 'Phục vụ bàn cuối')"),
]
_COC_GIU = ("(SELECT coalesce(sum(so_tien), 0) FROM phieu_thu_coc"
            " WHERE yeu_cau_decor_id = NEW.yeu_cau_decor_id AND trang_thai = 'Đang giữ')")
# Tiền hoàn một dòng: không quá số đã trả của phần hoàn, tính theo đơn vị làm tròn của quán (QT-HD-04, 05)
_HOAN_CU = re.compile(r"WHERE NEW\.so_tien \* \(SELECT so_luong FROM dong_hoa_don WHERE id = NEW\.dong_hoa_don_id\)\s+"
                      r"> NEW\.so_luong \* (\(SELECT dh\.so_luong .*?WHERE dh\.id = NEW\.dong_hoa_don_id\));", re.S)
_HOAN_MOI = """WHERE NEW.so_tien > (
        SELECT max(x.tra, round(x.tra / x.dv) * x.dv) FROM (
            SELECT 1.0 * NEW.so_luong * {da_tra}
                   / (SELECT so_luong FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id) AS tra,
                   max(coalesce((SELECT CAST(gia_tri AS REAL) FROM tham_so WHERE ma = 'DON_VI_LAM_TRON'), 1000), 1) AS dv) x);"""
# Hạn sử dụng là ngày cuối còn dùng được nên so bằng >=. Dạng ">" là bản cũ, giữ lại để nâng cấp được CSDL đã đổi từ trước.
_LO_CON_HAN = """WHERE l.nguyen_lieu_id IN (SELECT nl FROM can)
           AND (l.trang_thai <> 'Hết hạn' OR l.han_su_dung {ss} (SELECT min(kd) FROM can WHERE nl = l.nguyen_lieu_id))"""
_GOI_KHI_CON_HAN = """AND ma_lo = NEW.ma_lo) = 'Hết hạn'
       AND NOT coalesce((SELECT han_su_dung FROM lo_hang WHERE nguyen_lieu_id = NEW.nguyen_lieu_id AND ma_lo = NEW.ma_lo)
           {ss} (SELECT date(o.thoi_diem_goi, '-6 hours') FROM dong_order o
               WHERE o.id = coalesce((SELECT dong_order_id FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id),
                                     (SELECT dong_order_id FROM huy_mon WHERE id = NEW.huy_mon_id))), 0);"""
_KHOA_HOAN = "WHEN OLD.trang_thai <> 'Chờ duyệt'\n"
_CHI_CU = (" AND NOT (OLD.trang_thai = 'Đã duyệt' AND NEW.trang_thai = 'Đã duyệt' AND OLD.cho_chi IS 1 AND NEW.cho_chi IS 0\n"
           "          AND NEW.thoi_diem_chi IS NOT NULL AND NEW.nguoi_chi_id IS NOT NULL AND NEW.hoa_don_id = OLD.hoa_don_id\n"
           "          AND NEW.so_tien_hoan = OLD.so_tien_hoan AND NEW.phuong_thuc_tt_id = OLD.phuong_thuc_tt_id\n"
           "          AND NEW.ngay_kd = OLD.ngay_kd AND NEW.nguoi_duyet_id = OLD.nguoi_duyet_id AND NEW.diem_tru = OLD.diem_tru)\n")
TRIGGER_DOI = [
    ("trg_giu_ton_luong_them", [("dm.hieu_luc_tu <= NEW.thoi_diem_giu", "dm.hieu_luc_tu <= d.thoi_diem_goi"),
                                ("dm.hieu_luc_den > NEW.thoi_diem_giu", "dm.hieu_luc_den > d.thoi_diem_goi")]),
    ("trg_giu_ton_luong_sua", [("luong_moi_don_vi, luong_giu, thoi_diem_giu\n    ON giu_ton", "luong_moi_don_vi, luong_giu\n    ON giu_ton"),
                               ("định mức chép, giờ giữ của giữ tồn", "định mức chép của giữ tồn"),
                               (" OR NEW.thoi_diem_giu <> OLD.thoi_diem_giu", "")]),
    ("trg_thu_coc_khoa", [(" OR NEW.thu_ngan_id <> OLD.thu_ngan_id", ""),
                          ("FROM hoa_don WHERE id = NEW.hoa_don_id AND trang_thai", "FROM hoa_don WHERE trang_thai")]),
    ("trg_dong_nhap_khoa", [("so_luong_tra_lai, he_so_quy_doi, don_gia ON dong_nhap",
                              "so_luong_tra_lai, he_so_quy_doi, don_gia, ly_do_tra_lai ON dong_nhap")]),
    # QT-KH-10: lô hết hạn chỉ xuất cho món gọi khi lô còn hạn (so theo ngày kinh doanh lúc gọi), sau khi dùng hết lô còn hạn.
    # Món gọi sau nhận lô còn hạn trước, vì chỉ món gọi trước mới dùng được lô đã hết hạn.
    ("trg_hoa_don_sau_thanh_toan", [
        ("SET trang_thai = 'Đã trừ vào hóa đơn', hoa_don_id = NEW.id\n     WHERE", "SET trang_thai = 'Đã trừ vào hóa đơn'\n     WHERE"),
        ("round(dh.so_luong * g.luong_moi_don_vi, 3) AS q\n",
         "round(dh.so_luong * g.luong_moi_don_vi, 3) AS q,\n"
         "               (SELECT date(o.thoi_diem_goi, '-6 hours') FROM dong_order o WHERE o.id = dh.dong_order_id) AS kd\n"),
        ("(PARTITION BY nl ORDER BY dhd_id)", "(PARTITION BY nl ORDER BY kd DESC, dhd_id)"),
        ("SELECT l.nguyen_lieu_id AS nl, l.ma_lo, l.han_su_dung,",
         "SELECT l.nguyen_lieu_id AS nl, l.ma_lo, l.han_su_dung, (l.trang_thai = 'Hết hạn') AS het,"),
        (("WHERE l.trang_thai <> 'Hết hạn' AND l.nguyen_lieu_id IN (SELECT nl FROM can)", _LO_CON_HAN.format(ss=">")),
         _LO_CON_HAN.format(ss=">=")),
        ("(PARTITION BY nl ORDER BY han_su_dung, ma_lo)",
         "(PARTITION BY nl ORDER BY het, CASE WHEN het THEN -julianday(han_su_dung) ELSE julianday(han_su_dung) END, ma_lo)")]),
    ("trg_gdk_lo", [
        ("xuất hao hụt, xuất decor (chỉ được hủy)", "xuất hao hụt, xuất decor, trừ món gọi khi lô còn hạn"),
        (("AND ma_lo = NEW.ma_lo) = 'Hết hạn';", _GOI_KHI_CON_HAN.format(ss=">")), _GOI_KHI_CON_HAN.format(ss=">="))]),
    # QT-KQ-03: thanh toán 00:00–05:59 vẫn thuộc ngày kinh doanh trước nên điểm tính theo chính sách của ngày đó
    # QT-HD-09: cọc trừ vào hóa đơn cộng phần dư trả lại khách phải bằng cọc đang giữ
    ("trg_hoa_don_thanh_toan", [
        ("(trang_thai = 'Đang giữ' OR hoa_don_id = NEW.id)", "trang_thai IN ('Đang giữ', 'Đã trừ vào hóa đơn')"),
        ("c.hieu_luc_tu <= date(NEW.thoi_diem_thanh_toan)", "c.hieu_luc_tu <= NEW.ngay_kd"),
        ("AND NEW.tru_coc <> (SELECT", "AND NEW.tru_coc + NEW.coc_du_tra_khach <> (SELECT")]),
    # QT-HD-05: phiếu đã duyệt chỉ còn đổi một lần, lúc thu ngân chi tiền
    ("trg_hoan_tien_khoa", [
        ((_KHOA_HOAN + _CHI_CU, _KHOA_HOAN),
         _KHOA_HOAN +
         " AND NOT (OLD.trang_thai = 'Đã duyệt' AND NEW.trang_thai = 'Đã duyệt' AND OLD.thoi_diem_chi IS NULL\n"
         "          AND NEW.thoi_diem_chi IS NOT NULL AND NEW.hoa_don_id = OLD.hoa_don_id\n"
         "          AND NEW.so_tien_hoan = OLD.so_tien_hoan AND NEW.phuong_thuc_tt_id = OLD.phuong_thuc_tt_id\n"
         "          AND NEW.ngay_kd = OLD.ngay_kd AND NEW.nguoi_duyet_id = OLD.nguoi_duyet_id AND NEW.diem_tru = OLD.diem_tru)\n")]),
    # Duyệt chưa đụng tới két; ca đã chốt bị chặn lúc chi (trg_hoan_tien_chi trong s10.sql)
    ("trg_hoan_tien_duyet", [("""
    -- QT-HD-07: không chi tiền mặt từ ca đã chốt
    SELECT RAISE(ABORT, 'QT-HD-07: ca đã chốt, không hoàn tiền mặt từ ca này')
     WHERE NEW.trang_thai = 'Đã duyệt'
       AND (SELECT la_tien_mat FROM phuong_thuc_tt WHERE id = NEW.phuong_thuc_tt_id) = 1
       AND EXISTS (SELECT 1 FROM phieu_chot_ca WHERE phan_ca_id = NEW.phan_ca_id);""", "")]),
    # QT-BG-11: quán hủy thì hoàn cọc bất kể còn bao lâu tới giờ hẹn (NULL ở vế phải: không chặn)
    *[(ten, [("JOIN dat_ban d ON d.id = y.dat_ban_id\n", "JOIN dat_ban d ON d.id = y.dat_ban_id AND d.ben_huy IS NOT 'Nhân viên'\n")])
      for ten in ("trg_hoan_coc_them", "trg_hoan_coc_sua")],
    # QT-BG-11: đổi gói sau khi đã cọc thì thu bù cho đủ 50% phí mới
    ("trg_thu_coc_them", [
        ("phải bằng tiền cọc của yêu cầu decor", "phải bằng tiền cọc còn thiếu của yêu cầu decor"),
        ("WHERE NEW.so_tien <> (SELECT tien_coc FROM yeu_cau_decor WHERE id = NEW.yeu_cau_decor_id);",
         f"WHERE NEW.so_tien <> (SELECT tien_coc FROM yeu_cau_decor WHERE id = NEW.yeu_cau_decor_id) - {_COC_GIU};"),
        ("""
    SELECT RAISE(ABORT, 'QT-HD-09: yêu cầu decor đã có phiếu cọc đang giữ')
     WHERE EXISTS (SELECT 1 FROM phieu_thu_coc WHERE yeu_cau_decor_id = NEW.yeu_cau_decor_id AND trang_thai = 'Đang giữ');""", "")]),
    ("trg_yeu_cau_decor_coc_sua", [
        ("WHERE NEW.tien_coc <> OLD.tien_coc AND OLD.trang_thai <> 'Chờ cọc';",
         "WHERE NEW.tien_coc <> OLD.tien_coc AND OLD.trang_thai <> 'Chờ cọc'\n"
         "       AND NOT (OLD.trang_thai = 'Đã xác nhận' AND NEW.goi_decor_id <> OLD.goi_decor_id);"),
        ("WHERE NEW.trang_thai = 'Chờ cọc'\n", "WHERE (NEW.trang_thai = 'Chờ cọc' OR NEW.goi_decor_id <> OLD.goi_decor_id)\n"),
        ("trang_thai = 'Đang giữ') <> NEW.tien_coc;", "trang_thai = 'Đang giữ') < NEW.tien_coc;")]),
    ("trg_xoa_hang_muc_decor", [
        ("BEFORE DELETE ON hang_muc_decor     BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa hạng mục việc decor'); END",
         "BEFORE DELETE ON hang_muc_decor\nWHEN OLD.da_xong = 1 OR (SELECT thoi_diem_bat_dau FROM viec_decor WHERE id = OLD.viec_decor_id)"
         " IS NOT NULL\nBEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa hạng mục của việc decor đã bắt đầu'); END")]),
    ("trg_hoan_coc_khoa", [
        ("WHERE OLD.trang_thai IN ('Từ chối', 'Đã chi');",
         "WHERE OLD.trang_thai = 'Đã chi' OR (OLD.trang_thai = 'Từ chối' AND NEW.trang_thai <> 'Chờ duyệt');")]),
    ("trg_voucher_noi_dung", [("hoa_don_toi_thieu, pham_vi, nguon,", "hoa_don_toi_thieu, pham_vi, nhom_mon_id, nguon,")]),
]


def _dinh_nghia(conn, ten: str) -> str:
    r = conn.execute("SELECT sql FROM sqlite_master WHERE name = ?", (ten,)).fetchone()
    if r is None:
        raise RuntimeError(f"S8: CSDL không có {ten}. Schema đã thay đổi, xem lại bo_sung_csdl.")
    return r[0]


def _doi_doan(ten: str, sql: str, doan: list[tuple]) -> str:
    """Mỗi đoạn là (cũ, mới); cũ là một bộ khi các bản CSDL trước ghi khác nhau."""
    for cu, moi in doan:
        cac_cu = cu if isinstance(cu, tuple) else (cu,)
        co = next((x for x in cac_cu if x in sql), None)
        if moi and moi in sql or not moi and co is None:
            continue                                     # đã đổi từ lần trước
        if co is None:
            raise RuntimeError(f"S8: không thấy đoạn cần đổi trong {ten}: {cac_cu[0][:60]}")
        sql = sql.replace(co, moi)
    return sql


def _doi_tuong_s10() -> dict[str, str]:
    """{tên: câu lệnh tạo} của từng đối tượng trong sql/s10.sql."""
    kq, lenh = {}, ""
    for dong in (cau_hinh.THU_MUC_BACKEND / "sql" / "s10.sql").read_text(encoding="utf-8").splitlines(keepends=True):
        if not lenh and (dong.startswith("--") or not dong.strip()):
            continue
        lenh += dong
        if sqlite3.complete_statement(lenh):
            kq[re.match(r"CREATE (?:UNIQUE )?\w+ (\w+)", lenh)[1]] = lenh.strip().rstrip(";")
            lenh = ""
    return kq


def _cot(conn, bang: str) -> set[str]:
    return {r[1] for r in conn.execute(f"PRAGMA table_info({bang})")}


def dien_gio_chi_cu(conn) -> int:
    """Trước S10 duyệt phiếu hoàn là chi tiền luôn, nên giờ chi của các phiếu đó là giờ duyệt. Chỉ gọi khi mọi phiếu Đã duyệt
    còn trống giờ chi đều là phiếu cũ: lúc vừa thêm cột, hoặc vừa nạp dữ liệu mẫu."""
    if "thoi_diem_chi" not in _cot(conn, "phieu_hoan_tien"):
        return 0
    cho_chi = " AND cho_chi IS NOT 1" if "cho_chi" in _cot(conn, "phieu_hoan_tien") else ""
    return conn.execute("UPDATE phieu_hoan_tien SET thoi_diem_chi = coalesce(thoi_diem_duyet, thoi_diem_lap)"
                        f" WHERE trang_thai = 'Đã duyệt' AND thoi_diem_chi IS NULL{cho_chi}").rowcount


def _bo_cot_du(conn, moi_co_gio_chi: bool) -> list[str]:
    """Chuyển hoặc đối chiếu dữ liệu của COT_BO với cột gốc rồi bỏ cột; điền giờ chi cho phiếu hoàn đã duyệt từ trước S10."""
    bo = [(b, c) for b, c in COT_BO if c in _cot(conn, b)]
    if not (bo or moi_co_gio_chi):
        return []
    for bang, cot in bo:
        if (bang, cot) in LECH_GOC and (so := conn.execute(LECH_GOC[bang, cot]).fetchone()[0]):
            raise RuntimeError(f"Chưa bỏ được {bang}.{cot}: {so} dòng khác với chứng từ gốc, cần xem lại các dòng này trước")
    # trigger chặn sửa phiếu đã xử lý, hoặc có nhắc tới cột sắp bỏ
    da_doi, tam = [], ("trg_hoan_tien_khoa", "trg_hoan_tien_chi", "trg_doi_ca_khoa", "trg_giu_ton_luong_them",
                       "trg_giu_ton_luong_sua", "trg_thu_coc_khoa", "trg_hoa_don_thanh_toan", "trg_hoa_don_sau_thanh_toan")
    lenh = [r[0] for r in conn.execute("SELECT sql FROM sqlite_master WHERE type = 'trigger' AND name IN"
                                       f" ({', '.join('?' * len(tam))})", tam)]
    for ten in tam:
        conn.execute(f"DROP TRIGGER IF EXISTS {ten}")
    if (moi_co_gio_chi or ("phieu_hoan_tien", "cho_chi") in bo) and (so := dien_gio_chi_cu(conn)):
        da_doi.append(f"điền giờ chi cho {so} phiếu hoàn tiền đã chi từ trước")
    if ("phieu_doi_ca", "quan_ly_xep_id") in bo:
        conn.execute("UPDATE phieu_doi_ca SET xep_thay = 1 WHERE quan_ly_xep_id IS NOT NULL")
    if ("phieu_thu_coc", "hoa_don_id") in bo:
        conn.execute("DROP INDEX IF EXISTS ix_phieu_thu_coc_hoa_don_id")
    for bang, cot in bo:
        conn.execute(f"ALTER TABLE {bang} DROP COLUMN {cot}")
        da_doi.append(f"bỏ cột {bang}.{cot}")
    for sql in lenh:
        conn.execute(sql)
    return da_doi


def _bo_ncc_trung(conn) -> list[str]:
    """Phiếu trả có phiếu nhập gốc thì để trống nhà cung cấp, đọc qua phiếu nhập (thiết kế CSDL mục 12.2)."""
    lech, so = conn.execute("SELECT coalesce(sum(x.nha_cung_cap_id <> p.nha_cung_cap_id), 0), count(*) FROM phieu_xuat x"
                            " JOIN phieu_nhap p ON p.id = x.phieu_nhap_id WHERE x.nha_cung_cap_id IS NOT NULL").fetchone()
    if lech:
        raise RuntimeError(f"Chưa bỏ được nhà cung cấp ghi lặp ở phieu_xuat: {lech} phiếu trả khác nhà cung cấp của phiếu nhập gốc,"
                           " cần xem lại các phiếu này trước")
    if not so:
        return []
    khoa = _dinh_nghia(conn, "trg_phieu_xuat_khoa")       # chặn sửa phiếu đã xác nhận, đã hủy
    conn.execute("DROP TRIGGER trg_phieu_xuat_khoa")
    conn.execute("UPDATE phieu_xuat SET nha_cung_cap_id = NULL WHERE phieu_nhap_id IS NOT NULL")
    conn.execute(khoa)
    return [f"để trống nhà cung cấp ở {so} phiếu trả đã có phiếu nhập gốc"]


def con_thieu(conn) -> list[str]:
    """Các cột, ràng buộc, trigger S8, S9, S10 mà CSDL chưa có; rỗng là CSDL đã nâng cấp (nang_cap chạy trọn trong một giao dịch)."""
    cot = [f"{b}.{c}" for b, c, _ in COT_MOI if c not in _cot(conn, b)]
    cot += [f"{b}.{c} (phải bỏ)" for b, c in COT_BO if c in _cot(conn, b)]
    cot += [ma for ma, _, _ in THAM_SO_MOI if conn.execute(
        "SELECT (SELECT count(*) FROM tham_so) > 0 AND NOT EXISTS (SELECT 1 FROM tham_so WHERE ma = ?)", (ma,)).fetchone()[0]]
    cot += [bang for bang, cu, moi in CHECK_NOI if _doi_doan(bang, sql := _dinh_nghia(conn, bang), [(cu, moi)]) != sql]
    co = {r[0] for r in conn.execute("SELECT name FROM sqlite_master")}
    cot += [ten for ten in _doi_tuong_s10() if ten not in co]
    dinh_nghia = {ten: _dinh_nghia(conn, ten) for ten, _ in TRIGGER_DOI}
    return cot + [ten for ten, doan in TRIGGER_DOI if _doi_doan(ten, dinh_nghia[ten], doan) != dinh_nghia[ten]]


def nang_cap(conn) -> list[str]:
    """Đưa CSDL lên S7, S8, S9, S10. Trả danh sách thay đổi đã làm (rỗng: CSDL đã mới nhất). Lỗi giữa chừng thì trả về như cũ."""
    da_doi = []
    conn.execute("PRAGMA writable_schema = ON")
    conn.execute("BEGIN IMMEDIATE")
    try:
        for bang, cu, moi in CHECK_NOI:                  # nới CHECK: dữ liệu trên đĩa không đổi nên chỉ sửa định nghĩa
            sql = _dinh_nghia(conn, bang)
            sua = _doi_doan(bang, sql, [(cu, moi)])
            if sua != sql:
                conn.execute("UPDATE sqlite_master SET sql = ? WHERE type = 'table' AND name = ?", (sua, bang))
                da_doi.append(f"nới ràng buộc {bang}")
        if da_doi:
            conn.execute(f"PRAGMA schema_version = {conn.execute('PRAGMA schema_version').fetchone()[0] + 1}")
        for bang, cot, kieu in COT_MOI:
            if cot not in _cot(conn, bang):
                conn.execute(f"ALTER TABLE {bang} ADD COLUMN {cot} {kieu}")
                da_doi.append(f"thêm cột {bang}.{cot}")
        da_doi += _bo_cot_du(conn, "thêm cột phieu_hoan_tien.thoi_diem_chi" in da_doi)
        da_doi += _bo_ncc_trung(conn)
        for ma, gia_tri, mo_ta in THAM_SO_MOI:           # CSDL tạo mới: bảng còn trống, dữ liệu mẫu nạp sau
            if conn.execute("SELECT (SELECT count(*) FROM tham_so) > 0 AND NOT EXISTS (SELECT 1 FROM tham_so WHERE ma = ?)",
                            (ma,)).fetchone()[0]:
                conn.execute("INSERT INTO tham_so (ma, gia_tri, kieu, mo_ta) VALUES (?, ?, 'so', ?)", (ma, gia_tri, mo_ta))
                da_doi.append(f"thêm tham số {ma}")
        s7 = (cau_hinh.THU_MUC_BACKEND / "sql" / "bo-sung.sql").read_text(encoding="utf-8")
        for ten in ("trg_order_khong_mo_lai", "trg_yeu_cau_decor_da_huy"):      # CSDL tạo trước khi có S7
            if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = ?", (ten,)).fetchone():
                conn.execute(re.search(rf"CREATE TRIGGER {ten} .*?\nEND;", s7, re.S)[0])
                da_doi.append(f"thêm trigger {ten}")
        for ten, lenh in _doi_tuong_s10().items():
            if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = ?", (ten,)).fetchone():
                conn.execute(lenh)
                da_doi.append(f"thêm {ten}")
        doi = {ten: _doi_doan(ten, _dinh_nghia(conn, ten), doan) for ten, doan in TRIGGER_DOI}
        for ten in ("trg_dong_hoan_them", "trg_dong_hoan_sua"):
            sql = _dinh_nghia(conn, ten)
            doi[ten] = sql if "DON_VI_LAM_TRON" in sql else _HOAN_CU.sub(lambda m: _HOAN_MOI.format(da_tra=m[1]), sql)
            if "DON_VI_LAM_TRON" not in doi[ten]:
                raise RuntimeError(f"S8: không thấy đoạn cần đổi trong {ten}")
        for ten, sql in doi.items():
            if sql != _dinh_nghia(conn, ten):
                conn.execute(f"DROP TRIGGER {ten}")
                conn.execute(sql)
                da_doi.append(f"đổi trigger {ten}")
        loi = [r[0] for r in conn.execute("PRAGMA integrity_check") if r[0] != "ok"] \
            + [str(tuple(r)) for r in conn.execute("PRAGMA foreign_key_check")]
        if loi:
            raise RuntimeError("S8: kiểm tra CSDL sau khi đổi không đạt: " + "; ".join(loi[:5]))
        conn.execute("COMMIT")
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    finally:
        conn.execute("PRAGMA writable_schema = RESET")
    return da_doi
