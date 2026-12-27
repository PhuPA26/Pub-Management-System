import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chips, Chu, Dai, DanhSach, Hop, Nhac, Nut, SoLuong, Tag, Tai, The, Tien, Trang, Truong, XacNhan, useForm, useLam, useScreen } from "../shell";
import { ngay, ngayGio, so, tien } from "../shell/tien";

export const meta = { screen: "F1.5.9", api: true };
const am = (n) => (n < 0 ? "−" + so(-n) : so(n));

export default function ScreenF1_5_9() {
  const { role } = useScreen();
  const [ngayKd, setNgay] = useState("");
  const [chon, setChon] = useState(null);
  const [tt, setTt] = useState("");
  const [xt, setXt] = useState(0);
  const q = useApi(async () => {
    const [ds, ca] = await Promise.all([http.get("/chot-ca", { ngayKd }), role === "thungan" ? http.get("/chot-ca/xem-truoc").catch(() => null) : null]);
    return { ds, ca };
  }, [ngayKd, role, xt]);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu chốt ca thu ngân" tb={tb} ctx="Thu ngân đếm tiền và gửi phiếu; quản lý ca đếm lại rồi xác nhận nhận bàn giao" toolbar={<><Chu type="date" aria-label="Ngày kinh doanh" gt={ngayKd} onDoi={(v) => { setNgay(v); setChon(null); }} style={{ width: 160 }} /><Chips gt={tt} onDoi={(v) => { setTt(v); setChon(null); }} ds={[["", "Tất cả"], ["Chờ nhận", "Chờ nhận"], ["Trả lại", "Trả lại"], ["Đã nhận", "Đã nhận"]]} /></>}>
      {role !== "thungan" && <DauCa ngayKd={ngayKd} lam={lam} busy={busy} />}
      <Tai q={q}>{({ ds: tatCa, ca }) => {
        const ds = tatCa.filter((x) => !tt || x.trangThai === tt);
        const moi = ca && !ca.daChot;
        const c = chon === null ? (moi ? null : ds[ds.length - 1]) : ds.find((x) => x.id === chon);
        return (
          <div className="split">
            <DanhSach trong="Chưa có phiếu chốt ca trong ngày." chon={c ? c.id : "moi"} onChon={(k) => setChon(k === "moi" ? -1 : k)} ds={[...(moi ? [{ k: "moi", t1: "Chốt ca của tôi", tag: <Tag mau="s-warning">Chưa chốt</Tag>, t2: `Ngày kinh doanh ${ngay(ca.ngayKd)}, ${ca.soHoaDon} hóa đơn` }] : []),
              ...ds.map((x) => ({ k: x.id, t1: x.soPhieu, tag: <Tag>{x.trangThai}</Tag>, t2: `${x.thuNgan.hoTen}, ${x.soHoaDon} hóa đơn${x.chenhLech ? ", lệch " + am(x.chenhLech) : ""}` }))]} />
            {c ? <Phieu key={c.id + c.trangThai} c={c} role={role} lam={lam} busy={busy} /> : moi ? <Chot lam={lam} busy={busy} onXong={(r) => { setChon(r.id); setXt(xt + 1); }} /> : <div className="card"><div className="card-b muted">Chưa có phiếu chốt ca.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

/* Quản lý ca giao tiền đầu ca, thu ngân xác nhận ở phiếu chốt ca (QT-HD-07) */
function DauCa({ ngayKd, lam, busy }) {
  const q = useApi(() => http.get("/tien-dau-ca", { ngayKd }), [ngayKd], 20);
  const [hop, setHop] = useState(null);
  const luu = async () => { const r = await lam(() => http.put(`/tien-dau-ca/${hop.phanCaId}`, { soTien: hop.so }), `Đã giao ${tien(hop.so)} cho ${hop.thuNgan.hoTen}, chờ xác nhận`); q.reload(); return r; };
  return (
    <The tieuDe="Tiền đầu ca" phu="Quản lý ca giao tiền lẻ, thu ngân đếm rồi xác nhận. Phiếu chốt ca lấy số này">
      <Tai q={q}>{(ds) => ds.length ? <div className="stack">{ds.map((x) => (
        <div className="row between wrap" key={x.phanCaId}><span><b>{x.thuNgan.hoTen}</b>, ca {x.ca}</span>
          <span className="row">{x.soTien != null && <b>{tien(x.soTien)}</b>}
            <Tag mau={x.thoiDiemXacNhan ? "s-success" : x.soTien != null ? "s-warning" : "s-neutral"}>{x.thoiDiemXacNhan ? "Đã xác nhận" : x.soTien != null ? "Chờ xác nhận" : "Chưa giao"}</Tag>
            {!x.thoiDiemXacNhan && !x.daChot && <Nut nho disabled={busy} onClick={() => setHop({ ...x, so: x.soTien })}>{x.soTien != null ? "Sửa số" : "Giao tiền"}</Nut>}</span></div>
      ))}</div> : <span className="muted">Không có ca thu ngân nào trong ngày.</span>}</Tai>
      {hop && <Hop tieuDe={`Giao tiền đầu ca cho ${hop.thuNgan.hoTen}`} nut="Giao tiền" busy={busy} khoa={hop.so == null} onDong={() => setHop(null)} onOk={luu}>
        <Truong nhan="Số tiền giao" bb goi="Két không có tiền lẻ thì nhập 0"><Tien gt={hop.so} onDoi={(v) => setHop({ ...hop, so: v })} /></Truong>
      </Hop>}
    </The>
  );
}

/* Bảng số hệ thống và số đếm được; nhap(dong) trả ô nhập hoặc số đã ghi */
function Bang({ dong, dauCa, thuc, nhap }) {
  const gopTm = dong.find((d) => d.ma === "TM");
  const chenh = (d) => (thuc(d) == null ? null : thuc(d) - d.soHeThong);
  return (
    <div className="tbl-wrap"><table className="tbl">
      <thead><tr><th>Chỉ tiêu</th><th className="num">Số hệ thống</th><th className="num">Thực tế</th><th className="num">Chênh lệch</th></tr></thead>
      <tbody>
        <tr><td>Tiền đầu ca</td><td className="num">{so(dauCa)}</td><td /><td /></tr>
        {gopTm && [["Tiền mặt thu theo hóa đơn", gopTm.thuHoaDon], ["Tiền mặt hoàn cho khách", -gopTm.hoanTien], ["Thu cọc decor bằng tiền mặt", gopTm.thuCoc], ["Hoàn cọc decor bằng tiền mặt", -gopTm.hoanCoc]].map(([t, n]) => <tr key={t}><td>{t}</td><td className="num">{am(n)}</td><td /><td /></tr>)}
        {dong.map((d) => { const x = chenh(d); return (
          <tr key={d.ma} className={x ? "bad" : undefined}><td className="b">{d.ma === "TM" ? "Tiền mặt phải có trong két" : d.ten + " (gồm cọc thu, hoàn)"}</td><td className="num b">{so(d.soHeThong)}</td><td className="num">{nhap(d)}</td><td className={"num" + (x ? " danger-t b" : "")}>{x == null ? "" : am(x)}</td></tr>
        ); })}
      </tbody>
    </table></div>
  );
}

const MENH_GIA = [500000, 200000, 100000, 50000, 20000, 10000, 5000, 2000, 1000];
function DemTien({ onOk, onDong }) {
  const [n, setN] = useState({});
  const tong = MENH_GIA.reduce((s, m) => s + m * (n[m] || 0), 0);
  return (
    <Hop tieuDe="Đếm tiền theo mệnh giá" nut={"Dùng " + tien(tong)} onDong={onDong} onOk={() => { onOk(tong); return true; }}>
      {MENH_GIA.map((m) => <div className="row between" key={m}><span>{so(m)}</span><span className="row"><SoLuong nho gt={n[m]} aria-label={"Số tờ " + so(m)} onDoi={(v) => setN({ ...n, [m]: v })} /><span className="num" style={{ width: 110 }}>{so(m * (n[m] || 0))}</span></span></div>)}
    </Hop>
  );
}

function useDem(dong) {
  const [thuc, setThuc] = useState({});
  const [dem, setDem] = useState(false);
  const gt = (d) => (d.ma in thuc ? thuc[d.ma] : d.ma === "TM" ? null : d.soHeThong);
  return {
    gt, dem, setDem, datTm: (v) => setThuc((s) => ({ ...s, TM: v })),
    nhap: (d) => <Tien nho rong={140} aria-label={"Thực tế " + d.ten} gt={gt(d)} onDoi={(v) => setThuc((s) => ({ ...s, [d.ma]: v }))} />,
    du: dong.every((d) => gt(d) != null), lech: dong.some((d) => gt(d) != null && gt(d) !== d.soHeThong),
    body: () => Object.fromEntries(dong.map((d) => [d.ma, gt(d)])),
  };
}

function Chot({ lam, busy, onXong }) {
  const [f, dat] = useForm({ lyDo: "" });
  const q = useApi(() => http.get("/chot-ca/xem-truoc"), []);
  const dong = q.data ? q.data.dong : [];
  const d = useDem(dong);
  const gui = async () => { const r = await lam(() => http.post("/chot-ca", { soThucTe: d.body(), lyDoChenhLech: f.lyDo.trim() || null }), (x) => `Đã gửi ${x.soPhieu}, chờ quản lý ca nhận`); if (r) onXong(r); };
  return (
    <Tai q={q}>{(x) => { const nhan = x.dauCa ? !!x.dauCa.thoiDiemXacNhan : !x.canTienDauCa; return (
      <The tieuDe={"Chốt ca ngày kinh doanh " + ngay(x.ngayKd)} phu={`${x.soHoaDon} hóa đơn đã thanh toán`} chan={<><span className="grow" /><Nut loai="primary" icon="send" disabled={busy || !nhan || !d.du || (d.lech && !f.lyDo.trim())} onClick={gui}>Gửi phiếu chốt ca</Nut></>}>
        {x.dauCa && !nhan && <div className="banner b-warning"><div className="grow">{x.dauCa.nguoiGiao.hoTen} giao tiền đầu ca {tien(x.dauCa.soTien)}, lúc {ngayGio(x.dauCa.thoiDiemGiao)}. Đếm đủ rồi mới xác nhận; thiếu thì báo quản lý ca sửa lại.</div>
          <Nut nho loai="primary" icon="check" disabled={busy} onClick={async () => { await lam(() => http.post(`/tien-dau-ca/${x.phanCaId}/xac-nhan`, { soTien: x.dauCa.soTien }), "Đã xác nhận tiền đầu ca"); q.reload(); }}>Đã nhận đủ {tien(x.dauCa.soTien)}</Nut></div>}
        {!x.dauCa && !nhan && <Nhac loai="warning" icon="alert-triangle">Quản lý ca chưa giao tiền đầu ca nên chưa chốt ca được. Két không có tiền lẻ thì quản lý ca giao số 0.</Nhac>}
        {x.dauCa && nhan && <p className="sm muted">Tiền đầu ca {tien(x.dauCa.soTien)} do {x.dauCa.nguoiGiao.hoTen} giao, bạn xác nhận lúc {ngayGio(x.dauCa.thoiDiemXacNhan)}.</p>}
        <div className="mt-4"><Bang dong={x.dong} dauCa={x.tienDauCa} thuc={d.gt} nhap={d.nhap} /></div>
        <Nut nho loai="text" icon="calculator" onClick={() => d.setDem(true)}>Đếm tiền theo mệnh giá</Nut>
        {d.lech && <div className="mt-4"><Truong nhan="Lý do chênh lệch" bb><Dai gt={f.lyDo} onDoi={dat("lyDo")} /></Truong></div>}
        {d.dem && <DemTien onDong={() => d.setDem(false)} onOk={d.datTm} />}
      </The>
    ); }}</Tai>
  );
}

function Phieu({ c, role, lam, busy }) {
  const [tra, setTra] = useState(false);
  const [lyDo, setLyDo] = useState(c.lyDoChenhLech || "");
  const d = useDem(c.dong);
  const suaLai = c.trangThai === "Trả lại" && role === "thungan";
  const nhan = c.trangThai === "Chờ nhận" && role !== "thungan";
  const thuc = suaLai ? d.gt : (x) => x.soThucTe;
  return (
    <The tieuDe={c.soPhieu} phu={`Thu ngân ${c.thuNgan.hoTen}, ${c.soHoaDon} hóa đơn, gửi ${ngayGio(c.thoiDiemChot)}${c.thoiDiemNhan ? ", nhận " + ngayGio(c.thoiDiemNhan) : ""}`} tag={<Tag>{c.trangThai}</Tag>}
      chan={<><Nut icon="printer" onClick={() => window.print()}>In phiếu</Nut><span className="grow" />
        {nhan && <><Nut loai="text" disabled={busy} onClick={() => setTra(true)}>Trả lại thu ngân đếm lại</Nut><Nut loai="primary" icon="check" disabled={busy} onClick={() => lam(() => http.post(`/chot-ca/${c.id}/nhan`), "Đã nhận bàn giao " + c.soPhieu)}>Xác nhận nhận bàn giao</Nut></>}
        {suaLai && <Nut loai="primary" icon="send" disabled={busy || !d.du || (d.lech && !lyDo.trim())} onClick={() => lam(() => http.put(`/chot-ca/${c.id}`, { soThucTe: d.body(), lyDoChenhLech: lyDo.trim() || null }), "Đã gửi lại " + c.soPhieu)}>Gửi lại phiếu</Nut>}
        {c.trangThai === "Chờ nhận" && role === "thungan" && <span className="sm muted">Chờ quản lý ca đếm lại và xác nhận.</span>}</>}>
      {c.trangThai === "Trả lại" && c.traLai && <div className="banner b-warning" style={{ marginBottom: 16 }}><div className="grow">Trả lại: {c.traLai.lyDo}</div></div>}
      <Bang dong={c.dong} dauCa={c.tienDauCa} thuc={thuc} nhap={suaLai ? d.nhap : (x) => so(x.soThucTe)} />
      {suaLai && <><Nut nho loai="text" icon="calculator" onClick={() => d.setDem(true)}>Đếm tiền theo mệnh giá</Nut>{d.lech && <Truong nhan="Lý do chênh lệch" bb><Dai gt={lyDo} onDoi={setLyDo} /></Truong>}{d.dem && <DemTien onDong={() => d.setDem(false)} onOk={d.datTm} />}</>}
      {!suaLai && c.lyDoChenhLech && <p className="mt-4"><b>Lý do chênh lệch:</b> {c.lyDoChenhLech}</p>}
      {c.chenhLech !== 0 && <div className="mt-4"><Nhac loai="warning" icon="alert-triangle">Chênh lệch tiền mặt {am(c.chenhLech)} đ. {c.daBaoChuQuan ? "Vượt ngưỡng nên đã báo chủ quán." : "Dưới ngưỡng báo chủ quán, vẫn hiện trên báo cáo kiểm soát."}</Nhac></div>}
      {tra && <XacNhan tieuDe={"Trả lại " + c.soPhieu} lyDo nut="Trả lại" busy={busy} onDong={() => setTra(false)} onOk={(x) => lam(() => http.post(`/chot-ca/${c.id}/tra-lai`, { lyDo: x }), "Đã trả lại để đếm lại")} />}
    </The>
  );
}
