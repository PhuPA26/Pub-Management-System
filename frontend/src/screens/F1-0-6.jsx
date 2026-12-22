import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chu, Nut, SoLuong, Tag, Tai, The, Tien, Trang, Truong, useLam } from "../shell";
import { ngayGio, so } from "../shell/tien";

export const meta = { screen: "F1.0.6", api: true };

/* [mã tham số, nhãn, đơn vị, gợi ý] theo nhóm hiển thị */
const NHOM = [
  ["Giờ hoạt động", [
    ["GIO_MO_CUA", "Giờ mở cửa"], ["GIO_DONG_BEP", "Giờ đóng bếp"], ["GIO_DONG_CUA", "Giờ đóng cửa", "", "24:00 là nửa đêm"],
    ["MOC_NGAY_KD", "Mốc bắt đầu ngày kinh doanh", "", "Hóa đơn trước mốc này tính cho hôm trước"], ["GIO_KHOA_DONG_QUAN", "Giờ khóa danh sách đóng quán", "", "Sau giờ này quyền tạm của danh sách đóng quán tự khóa"]]],
  ["Đặt bàn", [
    ["PHUT_GIU_DAT_BAN", "Thời gian giữ bàn sau giờ hẹn", "phút", "Quá hạn thì tự nhả bàn"], ["PHUT_GIU_PHONG_VIP_CO_COC", "Giữ phòng VIP có cọc", "phút", "Sau mốc này báo quản lý ca, không tự nhả"],
    ["PHUT_CANH_BAO_DAT_TRUOC", "Cảnh báo đặt trước", "phút"], ["GIO_KHUNG_DAT_TRUNG", "Khung chặn đặt trùng bàn", "giờ"], ["PHUT_DAT_ONLINE_TOI_THIEU", "Khách đặt online trước giờ hẹn tối thiểu", "phút"]]],
  ["Ngưỡng duyệt", [
    ["NGUONG_GIAM_GIA_QLC", "Quản lý ca duyệt giảm giá đến", "% hóa đơn", "Trên mức này chủ quán duyệt"], ["NGUONG_CHOT_CA", "Ngưỡng chênh lệch chốt ca", "đ", "Vượt thì báo chủ quán"],
    ["NGUONG_KK_TY_LE", "Chênh lệch kiểm kê cần chủ quán duyệt", "% tồn"], ["NGUONG_KK_GIA_TRI", "Hoặc giá trị chênh lệch từ", "đ giá vốn", "Dưới ngưỡng thì quản lý ca duyệt"]]],
  ["Ra món, phiên làm việc", [
    ["TY_LE_CANH_BAO_VANG", "Dòng món chuyển vàng khi đã dùng", "% thời gian chuẩn", "Quá thời gian chuẩn thì chuyển đỏ"], ["PHUT_CHO_XAC_NHAN_QR", "Báo khi QR chờ xác nhận quá", "phút"],
    ["PHUT_DI_MUON", "Tính đi muộn khi vào ca trễ quá", "phút"], ["DON_VI_LAM_TRON", "Làm tròn tiền giảm, phụ thu đến", "đ"]]],
  ["Decor phòng VIP", [
    ["TY_LE_COC_DECOR", "Tiền cọc decor", "% phí decor"], ["GIO_HUY_HOAN_COC", "Hủy trước giờ hẹn từ", "giờ", "Sớm hơn thì hoàn đủ cọc; muộn hơn quán giữ cọc"], ["PHUT_DECOR_XONG_TRUOC", "Decor xong trước giờ khách đến", "phút"]]],
];

const TEN = Object.fromEntries(NHOM.flatMap(([, x]) => x.map(([m, ten]) => [m, ten])));
const hienGt = (v) => (v != null && /^\d+(\.\d+)?$/.test(v) ? so(v) : v);

export default function ScreenF1_0_6() {
  const q = useApi(() => http.get("/quan-tri/tham-so"), []);
  const v = useApi(() => http.get("/he-thong/viec-tu-dong"), []);
  const nk = useApi(() => http.get("/quan-tri/tham-so/nhat-ky"), []);
  const [sua, setSua] = useState({});
  const [loi, setLoi] = useState({});
  const { lam, busy, tb } = useLam(() => { q.reload(); v.reload(); nk.reload(); });
  const n = Object.keys(sua).length;
  /* Gửi một lần: một ô sai thì máy chủ không lưu ô nào và trả lỗi theo từng ô */
  const luu = () => lam(async () => {
    setLoi({});
    try {
      await http.put("/quan-tri/tham-so", { dong: Object.entries(sua).map(([ma, giaTri]) => ({ ma, giaTri: String(giaTri) })) });
    } catch (e) {
      setLoi(Object.fromEntries(((e.data && e.data.chiTiet) || []).map((x) => [x.truong, x.message])));
      throw e;
    }
    setSua({});
  }, `Đã lưu ${n} tham số`);
  return (
    <Trang tieuDe="Tham số hệ thống" tb={tb} ctx="Mỗi lần sửa được ghi người sửa và giờ sửa"
      acts={<>{n > 0 && <Nut loai="text" onClick={() => { setSua({}); setLoi({}); }}>Hủy thay đổi</Nut>}<Nut loai="primary" disabled={busy || !n || Object.values(sua).some((x) => x == null || x === "")} onClick={luu}>Lưu tham số{n ? ` (${n})` : ""}</Nut></>}>
      <Tai q={q}>{(ds) => {
        const ts = Object.fromEntries(ds.map((t) => [t.ma, t]));
        const daBiet = NHOM.flatMap(([, x]) => x.map(([m]) => m));
        const khac = ds.filter((t) => !daBiet.includes(t.ma)).map((t) => [t.ma, t.moTa]);
        return (
          <div className="grid g2">
            {[...NHOM, ...(khac.length ? [["Khác", khac]] : [])].map(([ten, dong]) => (
              <The key={ten} tieuDe={ten}>
                <div className="form-grid">
                  {dong.filter(([m]) => ts[m]).map(([m, nhan, dv, goi]) => {
                    const t = ts[m], gt = sua[m] !== undefined ? sua[m] : t.kieu === "gio" ? t.giaTri : Number(t.giaTri);
                    const dat = (x) => setSua((s) => { const k = { ...s, [m]: x }; if (String(x) === t.giaTri) delete k[m]; return k; });
                    return (
                      <Truong key={m} nhan={nhan} bb c={6} loi={loi[m]} goi={[goi, t.suaLuc && `sửa ${ngayGio(t.suaLuc)}${t.nguoiSua ? " bởi " + (t.nguoiSua.hoTen || t.nguoiSua) : ""}`].filter(Boolean).join(", ")}>
                        <span className="row">
                          {t.kieu === "gio" ? <Chu gt={gt} onDoi={dat} style={{ width: 90 }} placeholder="HH:MM" /> : dv && dv.startsWith("đ") ? <Tien gt={gt} onDoi={dat} rong={120} /> : <SoLuong gt={gt} onDoi={dat} />}
                          {dv && <span className="sm muted">{dv}</span>}
                        </span>
                      </Truong>
                    );
                  })}
                </div>
              </The>
            ))}
          </div>
        );
      }}</Tai>
      <The tieuDe="Nhật ký sửa tham số" phu="50 lần sửa gần nhất">
        <Tai q={nk}>{(d) => <Bang gon ds={d.duLieu} khoa={(x, i) => i} trong="Chưa có lần sửa nào." cot={[
          { t: "Lúc", r: (x) => ngayGio(x.thoiDiem) },
          { t: "Tham số", b: 1, r: (x) => TEN[x.ma] || x.ma },
          { t: "Giá trị cũ", num: 1, r: (x) => hienGt(x.giaTriCu) },
          { t: "Giá trị mới", num: 1, r: (x) => hienGt(x.giaTriMoi) },
          { t: "Người sửa", r: (x) => x.nguoi && x.nguoi.hoTen },
        ]} />}</Tai>
      </The>
      <The tieuDe="Việc hệ thống tự chạy" phu="Máy chủ tự chạy khi đến giờ; chạy tay khi cần làm lại">
        <Tai q={v}>{(ds) => <Bang gon ds={ds} khoa="ma" cot={[
          { t: "Việc", b: 1, r: (x) => x.ten },
          { t: "Giờ chạy", r: (x) => `${x.luc}, ${x.ky === "ngay" ? "hằng ngày" : x.ky === "thang" ? "hằng tháng" : x.ky}` },
          { t: "Lần gần nhất", r: (x) => (x.lanGanNhat ? ngayGio(x.lanGanNhat.batDau) : "Chưa chạy") },
          { t: "Kết quả", r: (x) => x.lanGanNhat && <><Tag mau={x.lanGanNhat.trangThai === "Xong" ? "s-success" : undefined}>{x.lanGanNhat.trangThai}</Tag>{x.lanGanNhat.loi && <span className="sub">{x.lanGanNhat.loi}</span>}</> },
          { t: "", r: (x) => <Nut nho loai="text" disabled={busy} onClick={() => lam(() => http.post(`/he-thong/viec-tu-dong/${x.ma}/chay`, {}), "Đã chạy: " + x.ten)}>Chạy ngay</Nut> },
        ]} />}</Tai>
      </The>
    </Trang>
  );
}
