import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chon, Kpi, Nut, Tag, Tai, The, Trang, useKy, useLam } from "../shell";
import { so } from "../shell/tien";

export const meta = { screen: "F1.7.1", api: true };
const am = (n) => (n < 0 ? "−" + so(-n) : so(n));
const trieu = (n) => (n / 1e6).toLocaleString("vi-VN", { maximumFractionDigits: 1 });
const CHI_TIEU = [["tamTinh", "Tạm tính"], ["giamGia", "Giảm giá"], ["phuThu", "Phụ thu"], ["phiDecor", "Phí decor"], ["cocBiGiu", "Cọc decor bị giữ"], ["hoanTien", "Hoàn tiền"]];

export default function ScreenF1_7_1() {
  const ky = useKy();
  const [khu, setKhu] = useState(null);
  const kv = useApi(() => http.get("/khu-vuc"), []);
  const th = { ...ky.q, khuVucId: khu };
  const q = useApi(() => (ky.q ? http.get("/bao-cao/doanh-thu", th) : null), [ky.khoa, khu]);
  /* Doanh thu từng khu: cùng kỳ, lọc lần lượt từng khu */
  const theoKhu = useApi(async () => (ky.q && kv.data ? Promise.all(kv.data.map(async (k) => [k.ten, (await http.get("/bao-cao/doanh-thu", { ...ky.q, khuVucId: k.id, soSanh: false })).tongQuan.doanhThuThuan])) : null), [ky.khoa, kv.data]);
  const { lam, busy, tb } = useLam();
  const chot = q.data ? Object.entries(q.data.trangThaiChot) : [];
  return (
    <Trang tieuDe="Báo cáo doanh thu" tb={tb} ctx="Doanh thu thuần theo ngày kinh doanh (06:00 – 05:59 hôm sau)"
      acts={<><Nut icon="printer" onClick={() => window.print()}>In</Nut><Nut icon="file-spreadsheet" disabled={busy || !ky.q} onClick={() => lam(() => http.taiFile("/bao-cao/doanh-thu", { ...th, dinhDang: "xlsx" }))}>Xuất Excel</Nut></>}
      toolbar={<>{ky.o}<Chon aria-label="Khu vực" style={{ width: 180 }} gt={khu} trong="Mọi khu vực" onDoi={setKhu} ds={(kv.data || []).map((k) => [k.id, k.ten])} /><span className="grow" />{q.data && <Tag mau={chot.length ? "s-success" : "s-neutral"}>{chot.length === 1 ? chot[0][1] : chot.length ? `${chot.length} ngày đã chốt` : "Chưa chốt"}</Tag>}</>}>
      {q.loading && <p className="hint" role="status" aria-busy="true">Đang tải báo cáo…</p>}
      <Tai q={q} nhac={ky.nhac}>{(d) => {
        const t = d.tongQuan, tong = d.theoPhuongThuc.reduce((s, p) => s + p.soTien, 0);
        const ca = d.theoCa.filter((c) => c.ca);
        const gt = (c, k) => (k === "phuThu" ? c.phuThuPhongRieng + c.phuThuNgayLe : c[k] || 0);
        const dinh = Math.max(1, ...d.theoKhungGio.flatMap((k) => [k.ky, k.kySoSanh]));
        const khuMax = Math.max(1, ...((theoKhu.data || []).map((k) => k[1])));
        return (
          <>
            <Kpi ds={[
              ["Doanh thu thuần", so(t.doanhThuThuan), t.tangGiamPhanTram != null ? `${t.tangGiamPhanTram >= 0 ? "▲" : "▼"} ${Math.abs(t.tangGiamPhanTram).toLocaleString("vi-VN")}% so với ${so(t.doanhThuThuanKySoSanh)} (${d.kySoSanh.nhan})` : d.kySoSanh ? `${d.kySoSanh.nhan}: chưa có số liệu${khu ? "" : ", chênh " + (t.doanhThuThuan > 0 ? "+" : "") + am(t.doanhThuThuan)}` : ""],
              ["Số hóa đơn", t.soHoaDon, Object.entries(t.soHoaDonTheoCa).map(([c, n]) => `Ca ${c} ${n}`).join(", ")],
              ["Lượt khách", t.luotKhach, t.binhQuanKhach ? `Bình quân ${so(t.binhQuanKhach)} đ/khách` : ""],
              ["Giảm giá", so(t.giamGia), `Chương trình, voucher ${so(t.giamTheoChuongTrinh)}, ngoài ${so(t.giamNgoaiChuongTrinh)}`],
            ]} />
            {d.ghiChu && <p className="hint">{d.ghiChu}.</p>}
            <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.4fr) minmax(0,1fr)" }}>
              <div className="tbl-wrap"><table className="tbl"><thead><tr><th>Chỉ tiêu (đồng)</th>{ca.map((c) => <th className="num" key={c.ca}>Ca {c.ca}</th>)}<th className="num">Cả kỳ</th></tr></thead>
                <tbody>{CHI_TIEU.map(([k, n]) => <tr key={k}><td>{n}</td>{ca.map((c) => <td className="num" key={c.ca}>{am(gt(c, k))}</td>)}<td className="num">{am(d.caNgay[k])}</td></tr>)}</tbody>
                <tfoot><tr><td>Doanh thu thuần</td>{ca.map((c) => <td className="num" key={c.ca}>{am(c.doanhThuThuan)}</td>)}<td className="num">{am(d.caNgay.doanhThuThuan)}</td></tr></tfoot></table></div>
              <The tieuDe="Theo phương thức thanh toán">
                {d.theoPhuongThuc.map((p) => <div className="hbar" key={p.ma}><span>{p.ten}{p.daTruHoan ? <span className="cap muted"> (đã trừ hoàn {so(p.daTruHoan)})</span> : null}</span><span className="tr"><i style={{ width: `${tong ? Math.max(0, (p.soTien / tong) * 100) : 0}%` }} /></span><span className="right b">{am(p.soTien)}</span></div>)}
                {!d.theoPhuongThuc.length && <p className="muted">Chưa có khoản thu nào trong kỳ.</p>}
                <div className="divider" /><div className="row between b"><span>Cộng</span><span>{am(tong)}</span></div>
              </The>
            </div>
            <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.4fr) minmax(0,1fr)" }}>
              <div className="card"><div className="card-h"><h3>Theo khung giờ (triệu đồng)</h3><div className="legend"><span>{d.ky.nhan}</span>{d.kySoSanh && <span className="prev">{d.kySoSanh.nhan}</span>}</div></div><div className="card-b">
                <div className="row" style={{ alignItems: "stretch", gap: 8 }}><div className="bars-y"><span>{trieu(dinh)}</span><span>{trieu(dinh / 2)}</span><span>0</span></div>
                  <div className="bars grow">{d.theoKhungGio.map((k) => [<div key={k.khung + "t"} className="b prev" style={{ height: (k.kySoSanh / dinh) * 100 + "%" }} title={`${k.khung} giờ, kỳ trước: ${so(k.kySoSanh)} đ`} />, <div key={k.khung} className="b" style={{ height: (k.ky / dinh) * 100 + "%" }} title={`${k.khung} giờ: ${so(k.ky)} đ`}>{k.ky > 0 && <span className="bars-v">{trieu(k.ky)}</span>}</div>])}</div></div>
                <div className="bars-x" style={{ marginLeft: 42 }}>{d.theoKhungGio.map((k) => <span key={k.khung}>{k.khung}</span>)}</div>
              </div></div>
              <The tieuDe="Theo khu vực"><Tai q={theoKhu}>{(ds) => <>{ds.map(([n, v]) => <div className="hbar" key={n}><span>{n}</span><span className="tr"><i style={{ width: `${(v / khuMax) * 100}%` }} /></span><span className="right b">{so(v)}</span></div>)}</>}</Tai><p className="hint mt-3">Đã trừ giảm giá và hoàn tiền của hóa đơn trong khu.</p></The>
            </div>
          </>
        );
      }}</Tai>
    </Trang>
  );
}
