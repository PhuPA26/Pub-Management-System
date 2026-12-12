import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Icon, store } from "../shell";
import "./F1-8-1.css";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-1.html */
export const meta = { screen: "F1.8.1", frame: "site" };

/* Bản mô phỏng: số của khách mẫu (anh Huy, F1.8.2). Kiểm mã SMS, mật khẩu và số đã đăng ký là việc của máy chủ. */
const SDT_MAU = "0912345678";
const chuSo = (s) => s.replace(/\D/g, "");
const loiMatKhau = (pw) =>
  pw.length < 8 ? "Mật khẩu cần ít nhất 8 ký tự." : !/[a-zA-Z]/.test(pw) || !/\d/.test(pw) ? "Mật khẩu cần có cả chữ và số." : "";

function DangKy({ onXong }) {
  const [sdt, setSdt] = useState("");
  const [daGuiMa, setDaGuiMa] = useState(false);
  const [ma, setMa] = useState("");
  const [ten, setTen] = useState("");
  const [sinh, setSinh] = useState("");
  const [pw, setPw] = useState("");
  const [pw2, setPw2] = useState("");
  const [dongY, setDongY] = useState(false);
  const [thu, setThu] = useState(false);
  const sdtOk = /^0\d{9}$/.test(chuSo(sdt));
  const loi = [
    !sdtOk && "Số điện thoại gồm 10 chữ số, bắt đầu bằng 0.",
    chuSo(sdt) === SDT_MAU && "Số này đã có tài khoản. Hãy đăng nhập.",
    !daGuiMa && "Bấm Gửi mã để nhận mã xác nhận qua SMS.",
    daGuiMa && !/^\d{6}$/.test(ma) && "Mã xác nhận gồm 6 chữ số.",
    !ten.trim() && "Nhập họ tên.",
    loiMatKhau(pw),
    pw2 !== pw && "Nhập lại mật khẩu chưa khớp.",
    !dongY && "Cần đồng ý điều khoản thành viên.",
  ].filter(Boolean);
  const gui = (e) => {
    e.preventDefault();
    setThu(true);
    if (!loi.length) onXong({ ten: ten.trim(), sdt: chuSo(sdt) });
  };
  return (
    <form className="stack mt-4" onSubmit={gui} noValidate>
      <div className="field">
        <label htmlFor="dk-sdt">
          Số điện thoại <span className="req">*</span>
        </label>
        <div className="row">
          <input id="dk-sdt" className="input grow" inputMode="tel" placeholder="Ví dụ: 0987 654 321" value={sdt} onChange={(e) => { setSdt(e.target.value); setDaGuiMa(false); }} />
          <button className="btn btn-secondary" type="button" disabled={!sdtOk} onClick={() => setDaGuiMa(true)}>
            {daGuiMa ? "Gửi lại" : "Gửi mã"}
          </button>
        </div>
        <span className="hint">
          {daGuiMa ? "Đã gửi mã 6 số qua SMS tới số này." : "Mỗi số điện thoại chỉ có một tài khoản. Mã xác nhận gửi qua SMS."}
        </span>
      </div>
      <div className="field">
        <label htmlFor="dk-ma">
          Mã xác nhận <span className="req">*</span>
        </label>
        <input id="dk-ma" className="input" inputMode="numeric" maxLength={6} placeholder="6 chữ số" disabled={!daGuiMa} value={ma} onChange={(e) => setMa(chuSo(e.target.value))} />
      </div>
      <div className="banner b-info">
        <Icon name="gift" />
        <div className="grow">
          {chuSo(sdt) === "0987654321" ? (
            <>
              Số này đã được tích <b>58 điểm</b> khi bạn thanh toán ngày 07/11. Tạo tài khoản xong là dùng được ngay.
            </>
          ) : (
            "Điểm đã tích theo số điện thoại khi thanh toán trước đây (nếu có) được chuyển vào tài khoản ngay khi tạo xong."
          )}
        </div>
      </div>
      <div className="form-grid">
        <div className="field c7">
          <label htmlFor="dk-ten">
            Họ tên <span className="req">*</span>
          </label>
          <input id="dk-ten" className="input" value={ten} onChange={(e) => setTen(e.target.value)} />
        </div>
        <div className="field c5">
          <label htmlFor="dk-sinh">Ngày sinh</label>
          <input id="dk-sinh" className="input" type="date" value={sinh} onChange={(e) => setSinh(e.target.value)} />
        </div>
      </div>
      <div className="field">
        <label htmlFor="dk-pw">
          Mật khẩu <span className="req">*</span>
        </label>
        <input id="dk-pw" type="password" className="input" value={pw} onChange={(e) => setPw(e.target.value)} />
        <span className="hint">Ít nhất 8 ký tự, có cả chữ và số.</span>
      </div>
      <div className="field">
        <label htmlFor="dk-pw2">
          Nhập lại mật khẩu <span className="req">*</span>
        </label>
        <input id="dk-pw2" type="password" className="input" value={pw2} onChange={(e) => setPw2(e.target.value)} />
      </div>
      <label className="row sm">
        <input type="checkbox" checked={dongY} onChange={(e) => setDongY(e.target.checked)} />
        Tôi đồng ý điều khoản thành viên và chính sách dữ liệu của quán
      </label>
      {thu && loi.length > 0 && (
        <div className="errmsg">
          <Icon name="alert-circle" />
          <span>{loi[0]}</span>
        </div>
      )}
      <button className="btn btn-primary btn-block btn-lg" type="submit">
        Tạo tài khoản
      </button>
    </form>
  );
}

export default function ScreenF1_8_1() {
  const { hash, state } = useLocation();
  const navigate = useNavigate();
  const [tab, setTab] = useState(hash === "#dang-nhap" ? "login" : "reg");
  const [forgot, setForgot] = useState(false);
  const [moi, setMoi] = useState(null);
  const [sdt, setSdt] = useState("");
  const [pw, setPw] = useState("");
  const [loiDn, setLoiDn] = useState("");
  useEffect(() => { if (hash === "#dang-nhap") setTab("login"); }, [hash]);
  const segProps = (t) => ({ type: "button", "aria-pressed": tab === t, className: tab === t ? "on" : undefined, onClick: () => setTab(t) });
  /* Trang khách định mở trước khi bị yêu cầu đăng nhập (xem SiteFrame) */
  const tiepTheo = (state && state.from) || "/man-hinh/F1-8-2";
  const dangNhap = (e) => {
    e.preventDefault();
    if (!/^0\d{9}$/.test(chuSo(sdt))) return setLoiDn("Số điện thoại gồm 10 chữ số, bắt đầu bằng 0.");
    if (!pw) return setLoiDn("Nhập mật khẩu.");
    if (chuSo(sdt) !== SDT_MAU && !(moi && chuSo(sdt) === moi.sdt)) return setLoiDn("Số điện thoại chưa đăng ký thành viên.");
    if (moi && chuSo(sdt) === moi.sdt)
      /* Tài khoản vừa tạo chưa có dữ liệu mẫu để hiện trang tài khoản; khi có máy chủ sẽ vào thẳng */
      return setLoiDn("Đã nhận đăng nhập. Trang tài khoản của số mới cần dữ liệu từ máy chủ, bản mô phỏng chỉ có tài khoản mẫu 0912 345 678.");
    store.set("sq-member", "Anh Huy");
    navigate(tiepTheo);
  };
  return (
    <>
      <div className={"site-in join" + (tab === "login" ? " is-login" : "")}>
        <div className="join-art">
          <div className="eyebrow" style={{ color: "var(--accent-500)" }}>
            Sông Quê Club
          </div>
          <h1>
            Thành viên quán <em>ưu đãi mỗi lần ghé</em>
          </h1>
          <ul>
            <li>
              <Icon name="coins" />
              10.000 đ được 1 điểm, đổi voucher ngay trên điện thoại
            </li>
            <li>
              <Icon name="cake" />
              Voucher sinh nhật giảm 15% trong cả tháng sinh
            </li>
            <li>
              <Icon name="key-round" />
              Đăng ký bằng số điện thoại và mật khẩu, không cần tải ứng dụng
            </li>
          </ul>
        </div>
        <div className="panel">
          <div className="panel-b" style={{ padding: "32px" }}>
            <div className="seg seg-full" id="tabs">
              <button {...segProps("reg")}>Đăng ký</button>
              <button {...segProps("login")}>Đăng nhập</button>
            </div>
            <div className="tab-reg">
              <h2 className="mt-6">Tạo tài khoản thành viên</h2>
              <p className="muted sm mt-2">
                Chỉ cần khi bạn muốn tích điểm và nhận voucher. Đặt bàn thì{" "}
                <Link to="/man-hinh/F1-8-4">không cần tài khoản</Link>.
              </p>
              {moi ? (
                <div className="banner b-success mt-4">
                  <Icon name="check-circle-2" />
                  <div className="grow">
                    Đã tạo tài khoản cho <b>{moi.ten}</b> · {moi.sdt.replace(/(\d{4})(\d{3})(\d{3})/, "$1 $2 $3")}. Đăng nhập
                    bằng số điện thoại và mật khẩu vừa đặt.
                    <div className="mt-2">
                      <button className="btn btn-primary btn-sm" type="button" onClick={() => { setSdt(moi.sdt); setTab("login"); }}>
                        Đăng nhập ngay
                      </button>
                    </div>
                  </div>
                </div>
              ) : (
                <DangKy onXong={setMoi} />
              )}
            </div>
            <div className="tab-login" id="dang-nhap">
              <h2 className="mt-6">Chào mừng bạn quay lại</h2>
              <p className="muted sm mt-2">Đăng nhập bằng số điện thoại và mật khẩu đã đăng ký.</p>
              <form className="stack mt-4" onSubmit={dangNhap} noValidate>
                <div className="field">
                  <label htmlFor="dn-sdt">Số điện thoại</label>
                  <input id="dn-sdt" className="input" inputMode="tel" placeholder="Ví dụ: 0912 345 678" value={sdt} onChange={(e) => { setSdt(e.target.value); setLoiDn(""); }} />
                </div>
                <div className="field">
                  <label htmlFor="dn-pw">Mật khẩu</label>
                  <input id="dn-pw" type="password" className="input" value={pw} onChange={(e) => { setPw(e.target.value); setLoiDn(""); }} />
                </div>
                {loiDn && (
                  <div className="errmsg">
                    <Icon name="alert-circle" />
                    <span>{loiDn}</span>
                  </div>
                )}
                <div className="row between sm">
                  <label className="row sm" style={{ gap: "6px" }}><input type="checkbox" defaultChecked /> Ghi nhớ đăng nhập</label>
                  <a href="#" id="forgot" onClick={(e) => { e.preventDefault(); setForgot(true); }}>
                    Quên mật khẩu?
                  </a>
                </div>
                <p className="hint" id="forgot-msg" style={{ display: forgot ? "block" : "none" }}>
                  Nhập số điện thoại, quán gửi mã xác nhận qua SMS để bạn đặt mật khẩu mới.
                </p>
                <button className="btn btn-primary btn-block btn-lg" type="submit">
                  Đăng nhập
                </button>
                <p className="hint center">
                  Chưa có tài khoản?{" "}
                  <a href="#" onClick={(e) => { e.preventDefault(); setTab("reg"); }}>
                    Đăng ký thành viên
                  </a>{" "}
                  · Nhân viên quán? <Link to="/man-hinh/F1-0-1">Đăng nhập hệ thống</Link>
                </p>
              </form>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
