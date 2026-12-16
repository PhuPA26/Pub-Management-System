import { useEffect, useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bao, Icon, Kv, Nhac, Seg, Tag, Tai, Truong, initials, useLam, useScreen } from "../shell";
import { gio, gioPhut } from "../shell/tien";

export const meta = { screen: "F1.6.6", frame: "kiosk", api: true };

export default function ScreenF1_6_6() {
  const { day, time } = useScreen();
  const [kieu, setKieu] = useState("vao");
  const [u, setU] = useState("");
  const [p, setP] = useState("");
  const [kq, setKq] = useState(null);
  const [con, setCon] = useState(0);
  const q = useApi(() => http.get("/nhan-vien/cham-cong/vua-cham"), [], 60);
  const { lam, busy, tb } = useLam(q.reload);
  useEffect(() => {
    if (!kq) return;
    if (con <= 0) { setKq(null); return; }
    const t = setTimeout(() => setCon((n) => n - 1), 1000);
    return () => clearTimeout(t);
  }, [kq, con]);
  const cham = async (e) => {
    e.preventDefault();
    const r = await lam(() => http.post("/nhan-vien/cham-cong", { tenDangNhap: u.trim(), maPin: p, kieu }));
    setP("");
    if (r) { setU(""); setKq(r); setCon(10); }
  };
  const loi = kq && (kq.diMuonPhut || kq.veSomPhut);
  return (
    <div className="tab-body">
      <div className="grid" style={{ gridTemplateColumns: "1fr 1fr", gap: 24, alignItems: "stretch", minHeight: 640 }}>
        <div className="card"><div className="card-b" style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", height: "100%", textAlign: "center" }}>
          <div style={{ fontSize: 88, lineHeight: 1, fontWeight: 800, color: "var(--brand-700)" }}>{time}</div>
          <div className="muted mt-2">Giờ hệ thống · {day}</div>
          <div className="mt-6"><Seg gt={kieu} onDoi={setKieu} ds={[["vao", "Chấm vào"], ["ra", "Chấm ra"]]} /></div>
          <form className="stack mt-6" style={{ width: "100%", maxWidth: 360, textAlign: "left" }} onSubmit={cham} autoComplete="off">
            <Truong nhan="Tên đăng nhập" bb><input className="input" aria-label="Tên đăng nhập" value={u} onChange={(e) => setU(e.target.value)} /></Truong>
            <Truong nhan="Mã PIN" bb><input className="input" aria-label="Mã PIN" type="password" inputMode="numeric" autoComplete="off" value={p} onChange={(e) => setP(e.target.value)} /></Truong>
            <button type="submit" className="btn btn-primary btn-block btn-lg" disabled={busy || !u.trim() || !p}><Icon name="fingerprint" />{kieu === "vao" ? "Chấm vào" : "Chấm ra"}</button>
          </form>
          <p className="hint mt-4">Chấm bằng tài khoản riêng, theo giờ hệ thống; không sửa được giờ tại máy.</p>
        </div></div>
        <div className="stack-lg">
          {kq ? <div className="card" style={{ border: `2px solid var(--${loi ? "warning" : "success"}-line)` }}><div className="card-b">
            <div className="row between"><h2>{kq.nhanVien.hoTen}</h2><Tag mau={loi ? "s-warning" : "s-success"}>{kq.diMuonPhut ? `Đi muộn ${kq.diMuonPhut} phút` : kq.veSomPhut ? `Về sớm ${kq.veSomPhut} phút` : "Đã chấm"}</Tag></div>
            <div className="mt-3"><Kv ds={[["Ca", `Ca ${kq.ca.ma} · ${kq.ca.gioBatDau}–${kq.ca.gioKetThuc}${kq.ca.khuVuc ? " · " + kq.ca.khuVuc : ""}`], [kq.kieu === "vao" ? "Chấm vào" : "Chấm ra", kq.gio], ["Giờ công", gioPhut(kq.gioCongPhut)]]} /></div>
            <p className="sm mt-3">{kq.thongDiep}</p><p className="cap muted mt-2">Màn quay về sau {con} giây.</p>
          </div></div> : <div className="card"><div className="card-b muted">Mời nhân viên tiếp theo chấm công.</div></div>}
          <div className="card"><div className="card-h"><h3>Vừa chấm</h3></div><div className="card-b"><Tai q={q}>{(d) => <div className="checklist sm">
            {d.duLieu.map((x, i) => <div className="ci" key={i}><span className="avatar">{initials(x.hoTen)}</span><span className="grow"><b>{x.hoTen}</b> · {x.kieu === "vao" ? "vào" : "ra"} {gio(x.gio)}</span><Tag mau={/muộn/.test(x.nhan) ? "s-warning" : x.kieu === "vao" ? "s-success" : "s-neutral"}>{x.nhan}</Tag></div>)}
            {!d.duLieu.length && <span className="muted">Chưa có ai chấm trong ngày.</span>}
          </div>}</Tai></div></div>
          <Nhac>Quên chấm thì báo quản lý ca bổ sung có lý do.</Nhac>
        </div>
      </div>
      <Bao tb={tb && !tb.ok ? tb : null} />
    </div>
  );
}
