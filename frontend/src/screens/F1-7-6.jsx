import { useState } from "react";
import { Link } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chu, Dai, Icon, Kpi, Kv, Nut, Tag, Tai, The, Trang, XacNhan, useLam, useNgayKd, useScreen } from "../shell";
import { ngay, ngayGio, so } from "../shell/tien";

export const meta = { screen: "F1.7.6", api: true };
const am = (n) => (n < 0 ? "−" + so(-n) : so(n));

export default function ScreenF1_7_6() {
  const { role } = useScreen();
  const ql = role === "quanly";
  const homNay = useNgayKd();
  const [chon, setNgay] = useState("");
  const kd = chon || homNay;
  const q = useApi(() => (kd ? http.get("/bao-cao/bao-cao-ngay/" + kd) : null), [kd], 60);
  const { lam, busy, tb } = useLam(q.reload);
  const [ghi, setGhi] = useState(null);
  const [hop, setHop] = useState(false);
  const d = q.data && q.data.ngayKd === kd ? q.data : null;
  const daChot = d && d.trangThai === "Đã chốt";
  const gc = ghi != null ? ghi : (d && d.ghiChuQuanLy) || "";
  const chan = d ? d.viecConMo.filter((v) => v.chanChot && !v.xong) : [];
  return (
    <Trang tieuDe="Chốt báo cáo ngày" tb={tb} ctx={daChot ? `${d.nguoiChot.hoTen} chốt ${ngayGio(d.thoiDiemChot)}` : "Ngày kinh doanh 06:00 – 05:59 hôm sau · quản lý ca B chốt, chủ quán xem"}
      toolbar={<Chu type="date" aria-label="Ngày kinh doanh" style={{ width: 170 }} gt={kd} onDoi={(v) => { setNgay(v); setGhi(null); }} />}
      acts={<>{d && <Tag mau={daChot ? "s-success" : "s-warning"}>{d.trangThai}</Tag>}<Nut icon="printer" onClick={() => window.print()}>In, lưu PDF</Nut><Nut icon="file-spreadsheet" disabled={busy || !kd} onClick={() => lam(() => http.taiFile("/bao-cao/bao-cao-ngay/" + kd, { dinhDang: "xlsx" }))}>Xuất Excel</Nut>{ql && d && !daChot && <Nut loai="primary" icon="lock" disabled={busy || chan.length > 0} onClick={() => setHop(true)}>Chốt và khóa</Nut>}</>}>
      <Tai q={q}>{(x) => {
        const s = x.soLieu, t = x.tomTatPhu;
        return (
          <div className="split-r">
            <div className="stack-lg">
              <Kpi ds={[["Doanh thu thuần", so(s.doanhThuThuan)], ["Hóa đơn · khách", `${s.soHoaDon} · ${s.luotKhach}`], ["Chênh lệch chốt ca", am(s.chenhLechChotCa), "", s.chenhLechChotCa ? "danger-t" : ""], ["Hủy món", so(s.giaTriHuyMon)]]} />
              <The tieuDe="Doanh thu"><div className="grid g2"><Kv ds={[["Tạm tính", so(s.tamTinh)], ["Giảm giá", am(-s.giamGia)], ["Phụ thu", so(s.phuThu)], ["Phí decor", so(s.phiDecor)], ["Cọc decor bị giữ", so(s.cocBiGiu)], ["Hoàn tiền", am(-s.hoanTien)]]} /><Kv ds={[...s.theoPhuongThuc.map((p) => [p.ten, am(p.soTien)]), ...Object.entries(s.theoCa).filter(([c]) => c !== "null").map(([c, n]) => ["Ca " + c, so(n)]), ["Hủy kho", so(s.giaTriHuyKho)], ["Chênh lệch kiểm kê", am(s.giaTriChenhKiemKe)]]} /></div></The>
              <The tieuDe="Món bán chạy, tồn kho, ra món, thất thoát" lop="list">
                {[["F1.7.2", "Món bán chạy", t.monBanChay], ["F1.7.3", "Tồn kho", t.tonKho], ["F1.7.5", "Thời gian ra món", t.raMon], ["F1.7.4", "Kiểm soát thất thoát", t.thatThoat]].map(([c, n, v]) => {
                  const nd = <div className="t1">{n}<span className="muted sm">{v || "Không có gì đáng chú ý"}</span></div>;
                  return role === "chuquan" || !["F1.7.3", "F1.7.4"].includes(c) ? <Link key={c} className="li" to={screenPath(c)} style={{ display: "block", textDecoration: "none", color: "inherit" }}>{nd}</Link> : <div key={c} className="li">{nd}</div>;
                })}
              </The>
              <The tieuDe="Ghi chú của quản lý ca" chan={ql && !daChot && <Nut icon="save" disabled={busy || ghi == null} onClick={async () => { if (await lam(() => http.put(`/bao-cao/bao-cao-ngay/${kd}/ghi-chu`, { ghiChu: gc.trim() || null }), "Đã lưu ghi chú")) setGhi(null); }}>Lưu ghi chú</Nut>}>
                {ql && !daChot ? <Dai rows={4} aria-label="Ghi chú của quản lý ca" gt={gc} onDoi={setGhi} /> : <p style={{ whiteSpace: "pre-wrap" }}>{x.ghiChuQuanLy || <span className="muted">Không có ghi chú.</span>}</p>}
              </The>
              {x.ghiChuPhatSinh.length > 0 && <The tieuDe="Phát sinh sau khi chốt"><Bang gon khoa={(g, i) => i} ds={x.ghiChuPhatSinh} cot={[{ t: "Lúc", r: (g) => ngayGio(g.thoiDiem) }, { t: "Chứng từ", r: (g) => `${g.loaiChungTu} ${g.soChungTu}` }, { t: "Nội dung", r: (g) => g.noiDung }, { t: "Tính vào ngày", r: (g) => ngay(g.ngayKdPhatSinh) }]} /></The>}
            </div>
            <div className="stack-lg">
              {!daChot && <The tieuDe="Việc còn mở trước khi chốt"><div className="checklist">{x.viecConMo.map((v) => <div className="ci" key={v.ma}><Icon name={v.xong ? "check-circle-2" : "alert-triangle"} className={v.xong ? "success-t" : v.chanChot ? "danger-t" : "warning-t"} /><span className="grow">{v.moTa}{!v.xong && <span className="cap muted"> · {v.chanChot ? "phải xong mới chốt được" : "không chặn chốt"}</span>}</span></div>)}</div></The>}
              <The tieuDe="Khi bấm chốt"><ul className="sm" style={{ paddingLeft: 18, margin: 0 }}><li>Khóa số liệu của ngày; phát sinh sau đó ghi vào ngày phát sinh, kèm ghi chú ở đây.</li><li>Khóa quyền tạm của danh sách đóng quán.</li><li>Lập lại danh sách Bán chạy cho khách xem (khi đủ 7 ngày đã chốt).</li></ul></The>
            </div>
          </div>
        );
      }}</Tai>
      {hop && <XacNhan tieuDe={"Chốt báo cáo ngày " + ngay(kd)} moTa="Chốt rồi không mở lại được. Số liệu ngày này sẽ bị khóa." nut="Chốt và khóa" busy={busy} onDong={() => setHop(false)} onOk={() => lam(() => http.post(`/bao-cao/bao-cao-ngay/${kd}/chot`, { ghiChu: gc.trim() || null }), (r) => "Đã chốt." + (r.danhSachBanChay.daLap ? " Đã lập lại danh sách bán chạy." : " Danh sách bán chạy chưa lập: " + r.danhSachBanChay.lyDo + "."))} />}
    </Trang>
  );
}
