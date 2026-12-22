import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chon, Chu, CtxLine, Dai, DanhSach, Hop, Kv, Nhac, Nut, SoLuong, Tabs, Tag, Tai, The, Tim, Trang, Truong, XacNhan, phutTu, useForm, useLam, useScreen } from "../shell";
import { gio, khongDau, ngay, ngayGio } from "../shell/tien";

export const meta = { screen: "F1.1.2", api: true };
const TRANG_THAI = ["Chờ đến", "Đã nhận bàn", "Không đến", "Đã hủy", "Bị từ chối"].map((t) => [t, t]);
const KENH = ["Điện thoại", "Zalo", "Tại quầy"].map((k) => [k, k]);

export default function ScreenF1_1_2() {
  useScreen(); /* vẽ lại khi đồng hồ máy chủ về, để số phút chờ đúng */
  const [tab, setTab] = useState("dat");
  const [ngayXem, setNgay] = useState("");
  const [chon, setChon] = useState(null);
  const [hop, setHop] = useState(null);
  const [tim, setTim] = useState("");
  const [tt, setTt] = useState(null);
  const q = useApi(async () => {
    const [d, khu] = await Promise.all([http.get("/dat-ban", { ngay: ngayXem, soDong: 200 }), http.get("/khu-vuc")]);
    return { ds: d.duLieu.filter((x) => x.loaiBan !== "VIP"), khu: khu.filter((k) => k.loaiXep !== "VIP") };
  }, [ngayXem], 20);
  const { lam, busy, tb } = useLam(q.reload);
  const nhom = { dat: (x) => x.loai === "Đặt trước" && x.trangThai !== "Chờ xác nhận", online: (x) => x.trangThai === "Chờ xác nhận", cho: (x) => x.loai === "Danh sách chờ" };
  const tat = q.data ? q.data.ds : [];
  const ds = tat.filter(nhom[tab]).filter((d) => (!tt || tab === "online" || d.trangThai === tt) && khongDau(`${d.tenKhach} ${d.soPhieu}`).includes(khongDau(tim.trim())));
  const x = ds.find((d) => d.id === chon) || ds[0];
  return (
    <Trang tieuDe="Phiếu đặt bàn và danh sách chờ" tb={tb} ctx={<CtxLine extra="Bàn thường tầng 1 và sân" />}
      acts={<><Nut icon="plus" onClick={() => setHop("dat")}>Lập phiếu đặt bàn</Nut><Nut icon="user-round-plus" onClick={() => setHop("cho")}>Thêm vào danh sách chờ</Nut></>}
      toolbar={<>
        <Tabs gt={tab} onDoi={(k) => { setTab(k); setChon(null); }} ds={[["dat", "Đặt bàn", tat.filter(nhom.dat).length], ["online", "Yêu cầu online", tat.filter(nhom.online).length], ["cho", "Danh sách chờ", tat.filter(nhom.cho).length]]} />
        <span className="grow" />
        <Tim gt={tim} onDoi={setTim} goiY="Tìm tên khách, số phiếu" />
        {tab !== "online" && <Chon aria-label="Trạng thái" gt={tt} onDoi={setTt} trong="Mọi trạng thái" ds={TRANG_THAI} style={{ width: 170 }} />}
        <Chu type="date" aria-label="Ngày" gt={ngayXem} onDoi={setNgay} style={{ width: 160 }} />
      </>}>
      <Tai q={q}>{(d) => (
        <div className="split">
          <DanhSach tieuDe={tab === "cho" ? "Hết bàn hợp số khách, theo thứ tự đến" : "Theo giờ hẹn"} chon={x && x.id} onChon={setChon} trong="Không có phiếu nào." ds={ds.map((p) => ({
            k: p.id, t1: p.loai === "Danh sách chờ" ? p.tenKhach || "Khách chờ" : `${gio(p.gioHen)}, ${p.tenKhach}`,
            t2: [`${p.soKhach} khách`, p.ban && "giữ " + p.ban, p.kenh, p.loai === "Danh sách chờ" && p.trangThai === "Chờ đến" && phutTu(p.thoiDiemGui) != null && `chờ ${Math.max(0, phutTu(p.thoiDiemGui))} phút`, p.trangThai === "Chờ xác nhận" && ngay(p.gioHen)].filter(Boolean).join(", "),
            tag: <Tag mau={p.trangThai === "Chờ đến" ? "s-info" : undefined}>{p.trangThai}</Tag>,
          }))} />
          {x ? <Phieu key={x.id + x.trangThai} p={x} khu={d.khu} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chọn một phiếu ở danh sách bên trái.</div></div>}
          {hop && <Lap loai={hop} khu={d.khu} lam={lam} busy={busy} onDong={() => setHop(null)} onXong={(r) => { setTab(hop); setChon(r.id); }} />}
        </div>
      )}</Tai>
    </Trang>
  );
}

/* Bàn đủ chỗ để giữ; máy chủ kiểm trùng khung 2 giờ khi lưu (QT-BG-02) */
function ChonBan({ soKhach, khu, khuId, gt, onDoi }) {
  const b = useApi(() => http.get("/ban", { soKhach }), [soKhach]);
  const ma = khu.map((k) => k.id);
  const ds = (b.data ? b.data.duLieu : []).filter((x) => ma.includes(x.khuVuc.id) && (!khuId || x.khuVuc.id === khuId));
  return (
    <>
      <div className="tables">
        {ds.map((x) => (
          <button type="button" key={x.id} className={"tcard t-free" + (gt === x.id ? " sel" : "")} style={{ cursor: "pointer", font: "inherit", textAlign: "left" }} onClick={() => onDoi(x.id)}>
            <div className="code">{x.ma}</div><div className="seat">{x.soCho} chỗ, {x.khuVuc.ten}</div>
            {x.datTruoc && <div className="meta info-t">Có đặt {gio(x.datTruoc.gioHen)}</div>}
          </button>
        ))}
      </div>
      {b.data && !ds.length && <p className="sm muted">Không có bàn nào đủ {soKhach} chỗ.</p>}
    </>
  );
}

function Phieu({ p, khu, lam, busy }) {
  const [banId, setBan] = useState(null);
  const [hop, setHop] = useState(null);
  const u = `/dat-ban/${p.id}`;
  const choXn = p.trangThai === "Chờ xác nhận", choDen = p.trangThai === "Chờ đến";
  return (
    <The tieuDe={`${p.soPhieu}, ${p.tenKhach || "Khách chờ"}`} tag={<Tag mau={choDen ? "s-info" : undefined}>{p.trangThai}</Tag>}
      chan={choXn ? <>
        <Nut loai="danger-o" onClick={() => setHop("tu-choi")}>Từ chối yêu cầu</Nut><span className="grow" />
        <Nut loai="primary" icon="check" disabled={busy || !banId} onClick={() => lam(() => http.post(u + "/xac-nhan", { banId }), (r) => `Đã xác nhận, giữ ${r.ban}. Khách được báo.`)}>Xác nhận và giữ bàn</Nut>
      </> : choDen ? <>
        <Nut loai="danger-o" onClick={() => setHop("huy")}>{p.loai === "Danh sách chờ" ? "Khách bỏ chờ" : "Hủy đặt bàn"}</Nut>
        {p.loai === "Đặt trước" && <Nut onClick={() => setHop("khong-den")}>Khách không đến</Nut>}
        <span className="grow" />
        <Nut loai="primary" onClick={() => setHop("sua")}>Sửa phiếu</Nut>
      </> : null}>
      {choXn && <Nhac icon="calendar-check">Khách gửi từ web lúc {ngayGio(p.thoiDiemGui)}. Xác nhận hoặc từ chối thì khách được báo qua số điện thoại và trên trang đặt bàn.</Nhac>}
      <CanhBao ds={p.canhBao} />
      <div className={choXn ? "mt-4" : undefined}><Kv ds={[
        ["Số điện thoại", p.sdtKhach], ["Nguồn", p.kenh], ["Giờ hẹn", p.gioHen && `${gio(p.gioHen)} ngày ${ngay(p.gioHen)}`], ["Số khách", p.soKhach],
        ["Bàn giữ", p.ban], ["Khu mong muốn", (khu.find((k) => k.id === p.khuVucMongMuonId) || {}).ten], ["Ghi chú", p.ghiChu],
        ["Lý do từ chối", p.lyDoTuChoi], ["Hủy", p.lyDoHuy && `${p.lyDoHuy}, ${p.benHuy}, ${ngayGio(p.thoiDiemHuy)}`],
      ]} /></div>
      {choXn && <><div className="fs mt-6"><div className="fs-t">Chọn bàn giữ cho khách</div></div><ChonBan soKhach={p.soKhach} khu={khu} khuId={p.khuVucMongMuonId} gt={banId} onDoi={setBan} /></>}
      {hop === "tu-choi" && <XacNhan tieuDe="Từ chối yêu cầu đặt bàn" moTa="Khách nhận được lý do này." lyDo nut="Từ chối" nguyHiem busy={busy} onDong={() => setHop(null)} onOk={(lyDo) => lam(() => http.post(u + "/tu-choi", { lyDo }), "Đã từ chối yêu cầu")} />}
      {hop === "huy" && <XacNhan tieuDe={"Hủy " + p.soPhieu} lyDo nut="Hủy phiếu" nguyHiem busy={busy} onDong={() => setHop(null)} onOk={(lyDo) => lam(() => http.post(u + "/huy", { lyDo, benHuy: "Khách" }), "Đã hủy " + p.soPhieu)} />}
      {hop === "khong-den" && <XacNhan tieuDe="Khách không đến" moTa={`Nhả bàn ${p.ban}. Chỉ ghi được khi đã quá giờ hẹn theo thời gian giữ bàn.`} busy={busy} onDong={() => setHop(null)} onOk={() => lam(() => http.post(u + "/khong-den"), "Đã ghi khách không đến, nhả bàn")} />}
      {hop === "sua" && <Sua p={p} khu={khu} lam={lam} busy={busy} onDong={() => setHop(null)} />}
    </The>
  );
}

function CanhBao({ ds }) {
  return ds && ds.length ? <div className="mt-2"><Nhac loai="warning" icon="alert-triangle">{ds.join(". ")}.</Nhac></div> : null;
}

function Sua({ p, khu, lam, busy, onDong }) {
  const [f, dat] = useForm({ tenKhach: p.tenKhach || "", sdtKhach: p.sdtKhach || "", soKhach: p.soKhach, ngay: p.gioHen ? p.gioHen.slice(0, 10) : "", gio: gio(p.gioHen), ghiChu: p.ghiChu || "", banId: null });
  const luu = () => {
    const d = {};
    if (f.tenKhach !== (p.tenKhach || "")) d.tenKhach = f.tenKhach;
    if (f.sdtKhach !== (p.sdtKhach || "")) d.sdtKhach = f.sdtKhach;
    if (f.soKhach !== p.soKhach) d.soKhach = f.soKhach;
    if (f.ghiChu !== (p.ghiChu || "")) d.ghiChu = f.ghiChu;
    if (f.banId) d.banId = f.banId;
    const g = f.ngay ? `${f.ngay} ${f.gio}:00` : null;
    if (g && g !== p.gioHen) d.gioHen = g;
    return lam(() => http.patch(`/dat-ban/${p.id}`, d), "Đã lưu " + p.soPhieu);
  };
  return (
    <Hop rong={680} tieuDe={"Sửa " + p.soPhieu} busy={busy} onDong={onDong} onOk={luu} khoa={!(f.soKhach > 0)}>
      <div className="form-grid">
        <Truong nhan="Tên khách" c={6}><Chu gt={f.tenKhach} onDoi={dat("tenKhach")} /></Truong>
        <Truong nhan="Số điện thoại" c={6}><Chu gt={f.sdtKhach} onDoi={dat("sdtKhach")} inputMode="tel" /></Truong>
        {p.gioHen && <Truong nhan="Ngày hẹn" c={4}><Chu type="date" gt={f.ngay} onDoi={dat("ngay")} /></Truong>}
        {p.gioHen && <Truong nhan="Giờ hẹn" c={4}><Chu type="time" gt={f.gio} onDoi={dat("gio")} /></Truong>}
        <Truong nhan="Số khách" c={4}><SoLuong gt={f.soKhach} onDoi={dat("soKhach")} /></Truong>
        <Truong nhan="Ghi chú" c={12}><Dai gt={f.ghiChu} onDoi={dat("ghiChu")} /></Truong>
      </div>
      {p.loai === "Đặt trước" && <Truong nhan={`Đổi bàn (đang giữ ${p.ban})`}><ChonBan soKhach={f.soKhach || 1} khu={khu} gt={f.banId} onDoi={dat("banId")} /></Truong>}
    </Hop>
  );
}

function Lap({ loai, khu, lam, busy, onDong, onXong }) {
  const cho = loai === "cho";
  const [f, dat] = useForm({ kenh: cho ? "Tại quầy" : "Điện thoại", tenKhach: "", sdtKhach: "", soKhach: 4, ngay: "", gio: "19:00", banId: null, khuId: null, ghiChu: "" });
  const gui = async () => {
    const r = await lam(() => http.post("/dat-ban", {
      loai: cho ? "Danh sách chờ" : "Đặt trước", kenh: f.kenh, tenKhach: f.tenKhach.trim() || null, sdtKhach: f.sdtKhach.replace(/\s/g, "") || null, soKhach: f.soKhach,
      gioHen: cho ? null : `${f.ngay} ${f.gio}:00`, banId: cho ? null : f.banId, khuVucMongMuonId: f.khuId, ghiChu: f.ghiChu.trim() || null,
    }), (x) => (cho ? "Đã thêm vào danh sách chờ" : `Đã lập ${x.soPhieu}, giữ ${x.ban}`));
    if (r) onXong(r);
    return r;
  };
  return (
    <Hop rong={720} tieuDe={cho ? "Thêm vào danh sách chờ" : "Lập phiếu đặt bàn"} nut={cho ? "Thêm" : "Lập phiếu và giữ bàn"} busy={busy} onDong={onDong} onOk={gui}
      khoa={!(f.soKhach > 0) || !f.tenKhach.trim() || (!cho && (!f.ngay || !f.banId || !f.sdtKhach.trim()))}>
      <div className="form-grid">
        <Truong nhan="Tên khách" bb c={4}><Chu gt={f.tenKhach} onDoi={dat("tenKhach")} autoFocus /></Truong>
        <Truong nhan="Số điện thoại" bb={!cho} c={4}><Chu gt={f.sdtKhach} onDoi={dat("sdtKhach")} inputMode="tel" /></Truong>
        <Truong nhan="Nguồn" c={4}><Chon gt={f.kenh} onDoi={dat("kenh")} ds={KENH} /></Truong>
        {!cho && <Truong nhan="Ngày hẹn" bb c={4}><Chu type="date" gt={f.ngay} onDoi={dat("ngay")} /></Truong>}
        {!cho && <Truong nhan="Giờ hẹn" bb c={4}><Chu type="time" gt={f.gio} onDoi={dat("gio")} /></Truong>}
        <Truong nhan="Số khách" bb c={4}><SoLuong gt={f.soKhach} onDoi={(v) => { dat("soKhach")(v); dat("banId")(null); }} /></Truong>
        <Truong nhan="Khu" c={4}><Chon gt={f.khuId} onDoi={(v) => { dat("khuId")(v); dat("banId")(null); }} trong="Khu nào cũng được" ds={khu.map((k) => [k.id, k.ten])} /></Truong>
        <Truong nhan="Ghi chú" c={12}><Dai gt={f.ghiChu} onDoi={dat("ghiChu")} /></Truong>
      </div>
      {!cho && <Truong nhan="Chọn bàn giữ cho khách" bb><ChonBan soKhach={f.soKhach || 1} khu={khu} khuId={f.khuId} gt={f.banId} onDoi={dat("banId")} /></Truong>}
    </Hop>
  );
}
