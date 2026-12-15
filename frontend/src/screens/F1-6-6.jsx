import { useEffect, useState } from "react";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-6.html */
export const meta = { screen: "F1.6.6", frame: "kiosk", day: "Thứ Bảy 14/11/2026", time: "16:12" };

export default function ScreenF1_6_6() {
  /* Kết quả chấm hiện 10 giây rồi màn tự quay về form trống cho người tiếp theo (CN-58) */
  const [kieu, setKieu] = useState("vao");
  const [hien, setHien] = useState(true);
  const [con, setCon] = useState(10);
  const [lan, setLan] = useState(0);
  const [u, setU] = useState("nam.tv");
  const [p, setP] = useState("");
  useEffect(() => {
    if (!hien) return;
    if (con <= 0) { setHien(false); setU(""); setP(""); return; }
    const t = setTimeout(() => setCon((n) => n - 1), 1000);
    return () => clearTimeout(t);
  }, [hien, con]);
  const cham = (e) => { e.preventDefault(); if (!u.trim() || !p) return; setLan((n) => n + 1); setHien(true); setCon(10); setP(""); };
  return (
    <>
      <div className="tab-body">
        <div
          className="grid"
          style={{ gridTemplateColumns: "1fr 1fr", gap: "24px", alignItems: "stretch", minHeight: "640px" }}
        >
          <div className="card">
            <div
              className="card-b"
              style={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                height: "100%",
                textAlign: "center",
              }}
            >
              <div style={{ fontSize: "88px", lineHeight: "1", fontWeight: "800", color: "var(--brand-700)" }}>
                16:12
              </div>
              <div className="muted mt-2">Giờ hệ thống · Thứ Bảy 14/11/2026</div>
              <div className="seg mt-6">
                <button type="button" className={kieu === "vao" ? "on" : undefined} aria-pressed={kieu === "vao"} onClick={() => setKieu("vao")}>Chấm vào</button>
                <button type="button" className={kieu === "ra" ? "on" : undefined} aria-pressed={kieu === "ra"} onClick={() => setKieu("ra")}>Chấm ra</button>
              </div>
              <form className="stack mt-6" style={{ width: "100%", maxWidth: "360px", textAlign: "left" }} onSubmit={cham}>
                <div className="field">
                  <label>
                    Tên đăng nhập <span className="req">*</span>
                  </label>
                  <input className="input" value={u} onChange={(e) => setU(e.target.value)} />
                </div>
                <div className="field">
                  <label>
                    Mật khẩu <span className="req">*</span>
                  </label>
                  <input type="password" className="input" placeholder="••••••" value={p} onChange={(e) => setP(e.target.value)} />
                </div>
                <button className="btn btn-primary btn-block btn-lg" type="submit" disabled={!u.trim() || !p}>
                  <Icon name="fingerprint" />
                  {kieu === "vao" ? "Chấm vào" : "Chấm ra"}
                </button>
              </form>
              <p className="hint mt-4">Chấm bằng tài khoản riêng, theo giờ hệ thống; không sửa được giờ tại máy.</p>
            </div>
          </div>
          <div className="stack-lg">
            {hien ? (<div className="card" style={{ border: "2px solid var(--warning-line)" }} key={lan}>
              <div className="card-b">
                <div className="row between">
                  <h2>Trần Văn Nam</h2>
                  <span className="tag s-warning">Đi muộn 12 phút</span>
                </div>
                <dl className="kv mt-3">
                  <dt>Ca</dt>
                  <dd>Ca B · 16:00–24:00 · Tầng 1</dd>
                  <dt>Chấm vào</dt>
                  <dd>16:12</dd>
                  <dt>Giờ công tính từ</dt>
                  <dd>16:12</dd>
                </dl>
                <p className="sm mt-3">Đã chấm vào. App phục vụ của bạn mở quyền khu Tầng 1 từ bây giờ.</p>
                <p className="cap muted mt-2">Màn quay về sau {con} giây.</p>
              </div>
            </div>) : (
              <div className="card"><div className="card-b muted">Mời nhân viên tiếp theo chấm công.</div></div>
            )}
            <div className="card">
              <div className="card-h">
                <h3>Vừa chấm</h3>
              </div>
              <div className="card-b">
                <div className="checklist sm">
                  <div className="ci">
                    <span className="avatar">PT</span>
                    <span className="grow">
                      <b>Phạm Thu Trang</b> · vào 15:55
                    </span>
                    <span className="tag s-success">Đúng giờ</span>
                  </div>
                  <div className="ci">
                    <span className="avatar">LH</span>
                    <span className="grow">
                      <b>Lê Thị Hoa</b> · vào 15:50
                    </span>
                    <span className="tag s-success">Đúng giờ</span>
                  </div>
                  <div className="ci">
                    <span className="avatar">HL</span>
                    <span className="grow">
                      <b>Hoàng Đức Long</b> · ra 16:03
                    </span>
                    <span className="tag s-neutral">Ca A</span>
                  </div>
                </div>
              </div>
            </div>
            <div className="banner b-info">
              <Icon name="info" />
              <div className="grow">Quên chấm thì báo quản lý ca bổ sung có lý do. Kết quả chấm hiện 10 giây rồi màn tự quay về.</div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
