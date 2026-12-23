import { Fragment, createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { phienKhach } from "../api/client";
import { screenPath } from "../data/bfd";
import { Icon } from "./Icon";
import { BackLink, Logo, useBodyClass, useClickAway } from "./common";
import { store, useSessionVersion } from "./session";

const NAV = [
  ["Trang chủ", "/"],
  ["Thực đơn", "/thuc-don"],
  ["Không gian", "/#khong-gian"],
  ["Ưu đãi", "/#thanh-vien"],
  ["Liên hệ", "/#lien-he"],
];

/* Vị trí trang trên dải "Quay lại", theo trang */
const CRUMBS = {
  "thuc-don": [["Thực đơn"]],
  "mon-an": [["Thực đơn", "/thuc-don"]], /* thêm tên món đang xem, lấy từ title */
  "F1-8-1": [["Thành viên"]],
  "F1-8-2": [["Tài khoản của tôi"]],
  "F1-8-3": [["Tài khoản của tôi", screenPath("F1.8.2")], ["Ví voucher"]],
  "F1-8-4": [["Đặt bàn"]],
};

/* Khung trang ngoài cho khách: đầu trang, dải quay lại, chân trang.
   id: "trang-chu" | "thuc-don" | "mon-an" | "F1-8-x"; title: tên trang khi không có trong CRUMBS */
export default function SiteFrame({ id, meta = {}, title, scope, children }) {
  useSessionVersion();
  useBodyClass("is-site");
  const navigate = useNavigate();
  const loc = useLocation();
  const [mOpen, setMOpen] = useState(false);
  const [pop, setPop] = useState(false);
  const closePop = useCallback(() => setPop(false), []);
  useClickAway(pop, closePop);
  useEffect(() => { setMOpen(false); setPop(false); }, [loc.pathname]);
  /* Trang của thành viên (meta.member) chỉ mở khi đã đăng nhập; không tự đăng nhập khách mẫu nữa */
  const member = store.get("sq-member");
  const canDangNhap = meta.member && !member;

  const daVao = useRef(!!member); /* mở trang khi còn phiên rồi mất phiên: phiên hết hạn hoặc tài khoản bị khóa */
  useEffect(() => { if (member) daVao.current = true; }, [member]);

  const memberOut = (e) => { e.preventDefault(); daVao.current = false; navigate("/"); phienKhach.xoa(); };
  const crumbs = id === "mon-an" ? [...CRUMBS[id], [title]] : CRUMBS[id] || [[title]];
  const backFall = crumbs.length > 1 ? crumbs[crumbs.length - 2][1] : "/";

  if (canDangNhap && daVao.current) return <Navigate to={screenPath("F1.8.1") + "#dang-nhap"} state={{ from: loc.pathname }} replace />;

  return (
    <>
      <header className={"site-h" + (mOpen ? " m-open" : "")}>
        <div className="site-in">
          <button className="tb-btn site-burger" aria-label="Mở menu" onClick={() => setMOpen((v) => !v)}><Icon name="menu" /></button>
          <Link className="site-logo" to="/"><Logo /></Link>
          <nav className="site-nav">
            {NAV.map(([n, to]) => <Link key={to} to={to} className={to === loc.pathname || loc.pathname.startsWith(to + "/") ? "on" : undefined}>{n}</Link>)}
          </nav>
          <span className="grow" />
          <a className="site-hot" href="tel:0123456789"><Icon name="phone-call" /><span><small>Hotline đặt bàn</small><b>0123 456 789</b></span></a>
          <div className="tb-pop-wrap">
            <button className="site-login" onClick={(e) => { e.stopPropagation(); setPop((v) => !v); }}>
              <Icon name="user-round" /><span className="site-login-n">{member || "Đăng nhập"}</span><Icon name="chevron-down" />
            </button>
            <div className={"tb-pop" + (pop ? " show" : "")} onClick={(e) => e.stopPropagation()}>
              {member ? (
                <>
                  <Link className="pop-i" to={screenPath("F1.8.2")}><Icon name="id-card" />Tài khoản của tôi</Link>
                  <Link className="pop-i" to={screenPath("F1.8.3")}><Icon name="ticket" />Ví voucher</Link>
                  <a className="pop-i" href="#" onClick={memberOut}><Icon name="log-out" />Đăng xuất</a>
                </>
              ) : (
                <Link className="pop-i" to={screenPath("F1.8.1")}><Icon name="heart-handshake" /><span>Sông Quê Club<small>Tích điểm, nhận voucher</small></span></Link>
              )}
              <Link className="pop-i" to={screenPath("F1.0.1")}><Icon name="briefcase" /><span>Nhân viên quán<small>Đăng nhập hệ thống quản lý</small></span></Link>
            </div>
          </div>
          <Link className="btn btn-primary site-cta" to={screenPath("F1.8.4")}><Icon name="calendar-check" />Đặt bàn</Link>
        </div>
        <nav className="site-mnav">
          {NAV.map(([n, to]) => <Link key={to} to={to}>{n}</Link>)}
          <Link to={screenPath("F1.8.1")}>Thành viên</Link>
          <Link to={screenPath("F1.0.1")}>Nhân viên đăng nhập</Link>
        </nav>
      </header>

      {/* Dải quay lại và vị trí trang, trừ trang chủ */}
      {id !== "trang-chu" && (
        <div className="site-back">
          <div className="site-in">
            <BackLink className="sb-back" to={backFall}><Icon name="arrow-left" />Quay lại</BackLink>
            <span className="sb-sep" />
            <nav className="breadcrumb">
              <Link to="/">Trang chủ</Link>
              {crumbs.map(([n, to], i) => (
                <Fragment key={n}>{" › "}{to && i < crumbs.length - 1 ? <Link to={to}>{n}</Link> : <b>{n}</b>}</Fragment>
              ))}
            </nav>
          </div>
        </div>
      )}

      <div className={"site-main " + scope}>
        {canDangNhap ? (
          <div className="site-in" style={{ padding: "48px 0", maxWidth: "560px" }}>
            <div className="card">
              <div className="card-b stack">
                <h2><Icon name="lock" /> Cần đăng nhập thành viên</h2>
                <p className="muted">Trang này hiện điểm, voucher và hóa đơn của riêng bạn. Đăng nhập bằng số điện thoại để xem.</p>
                <div className="row">
                  <Link className="btn btn-primary" to={screenPath("F1.8.1") + "#dang-nhap"} state={{ from: loc.pathname }}>Đăng nhập</Link>
                  <Link className="btn btn-secondary" to={screenPath("F1.8.1")}>Đăng ký thành viên</Link>
                </div>
              </div>
            </div>
          </div>
        ) : children}
      </div>

      {!meta.nofoot && (
        <footer className="site-f" id="lien-he">
          <div className="site-in site-f-grid">
            <div><Link className="site-logo" to="/"><Logo /></Link><p className="mt-3">Bia tươi mát lạnh, mồi ngon đậm vị quê. Nơi anh em tan ca ghé lại, cụng ly và kể chuyện.</p></div>
            <div><h4>Địa chỉ</h4><p>Số 18 đường Ven Sông, phường Bến Quê<br />Mở cửa 10:00 – 24:00 hằng ngày</p></div>
            <div><h4>Đặt bàn</h4><p>Hotline <b>0123 456 789</b><br /><Link to={screenPath("F1.8.4")}>Đặt bàn trực tuyến</Link></p></div>
            <div><h4>Khám phá</h4><p><Link to="/thuc-don">Thực đơn</Link><br /><Link to={screenPath("F1.8.1")}>Sông Quê Club</Link><br /><Link to={screenPath("F1.0.1")}>Nhân viên đăng nhập</Link></p></div>
          </div>
          <div className="site-in site-f-bot"><span>© 2026 Quán nhậu Sông Quê</span><span>Đã uống rượu bia, không lái xe. Quán hỗ trợ gọi xe và lái hộ.</span></div>
        </footer>
      )}
    </>
  );
}

/* Gọi món qua QR tại bàn: đầu trang gọn; màn báo số bàn lên khung bằng useTenBan */
const DatTenBan = createContext(() => {});
export function useTenBan(ten) {
  const dat = useContext(DatTenBan);
  useEffect(() => { if (ten) dat(ten); }, [ten, dat]);
}
export function QrFrame({ scope, children }) {
  useBodyClass("is-site");
  const [ban, setBan] = useState("Bàn");
  return (
    <>
      <header className="site-h is-qr">
        <div className="site-in">
          <BackLink className="tb-btn" to="/" title="Quay lại" aria-label="Quay lại"><Icon name="arrow-left" /></BackLink>
          <Link className="site-logo" to="/"><Logo /></Link>
          <span className="grow" />
          <span className="qr-table"><Icon name="armchair" />{ban}</span>
        </div>
      </header>
      <div className={"site-main " + scope}><DatTenBan.Provider value={setBan}>{children}</DatTenBan.Provider></div>
    </>
  );
}
