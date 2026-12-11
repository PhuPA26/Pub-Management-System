import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { authApi } from "../api/services";
import { ROLES, screenPath } from "../data/bfd";
import { Icon, Logo, store } from "../shell";
import "./F1-0-1.css";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-0-1.html; đăng nhập gọi authApi (src/api/services.js) */
export const meta = { screen: "F1.0.1", frame: "bare" };

const keysOf = (kind) => Object.keys(ROLES).filter((k) => ROLES[k].kind === kind);
const crewOf = (k) => (ROLES[k].crew || []).map((c) => c.split("|"));

export default function ScreenF1_0_1() {
  const navigate = useNavigate();
  const { hash } = useLocation();
  const showPw = hash === "#doi-mat-khau";

  const [kind, setKind] = useState("personal");
  const [u, setU] = useState("");
  const [p, setP] = useState("");
  const [err, setErr] = useState("");
  const [forgot, setForgot] = useState(false);
  const [busy, setBusy] = useState(false);
  const stations = keysOf("station");
  const [st, setSt] = useState(stations[0]);
  const [sd, setSd] = useState(crewOf(stations[0])[0][0]);
  const [pwOk, setPwOk] = useState(false);

  const go = (k, duty) => {
    store.set("sq-role", k);
    if (duty) store.set("sq-duty-" + k, duty);
    navigate(screenPath(ROLES[k].home));
  };
  const loginPersonal = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      const r = await authApi.dangNhap(u, p);
      go(r.taiKhoan);
    } catch (ex) {
      setErr(ex.message || "Sai tên đăng nhập hoặc mật khẩu.");
    } finally {
      setBusy(false);
    }
  };
  const loginStation = async (e) => {
    e.preventDefault();
    const r = await authApi.moMay(st, sd, "********");
    go(r.taiKhoan, sd);
  };

  return (
    <div className={"login" + (showPw ? " show-pw" : "")}>
      <section className="login-art">
        <Link className="site-logo" to="/"><Logo /></Link>
        <div>
          <h2>Hệ thống quản lý <em>quán nhậu</em> Sông Quê</h2>
          <p>
            Xếp bàn, gọi món, bếp, kho, thu ngân, ca làm và báo cáo trên cùng một hệ thống. Máy đặt tại quầy, bếp, bar,
            kho dùng tài khoản của máy; chủ quán, quản lý ca, bếp trưởng và nhân viên dùng tài khoản riêng.
          </p>
        </div>
        <div className="row" style={{ gap: "20px", opacity: ".85", fontSize: "14px" }}>
          <span className="row"><Icon name="map-pin" />Số 18 đường Ven Sông</span>
          <span className="row"><Icon name="clock-3" />10:00 – 24:00</span>
        </div>
      </section>

      <section className="login-side">
        <div className="login-box">
          <Link to="/" className="row sm" style={{ textDecoration: "none", color: "var(--text-muted)" }}>
            <Icon name="arrow-left" />Về trang chủ
          </Link>

          <div className="lg-panel">
            <h1 className="mt-4">Đăng nhập</h1>
            <p className="muted mt-2">
              Dành cho nhân viên quán. Khách hàng thành viên vui lòng <Link to="/man-hinh/F1-8-1#dang-nhap">đăng nhập tại đây</Link>.
            </p>
            <div className="seg seg-full mt-4">
              <span className={kind === "personal" ? "on" : undefined} onClick={() => setKind("personal")}>
                <Icon name="user-round" className="ic-xs" />Tài khoản cá nhân
              </span>
              <span className={kind === "station" ? "on" : undefined} onClick={() => setKind("station")}>
                <Icon name="monitor" className="ic-xs" />Máy của quán
              </span>
            </div>

            {kind === "personal" ? (
              <form className="stack mt-4" autoComplete="off" onSubmit={loginPersonal}>
                <p className="sm muted">
                  Chủ quán, quản lý ca và từng nhân viên có tài khoản riêng. Bếp trưởng làm việc quản lý bếp trên tài khoản này. Nhân viên đăng nhập để xem lịch làm, giờ công và lỗi của mình.
                </p>
                <div className="field">
                  <label htmlFor="u">Tên đăng nhập</label>
                  <div className="in-ic"><Icon name="user-round" /><input id="u" placeholder="Ví dụ: nam.tv" value={u} onChange={(e) => setU(e.target.value)} /></div>
                </div>
                <div className="field">
                  <label htmlFor="p">Mật khẩu</label>
                  <div className="in-ic"><Icon name="lock-keyhole" /><input id="p" type="password" placeholder="••••••••" value={p} onChange={(e) => setP(e.target.value)} /></div>
                </div>
                {err && <div className="errmsg"><Icon name="alert-circle" /><span>{err}</span></div>}
                <div className="row between sm">
                  <span className="check on">Ghi nhớ đăng nhập</span>
                  <a href="#" onClick={(e) => { e.preventDefault(); setForgot(true); }}>Quên mật khẩu?</a>
                </div>
                <button className="btn btn-primary btn-block btn-lg" type="submit" disabled={busy}>Đăng nhập</button>
                {forgot && <p className="hint">Liên hệ chủ quán để cấp lại mật khẩu.</p>}
              </form>
            ) : (
              <form className="stack mt-4" autoComplete="off" onSubmit={loginStation}>
                <p className="sm muted">
                  Máy đặt tại quán đăng nhập một lần bằng tài khoản của máy. Mỗi ca, người nhận máy chọn tên mình để hệ thống ghi đúng người thao tác.
                </p>
                <div className="field">
                  <label htmlFor="st">Máy</label>
                  <div className="in-ic">
                    <Icon name="monitor" />
                    <select id="st" value={st} onChange={(e) => { setSt(e.target.value); setSd(crewOf(e.target.value)[0][0]); }}>
                      {stations.map((k) => <option key={k} value={k}>{ROLES[k].label} ({ROLES[k].user})</option>)}
                    </select>
                  </div>
                </div>
                <div className="field">
                  <label htmlFor="sp">Mật khẩu của máy</label>
                  <div className="in-ic"><Icon name="lock-keyhole" /><input id="sp" type="password" defaultValue="••••••••" /></div>
                  <span className="hint">Do chủ quán cấp cho từng máy.</span>
                </div>
                <div className="field">
                  <label htmlFor="sd">Người trực máy</label>
                  <div className="in-ic">
                    <Icon name="user-check" />
                    <select id="sd" value={sd} onChange={(e) => setSd(e.target.value)}>
                      {crewOf(st).map(([n, t]) => <option key={n} value={n}>{n} · {t}</option>)}
                    </select>
                  </div>
                  <span className="hint">Lấy theo lịch ca hôm nay; đổi được ngay trên máy khi giao ca.</span>
                </div>
                <div className="row sm"><span className="check on">Giữ đăng nhập trên máy này</span></div>
                <button className="btn btn-primary btn-block btn-lg" type="submit">Mở máy</button>
              </form>
            )}

            <div className="demo">
              <div className="row between">
                <b className="sm">{kind === "personal" ? "Tài khoản cá nhân dùng thử" : "Máy của quán dùng thử"}</b>
                <span className="cap muted">Bấm để vào ngay</span>
              </div>
              <div className="demo-grid">
                {keysOf(kind).map((k) => (
                  <button key={k} type="button" onClick={() => go(k)}>
                    <Icon name={ROLES[k].icon} />
                    <span>
                      {ROLES[k].label}
                      <small>{kind === "personal" ? ROLES[k].user + " · " + ROLES[k].who.name : "Người trực: " + ROLES[k].who.name}</small>
                    </span>
                  </button>
                ))}
              </div>
            </div>
            <Link to="/man-hinh/F1-6-6" className="row sm mt-4" style={{ textDecoration: "none" }}>
              <Icon name="fingerprint" />Mở máy chấm công tại quầy
            </Link>
          </div>

          <div className="pw-panel" id="doi-mat-khau">
            <h1 className="mt-4">Đổi mật khẩu</h1>
            <p className="muted mt-2">Lần đầu đăng nhập bằng mật khẩu chủ quán cấp, bạn cần đổi sang mật khẩu riêng.</p>
            <form className="stack mt-6" autoComplete="off" onSubmit={async (e) => { e.preventDefault(); await authApi.doiMatKhau("", ""); setPwOk(true); }}>
              <div className="field">
                <label>Mật khẩu hiện tại</label>
                <div className="in-ic"><Icon name="lock-keyhole" /><input type="password" defaultValue="12345678" /></div>
              </div>
              <div className="field">
                <label>Mật khẩu mới</label>
                <div className="in-ic"><Icon name="key-round" /><input type="password" defaultValue="songque2026" /></div>
                <span className="hint">Ít nhất 8 ký tự, có cả chữ và số, khác mật khẩu cũ.</span>
              </div>
              <div className="field">
                <label>Nhập lại mật khẩu mới</label>
                <div className="in-ic"><Icon name="key-round" /><input type="password" defaultValue="songque2026" /></div>
              </div>
              <div className="row" style={{ gap: "10px" }}>
                <a className="btn btn-secondary" href="#" onClick={(e) => { e.preventDefault(); navigate(-1); }}>Hủy</a>
                <button className="btn btn-primary grow" type="submit">Lưu mật khẩu mới</button>
              </div>
              {pwOk && (
                <div className="banner b-success">
                  <Icon name="check-circle-2" />
                  <div className="grow">Đã đổi mật khẩu. Lần sau đăng nhập bằng mật khẩu mới.</div>
                </div>
              )}
            </form>
          </div>
        </div>
      </section>
    </div>
  );
}
