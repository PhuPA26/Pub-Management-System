import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { khach, phienKhach } from "../api/client";
import { screenPath } from "../data/bfd";
import { Chu, Icon, Tich, Truong, useForm, useLam } from "../shell";
import "./F1-8-1.css";

export const meta = { screen: "F1.8.1", frame: "site", api: true };
const chuSo = (s) => s.replace(/\D/g, "");
const sdtOk = (s) => /^0\d{9}$/.test(chuSo(s));

/* Lấy mã SMS. Chưa có cổng SMS thì máy chủ trả mã về (HIEN_MA_OTP=1) và trang hiện mã để thử */
function GuiMa({ sdt, mucDich, lam, busy, daGui, setDaGui }) {
  return (
    <>
      <button type="button" className="btn btn-secondary" disabled={busy || !sdtOk(sdt)} onClick={async () => { const r = await lam(() => khach.post("/app-khach/otp", { sdt: chuSo(sdt), mucDich })); if (r) setDaGui(r); }}>{daGui ? "Gửi lại mã" : "Gửi mã xác nhận"}</button>
      {daGui && <span className="hint">{daGui.maThu ? <>Chế độ thử, chưa có cổng SMS. Mã của bạn: <b>{daGui.maThu}</b></> : "Đã gửi mã 6 số qua SMS."} Mã dùng trong {daGui.hetHanSauPhut} phút.</span>}
    </>
  );
}
const Loi = ({ tb, loi }) => (loi || (tb && !tb.ok)) ? <div className="errmsg" role="alert"><Icon name="alert-circle" /><span>{loi || tb.text}</span></div> : null;

export default function ScreenF1_8_1() {
  const { hash, state } = useLocation();
  const navigate = useNavigate();
  const [tab, setTab] = useState(hash === "#dang-nhap" ? "login" : "reg");
  useEffect(() => { if (hash === "#dang-nhap") setTab("login"); }, [hash]);
  const vao = (r) => { phienKhach.ghi(r.token, r.taiKhoan.hoTen); navigate((state && state.from) || screenPath("F1.8.2")); };
  const seg = (t) => ({ type: "button", "aria-pressed": tab === t, className: tab === t ? "on" : undefined, onClick: () => setTab(t) });
  return (
    <div className={"site-in join" + (tab === "reg" ? "" : " is-login")}>
      <div className="join-art">
        <div className="eyebrow" style={{ color: "var(--accent-500)" }}>Sông Quê Club</div>
        <h1>Thành viên quán <em>ưu đãi mỗi lần ghé</em></h1>
        <ul>
          <li><Icon name="coins" />Tích điểm theo hóa đơn, đổi voucher ngay trên điện thoại</li>
          <li><Icon name="cake" />Voucher sinh nhật trong tháng sinh</li>
          <li><Icon name="key-round" />Đăng ký bằng số điện thoại và mật khẩu, không cần tải ứng dụng</li>
        </ul>
      </div>
      <div className="panel"><div className="panel-b" style={{ padding: 32 }}>
        <div className="seg seg-full" id="tabs"><button {...seg("reg")}>Đăng ký</button><button {...seg("login")}>Đăng nhập</button></div>
        {tab === "reg" && <DangKy onXong={vao} />}
        {tab === "login" && <DangNhap onXong={vao} onQuen={() => setTab("quen")} onDangKy={() => setTab("reg")} />}
        {tab === "quen" && <QuenMatKhau onXong={vao} onHuy={() => setTab("login")} />}
      </div></div>
    </div>
  );
}

function DangKy({ onXong }) {
  const [f, dat] = useForm({ sdt: "", ma: "", ten: "", sinh: "", pw: "", pw2: "", dongY: false });
  const [daGui, setDaGui] = useState(null);
  const [loi, setLoi] = useState("");
  const { lam, busy, tb } = useLam();
  const gui = async (e) => {
    e.preventDefault();
    const l = !sdtOk(f.sdt) ? "Số điện thoại gồm 10 chữ số, bắt đầu bằng 0." : !daGui ? "Bấm Gửi mã xác nhận trước." : !/^\d{6}$/.test(f.ma) ? "Mã xác nhận gồm 6 chữ số." : !f.ten.trim() ? "Nhập họ tên." : f.pw.length < 8 || !/[a-zA-Z]/.test(f.pw) || !/\d/.test(f.pw) ? "Mật khẩu cần ít nhất 8 ký tự, có cả chữ và số." : f.pw !== f.pw2 ? "Nhập lại mật khẩu chưa khớp." : !f.dongY ? "Cần đồng ý điều khoản thành viên." : "";
    setLoi(l);
    if (l) return;
    const r = await lam(() => khach.post("/app-khach/dang-ky", { sdt: chuSo(f.sdt), maOtp: f.ma, matKhau: f.pw, hoTen: f.ten.trim(), ngaySinh: f.sinh || null, dongYDieuKhoan: true }));
    if (r) onXong(r);
  };
  return (
    <>
      <h2 className="mt-6">Tạo tài khoản thành viên</h2>
      <p className="muted sm mt-2">Chỉ cần khi bạn muốn tích điểm và nhận voucher. Đặt bàn thì <Link to={screenPath("F1.8.4")}>không cần tài khoản</Link>.</p>
      <form className="stack mt-4" onSubmit={gui} noValidate>
        <Truong nhan="Số điện thoại" bb goi="Mỗi số điện thoại chỉ có một tài khoản."><Chu aria-label="Số điện thoại" inputMode="tel" placeholder="Ví dụ: 0987 654 321" gt={f.sdt} onDoi={(v) => { dat("sdt")(v); setDaGui(null); }} /></Truong>
        <GuiMa {...{ sdt: f.sdt, mucDich: "Đăng ký", lam, busy, daGui, setDaGui }} />
        <Truong nhan="Mã xác nhận" bb><Chu aria-label="Mã xác nhận" inputMode="numeric" maxLength={6} disabled={!daGui} gt={f.ma} onDoi={(v) => dat("ma")(chuSo(v))} /></Truong>
        <div className="form-grid"><Truong nhan="Họ tên" bb c={7}><Chu aria-label="Họ tên" autoComplete="name" gt={f.ten} onDoi={dat("ten")} /></Truong><Truong nhan="Ngày sinh" c={5}><Chu type="date" aria-label="Ngày sinh" gt={f.sinh} onDoi={dat("sinh")} /></Truong></div>
        <Truong nhan="Mật khẩu" bb goi="Ít nhất 8 ký tự, có cả chữ và số."><Chu type="password" aria-label="Mật khẩu" autoComplete="new-password" gt={f.pw} onDoi={dat("pw")} /></Truong>
        <Truong nhan="Nhập lại mật khẩu" bb><Chu type="password" aria-label="Nhập lại mật khẩu" autoComplete="new-password" gt={f.pw2} onDoi={dat("pw2")} /></Truong>
        <div className="banner b-info"><Icon name="gift" /><div className="grow">Điểm đã tích theo số điện thoại khi thanh toán trước đây (nếu có) được giữ trong tài khoản này.</div></div>
        <Tich gt={f.dongY} onDoi={dat("dongY")}>Tôi đồng ý điều khoản thành viên và chính sách dữ liệu của quán</Tich>
        <Loi tb={tb} loi={loi} />
        <button type="submit" className="btn btn-primary btn-block btn-lg" disabled={busy}>Tạo tài khoản</button>
      </form>
    </>
  );
}

function DangNhap({ onXong, onQuen, onDangKy }) {
  const [sdt, setSdt] = useState("");
  const [pw, setPw] = useState("");
  const { lam, busy, tb } = useLam();
  return (
    <>
      <h2 className="mt-6">Chào mừng bạn quay lại</h2>
      <p className="muted sm mt-2">Đăng nhập bằng số điện thoại và mật khẩu đã đăng ký.</p>
      <form className="stack mt-4" noValidate onSubmit={async (e) => { e.preventDefault(); const r = await lam(() => khach.post("/app-khach/dang-nhap", { sdt: chuSo(sdt), matKhau: pw })); if (r) onXong(r); }}>
        <Truong nhan="Số điện thoại"><Chu aria-label="Số điện thoại" inputMode="tel" autoComplete="username" placeholder="Ví dụ: 0912 345 678" gt={sdt} onDoi={setSdt} /></Truong>
        <Truong nhan="Mật khẩu"><Chu type="password" aria-label="Mật khẩu" autoComplete="current-password" gt={pw} onDoi={setPw} /></Truong>
        <Loi tb={tb} />
        <div className="right sm"><button type="button" className="btn btn-text btn-sm" onClick={onQuen}>Quên mật khẩu?</button></div>
        <button type="submit" className="btn btn-primary btn-block btn-lg" disabled={busy || !sdt || !pw}>Đăng nhập</button>
        <p className="hint center">Chưa có tài khoản? <a href="#dang-ky" onClick={(e) => { e.preventDefault(); onDangKy(); }}>Đăng ký thành viên</a> · Nhân viên quán? <Link to={screenPath("F1.0.1")}>Đăng nhập hệ thống</Link></p>
      </form>
    </>
  );
}

export function QuenMatKhau({ onXong, onHuy, sdtCo }) {
  const [sdt, setSdt] = useState(sdtCo || "");
  const [ma, setMa] = useState("");
  const [pw, setPw] = useState("");
  const [daGui, setDaGui] = useState(null);
  const { lam, busy, tb } = useLam();
  return (
    <>
      {!sdtCo && <><h2 className="mt-6">Đặt lại mật khẩu</h2><p className="muted sm mt-2">Quán gửi mã xác nhận về số điện thoại của bạn.</p></>}
      <form className="stack mt-4" noValidate onSubmit={async (e) => { e.preventDefault(); const r = await lam(() => khach.post("/app-khach/quen-mat-khau", { sdt: chuSo(sdt), maOtp: ma, matKhauMoi: pw })); if (r) onXong(r); }}>
        <Truong nhan="Số điện thoại" bb><Chu aria-label="Số điện thoại" inputMode="tel" disabled={!!sdtCo} gt={sdt} onDoi={(v) => { setSdt(v); setDaGui(null); }} /></Truong>
        <GuiMa {...{ sdt, mucDich: "Quên mật khẩu", lam, busy, daGui, setDaGui }} />
        <Truong nhan="Mã xác nhận" bb><Chu aria-label="Mã xác nhận" inputMode="numeric" maxLength={6} disabled={!daGui} gt={ma} onDoi={(v) => setMa(chuSo(v))} /></Truong>
        <Truong nhan="Mật khẩu mới" bb goi="Ít nhất 8 ký tự, có cả chữ và số."><Chu type="password" aria-label="Mật khẩu mới" autoComplete="new-password" gt={pw} onDoi={setPw} /></Truong>
        <Loi tb={tb} />
        <div className="row"><button type="button" className="btn btn-text" onClick={onHuy}>Quay lại</button><span className="grow" /><button type="submit" className="btn btn-primary" disabled={busy || ma.length !== 6 || !pw}>Đặt mật khẩu mới</button></div>
      </form>
    </>
  );
}
