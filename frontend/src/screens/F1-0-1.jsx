import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { USE_MOCK } from "../api/client";
import { MA_THIET_BI_MAU, TAI_KHOAN_MAU, authApi } from "../api/services";
import { ROLES, screenPath } from "../data/bfd";
import { Icon, Logo, store } from "../shell";
import "./F1-0-1.css";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-0-1.html; đăng nhập gọi authApi (src/api/services.js) */
export const meta = { screen: "F1.0.1", frame: "bare", api: true };

const keysOf = (kind) => Object.keys(ROLES).filter((k) => ROLES[k].kind === kind);
const tenDangNhapCua = (k) => (USE_MOCK ? ROLES[k].user : TAI_KHOAN_MAU[k].user);
/* Vào nhanh khi dùng thử: giả lập luôn có; với máy chủ thật cần mật khẩu mẫu trong .env.local và chỉ khi chạy dev */
const MK_THU = USE_MOCK ? "x" : import.meta.env.DEV ? import.meta.env.VITE_DEMO_MAT_KHAU : "";
const PIN_THU = USE_MOCK ? "0000" : import.meta.env.DEV ? import.meta.env.VITE_DEMO_PIN : "";

export default function ScreenF1_0_1() {
  const navigate = useNavigate();
  const { hash, state } = useLocation();
  const showPw = hash === "#doi-mat-khau";
  /* Màn người dùng định mở trước khi bị yêu cầu đăng nhập (xem shell/NoAccess.jsx) */
  const tiepTheo = state && state.from;

  const [kind, setKind] = useState("personal");
  const [u, setU] = useState("");
  const [p, setP] = useState("");
  const [err, setErr] = useState("");
  const [forgot, setForgot] = useState(false);
  const [busy, setBusy] = useState(false);
  const [nho, setNho] = useState(true);
  const stations = keysOf("station");
  const [st, setSt] = useState(stations[0]);
  const [tbi, setTbi] = useState(authApi.maThietBi(stations[0]));
  const [sp, setSp] = useState("");
  /* Mở máy hai bước: mật khẩu của máy, rồi người trực nhận máy bằng PIN (danh sách theo lịch ca do máy chủ trả) */
  const [crew, setCrew] = useState(null);
  const [sd, setSd] = useState("");
  const [spin, setSpin] = useState("");
  const [pwOk, setPwOk] = useState(false);
  const [pwCu, setPwCu] = useState("");
  const [pwMoi, setPwMoi] = useState("");
  const [pwLai, setPwLai] = useState("");
  const [pwErr, setPwErr] = useState("");
  /* Kiểm ở giao diện; kiểm mật khẩu hiện tại đúng hay sai là việc của máy chủ */
  const pwLoi =
    pwMoi.length < 8 ? "Mật khẩu mới cần ít nhất 8 ký tự."
    : !/[a-zA-Z]/.test(pwMoi) || !/\d/.test(pwMoi) ? "Mật khẩu mới cần có cả chữ và số."
    : pwMoi === pwCu ? "Mật khẩu mới phải khác mật khẩu cũ."
    : pwLai !== pwMoi ? "Nhập lại mật khẩu mới chưa khớp."
    : "";

  const doiMay = (k) => { setSt(k); setTbi(authApi.maThietBi(k)); setCrew(null); setSpin(""); setErr(""); };
  const go = (k) => {
    store.set("sq-role", k);
    /* Về màn định mở nếu tài khoản mới được dùng màn đó, nếu không thì về màn chính */
    const ok = tiepTheo && ROLES[k].leaves.includes(tiepTheo);
    navigate(screenPath(ok ? tiepTheo : ROLES[k].home));
  };
  const loginPersonal = async (e) => {
    e.preventDefault();
    if (!u.trim() || !p) return setErr(!u.trim() ? "Nhập tên đăng nhập." : "Nhập mật khẩu.");
    setBusy(true);
    try {
      go(await authApi.dangNhap(u, p, nho));
    } catch (ex) {
      setErr(ex.message || "Sai tên đăng nhập hoặc mật khẩu.");
    } finally {
      setBusy(false);
    }
  };
  const chay = async (fn) => {
    setBusy(true);
    setErr("");
    try { await fn(); } catch (ex) { setErr(ex.message); } finally { setBusy(false); }
  };
  const loginStation = (e) => {
    e.preventDefault();
    if (!crew) {
      if (!sp || !tbi.trim()) return setErr(!sp ? "Nhập mật khẩu của máy." : "Nhập mã thiết bị.");
      return chay(async () => {
        const ds = await authApi.moMay(st, tbi.trim(), sp, nho);
        if (!ds.length) return go(st);
        setCrew(ds);
        setSd((ds.find((c) => c.dangTruc) || ds[0]).tenDangNhap);
      });
    }
    if (!/^\d{4,6}$/.test(spin)) return setErr("PIN gồm 4–6 chữ số.");
    chay(async () => {
      await authApi.nhanMay(st, crew.find((c) => c.tenDangNhap === sd), spin);
      go(st);
    });
  };
  const vaoNhanh = (k) => chay(async () => {
    if (ROLES[k].kind === "personal") return go(await authApi.dangNhap(tenDangNhapCua(k), MK_THU, nho));
    const ds = await authApi.moMay(k, MA_THIET_BI_MAU[k], MK_THU, nho);
    if (ds.length) {
      const nguoi = USE_MOCK ? ROLES[k].who.name : TAI_KHOAN_MAU[k].truc;
      await authApi.nhanMay(k, ds.find((c) => c.tenDangNhap === nguoi) || ds[0], PIN_THU);
    }
    go(k);
  });

  return (
    <div className={"login" + (showPw ? " show-pw" : "")}>
      <section className="login-art">
        <Link className="site-logo" to="/"><Logo /></Link>
        <div>
          <h2>Hệ thống quản lý quán nhậu Sông Quê</h2>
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
              Dành cho nhân viên quán. Khách hàng Sông Quê Club vui lòng <Link to="/man-hinh/F1-8-1#dang-nhap">đăng nhập tại đây</Link>.
            </p>
            <div className="seg seg-full mt-4">
              <button type="button" aria-pressed={kind === "personal"} className={kind === "personal" ? "on" : undefined} onClick={() => { setKind("personal"); setErr(""); }}>
                <Icon name="user-round" className="ic-xs" />Tài khoản cá nhân
              </button>
              <button type="button" aria-pressed={kind === "station"} className={kind === "station" ? "on" : undefined} onClick={() => { setKind("station"); setErr(""); }}>
                <Icon name="monitor" className="ic-xs" />Máy của quán
              </button>
            </div>

            {kind === "personal" ? (
              <form key="personal" className="stack mt-4" autoComplete="off" onSubmit={loginPersonal}>
                <p className="sm muted">
                  Chủ quán, quản lý ca và từng nhân viên có tài khoản riêng. Bếp trưởng làm việc quản lý bếp trên tài khoản này. Nhân viên đăng nhập để xem lịch làm, giờ công và lỗi của mình.
                </p>
                <div className="field">
                  <label htmlFor="u">Tên đăng nhập</label>
                  <div className="in-ic"><Icon name="user-round" /><input id="u" placeholder={"Ví dụ: " + tenDangNhapCua("nhanvien")} value={u} onChange={(e) => { setU(e.target.value); setErr(""); }} /></div>
                </div>
                <div className="field">
                  <label htmlFor="p">Mật khẩu</label>
                  <div className="in-ic"><Icon name="lock-keyhole" /><input id="p" type="password" placeholder="••••••••" value={p} onChange={(e) => { setP(e.target.value); setErr(""); }} /></div>
                </div>
                {err && <div className="errmsg"><Icon name="alert-circle" /><span>{err}</span></div>}
                <div className="row between sm">
                  <label className="row sm" style={{ gap: "6px" }}><input type="checkbox" checked={nho} onChange={(e) => setNho(e.target.checked)} /> Ghi nhớ đăng nhập</label>
                  <a href="#" onClick={(e) => { e.preventDefault(); setForgot(true); }}>Quên mật khẩu?</a>
                </div>
                <button className="btn btn-primary btn-block btn-lg" type="submit" disabled={busy}>Đăng nhập</button>
                {forgot && <p className="hint">Liên hệ chủ quán để cấp lại mật khẩu.</p>}
              </form>
            ) : (
              <form key="station" className="stack mt-4" autoComplete="off" onSubmit={loginStation}>
                <p className="sm muted">
                  Máy đặt tại quán đăng nhập một lần bằng tài khoản của máy. Mỗi ca, người nhận máy chọn tên mình để hệ thống ghi đúng người thao tác.
                </p>
                <div className="field">
                  <label htmlFor="st">Máy</label>
                  <div className="in-ic">
                    <Icon name="monitor" />
                    <select id="st" value={st} onChange={(e) => doiMay(e.target.value)}>
                      {stations.map((k) => <option key={k} value={k}>{ROLES[k].label} ({tenDangNhapCua(k)})</option>)}
                    </select>
                  </div>
                </div>
                <div className="field">
                  <label htmlFor="sp">Mật khẩu của máy</label>
                  <div className="in-ic"><Icon name="lock-keyhole" /><input id="sp" type="password" placeholder="••••••••" value={sp} disabled={!!crew} onChange={(e) => { setSp(e.target.value); setErr(""); }} /></div>
                  <span className="hint">Do chủ quán cấp cho từng máy.</span>
                </div>
                {!USE_MOCK && (
                  <div className="field">
                    <label htmlFor="tbi">Mã thiết bị</label>
                    <div className="in-ic"><Icon name="monitor" /><input id="tbi" value={tbi} disabled={!!crew} onChange={(e) => { setTbi(e.target.value); setErr(""); }} /></div>
                    <span className="hint">Mã chủ quán đã đăng ký cho máy này ở Tài khoản và phân quyền.</span>
                  </div>
                )}
                {crew ? (
                  <div className="field">
                    <label htmlFor="sd">Người trực máy</label>
                    <div className="in-ic">
                      <Icon name="user-check" />
                      <select id="sd" value={sd} onChange={(e) => setSd(e.target.value)}>
                        {crew.map((c) => <option key={c.tenDangNhap} value={c.tenDangNhap}>{c.ten}, {c.viTri}</option>)}
                      </select>
                    </div>
                    <span className="hint">Lấy theo lịch ca hôm nay; đổi được ngay trên máy khi giao ca (nhập PIN cá nhân).</span>
                  </div>
                ) : null}
                {crew ? (
                  <div className="field">
                    <label htmlFor="spin">Mã PIN cá nhân của người trực <span className="req">*</span></label>
                    <div className="in-ic">
                      <Icon name="key-round" />
                      <input id="spin" type="password" inputMode="numeric" maxLength={6}
                             placeholder="4–6 số" autoComplete="off" autoFocus value={spin} onChange={(e) => { setSpin(e.target.value.replace(/\D/g, "")); setErr(""); }} />
                    </div>
                    <span className="hint">Xác nhận đúng người nhận máy; sai PIN thì không mở máy.</span>
                  </div>
                ) : ROLES[st].crew ? null : (
                  <p className="hint">Máy này không có người trực: mỗi nhân viên chấm công bằng tài khoản cá nhân của mình.</p>
                )}
                <div className="row sm"><label className="row" style={{ gap: "6px" }}><input type="checkbox" checked={nho} disabled={!!crew} onChange={(e) => setNho(e.target.checked)} /> Giữ đăng nhập trên máy này</label></div>
                {err && <div className="errmsg"><Icon name="alert-circle" /><span>{err}</span></div>}
                <button className="btn btn-primary btn-block btn-lg" type="submit" disabled={busy}>{crew ? "Nhận máy" : ROLES[st].crew ? "Tiếp tục" : "Mở máy"}</button>
              </form>
            )}

            {MK_THU && PIN_THU && <div className="demo">
              <div className="row between">
                <b className="sm">{kind === "personal" ? "Tài khoản cá nhân dùng thử" : "Máy của quán dùng thử"}</b>
                <span className="cap muted">Bấm để vào ngay</span>
              </div>
              <div className="demo-grid">
                {keysOf(kind).map((k) => (
                  <button key={k} type="button" disabled={busy} onClick={() => vaoNhanh(k)}>
                    <Icon name={ROLES[k].icon} />
                    <span>
                      {ROLES[k].label}
                      <small>{tenDangNhapCua(k)}{USE_MOCK && (kind === "personal" || ROLES[k].crew) ? ", " + ROLES[k].who.name : ""}</small>
                    </span>
                  </button>
                ))}
              </div>
            </div>}
            {/* Máy chấm công cũng đăng nhập bằng tài khoản máy (may.chamcong), không mở thẳng */}
            <a href="#" className="row sm mt-4" style={{ textDecoration: "none" }} onClick={(e) => { e.preventDefault(); setKind("station"); doiMay("chamcong"); }}>
              <Icon name="fingerprint" />Mở máy chấm công tại quầy
            </a>
          </div>

          <div className="pw-panel" id="doi-mat-khau">
            <h1 className="mt-4">Đổi mật khẩu</h1>
            <p className="muted mt-2">Lần đầu đăng nhập bằng mật khẩu chủ quán cấp, bạn cần đổi sang mật khẩu riêng.</p>
            <form className="stack mt-6" autoComplete="off" onSubmit={async (e) => {
              e.preventDefault();
              if (pwLoi) return;
              try { await authApi.doiMatKhau(pwCu, pwMoi); setPwOk(true); setPwErr(""); }
              catch (ex) { setPwErr(ex.message || "Không đổi được mật khẩu."); }
            }}>
              <div className="field">
                <label htmlFor="pw-cu">Mật khẩu hiện tại</label>
                <div className="in-ic"><Icon name="lock-keyhole" /><input id="pw-cu" type="password" value={pwCu} onChange={(e) => setPwCu(e.target.value)} /></div>
              </div>
              <div className="field">
                <label htmlFor="pw-moi">Mật khẩu mới</label>
                <div className="in-ic"><Icon name="key-round" /><input id="pw-moi" type="password" value={pwMoi} onChange={(e) => setPwMoi(e.target.value)} /></div>
                <span className="hint">Ít nhất 8 ký tự, có cả chữ và số, khác mật khẩu cũ.</span>
              </div>
              <div className="field">
                <label htmlFor="pw-lai">Nhập lại mật khẩu mới</label>
                <div className="in-ic"><Icon name="key-round" /><input id="pw-lai" type="password" value={pwLai} onChange={(e) => setPwLai(e.target.value)} /></div>
              </div>
              {(pwLoi || pwErr) && (pwMoi || pwErr) && <div className="errmsg"><Icon name="alert-circle" /><span>{pwErr || pwLoi}</span></div>}
              <div className="row" style={{ gap: "10px" }}>
                <a className="btn btn-secondary" href="#" onClick={(e) => { e.preventDefault(); navigate(-1); }}>Hủy</a>
                <button className="btn btn-primary grow" type="submit" disabled={!pwCu || !!pwLoi}>Lưu mật khẩu mới</button>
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
