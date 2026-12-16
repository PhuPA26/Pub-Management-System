import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, CtxLine, Nut, Tag, Tai, Tim, Trang, XacNhan, useLam, useScreen } from "../shell";
import { inThucDon, ngayGio } from "../shell/tien";

export const meta = { screen: "F1.3.5", api: true };
const sapHet = (m) => m.trangThai === "Đang bán" && m.soPhanConBan != null && m.soPhanConBan <= 5;

export default function ScreenF1_3_5() {
  const { role } = useScreen();
  const [loc, setLoc] = useState("chu-y");
  const [tim, setTim] = useState("");
  const [hoi, setHoi] = useState(null);
  const q = useApi(() => http.get("/thuc-don/tinh-trang-ban"), [], 15);
  const { lam, busy, tb } = useLam(q.reload);
  const tat = q.data ? q.data.duLieu : [];
  const ngung = tat.filter((m) => m.trangThai === "Tạm ngưng"), sap = tat.filter(sapHet);
  const tk = tim.trim().toLowerCase();
  const ds = (tk || loc === "tat" ? tat : loc === "ngung" ? ngung : loc === "sap" ? sap : [...ngung, ...sap]).filter((m) => (m.ma + " " + m.ten).toLowerCase().includes(tk));
  const sua = role === "quanly" || role === "beptruong";
  return (
    <Trang tieuDe="Tình trạng bán của món" tb={tb} ctx={<CtxLine extra={q.data && `${q.data.demTheo["Đang bán"]} đang bán · ${q.data.demTheo["Tạm ngưng"]} tạm ngưng`} />}
      acts={<Nut icon="printer" disabled={busy} onClick={async () => { const d = await lam(() => http.get("/thuc-don/thuc-don-dang-ban")); if (d) inThucDon(d); }}>In thực đơn đang bán</Nut>}
      toolbar={<><Tim gt={tim} onDoi={setTim} goiY="Tìm món" /><Chips gt={loc} onDoi={setLoc} ds={[["chu-y", "Cần chú ý", ngung.length + sap.length], ["ngung", "Tạm ngưng", ngung.length], ["sap", "Sắp hết (≤ 5 phần)", sap.length], ["tat", "Tất cả", tat.length]]} /></>}>
      <Tai q={q}>{() => <Bang khoa="monId" ds={ds} trong="Không có món nào cần chú ý." lop={(m) => (m.tuDong && m.trangThai === "Tạm ngưng" ? "bad" : "")} cot={[
        { t: "Món", b: 1, r: (m) => `${m.ma} ${m.ten}` }, { t: "Trạm", r: (m) => m.noiCheBien }, { t: "Số phần còn bán", num: 1, r: (m) => (m.soPhanConBan == null ? "Không giới hạn" : <span className={sapHet(m) ? "warning-t b" : undefined}>{m.soPhanConBan}</span>) },
        { t: "Tình trạng", r: (m) => <Tag>{m.trangThai}</Tag> }, { t: "Lý do tạm ngưng", r: (m) => m.lyDoTamNgung || <span className="muted">—</span> }, { t: "Từ", r: (m) => m.trangThai === "Tạm ngưng" && ngayGio(m.tuLuc) },
        { t: "", num: 1, r: (m) => m.trangThai === "Đang bán" ? sua && <Nut nho loai="text" onClick={() => setHoi(m)}>Tạm ngưng</Nut> : m.tuDong ? <span className="sm muted">Tự mở khi có tồn</span> : sua && <Nut nho disabled={busy || !m.duocMoBanLai} onClick={() => lam(() => http.post(`/thuc-don/mon/${m.monId}/mo-ban-lai`), "Đã mở bán lại " + m.ten)}>Mở bán lại</Nut> },
      ]} />}</Tai>
      <p className="hint">Số phần còn bán = tồn khả dụng ÷ định mức. Món tạm ngưng do hết tồn hoặc lô hết hạn không mở bán tay được.</p>
      {hoi && <XacNhan tieuDe={`Tạm ngưng ${hoi.ten} trong ca?`} moTa="Phục vụ và khách thấy nhãn HẾT ngay. Các dòng đã gửi vẫn được làm tiếp." lyDo nut="Tạm ngưng món" nguyHiem busy={busy} onDong={() => setHoi(null)} onOk={(lyDo) => lam(() => http.post(`/thuc-don/mon/${hoi.monId}/tam-ngung`, { lyDo }), "Đã tạm ngưng " + hoi.ten)} />}
    </Trang>
  );
}
