import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { BFD, GROUPS, P2R, PARENT, PERSONAS, ROLES, findLeaf, screenPath } from "../data/bfd";
import { USE_MOCK } from "../api/client";
import { authApi, thongBaoApi } from "../api/services";
import { useApi } from "../api/useApi";
import { Icon } from "./Icon";
import { BackLink, Logo, NhanSoLieuMau, ScreenContext, initials, useBodyClass, useClickAway } from "./common";
import { docPhien, khoaMan, store, useSessionVersion } from "./session";
import { useDongHo } from "./dongHo";
import { khongDau } from "./tien";

/* Tài khoản của màn: luôn là tài khoản đang đăng nhập. ScreenPage đã chặn màn mà tài khoản
   không được dùng (NoAccess), nên ở đây không tự đổi sang tài khoản khác nữa.
   Dự phòng pageRole chỉ để không lỗi khi phiên vừa bị xóa (đăng xuất), không ghi lại vào phiên. */
function resolveAccount(code, meta) {
  const leaf = findLeaf(code);
  const personaKey = meta.persona || leaf.p;
  const pageRole = P2R[personaKey];
  let role = store.get("sq-role");
  if (!role || !ROLES[role] || !ROLES[role].leaves.includes(code)) role = ROLES[pageRole] ? pageRole : "chuquan";
  const r = ROLES[role];
  const persona = PERSONAS[personaKey];
  const isStation = r.kind === "station";
  let who, dutyTitle = "";
  const phien = USE_MOCK ? null : docPhien();
  if (phien) {
    /* Người thao tác và ca do máy chủ trả về (GET /auth/toi) */
    who = { name: phien.hoTen || r.label, shift: phien.ca };
    dutyTitle = phien.chucDanh;
  } else if (isStation) {
    const duty = store.get("sq-duty-" + role) || (role === pageRole && persona ? persona.name : r.who.name);
    (r.crew || []).forEach((c) => { const [n, t] = c.split("|"); if (n === duty) dutyTitle = t; });
    who = { name: duty, shift: role === pageRole && persona ? persona.shift : r.who.shift };
  } else {
    who = role === pageRole ? persona || r.who : r.who;
  }
  return { leaf, role, r, who, isStation, dutyTitle };
}

/* Bấm thông báo thì mở màn xử lý việc đó: lấy màn đầu tiên trong danh sách mà tài khoản được dùng */
const MAN_CUA_TB = {
  dat_ban: ["F1.1.2", "F1.1.5"], ban: ["F1.1.1", "F1.2.1"], khu_vuc: ["F1.1.1"], yeu_cau_decor: ["F1.1.6", "F1.1.5", "F1.5.7"], viec_decor: ["F1.1.8", "F1.1.7"],
  huy_mon: ["F1.2.3", "F1.2.1"], phieu_khach_bo_ve: ["F1.2.3", "F1.2.1", "F1.1.1"], dong_order: ["F1.2.5", "F1.2.1", "F1.2.4"], mon: ["F1.3.5", "F1.3.4", "F1.2.1"], de_nghi_giam_gia: ["F1.5.4", "F1.5.1"],
  phieu_hoan_tien: ["F1.5.6"], phieu_thu_coc: ["F1.5.8"], phieu_hoan_coc: ["F1.5.8"], phieu_chot_ca: ["F1.5.9"], dong_kiem_ke: ["F1.4.10"],
  phieu_de_nghi_nhap: ["F1.4.3"], phieu_nhap: ["F1.4.4"], phieu_xuat: ["F1.4.6", "F1.4.9"], nguyen_lieu: ["F1.4.11"], lich_ca_tuan: ["F1.6.2", "F1.6.8"],
  phan_ca: ["F1.6.8"], phieu_doi_ca: ["F1.6.5"], de_xuat_thoi_gian_chuan: ["F1.3.2"],
};
const manCuaThongBao = (n, leaves) => (n.bang === "don_goi_mon" ? (n.loai === "Chờ duyệt" ? ["F1.5.4"] : ["F1.5.1", "F1.2.1", "F1.1.1"]) : MAN_CUA_TB[n.bang] || []).find((c) => leaves.includes(c));

/* F1.0.1: không thao tác 15 phút thì khóa màn hình; mở lại bằng PIN người trực (máy) hoặc mật khẩu (tài khoản cá nhân).
   Giao diện chỉ kiểm định dạng; PIN đúng hay sai do máy chủ kiểm. phut = null: máy không tự khóa (bếp, bar). */
const KHOA_SAU_PHUT = 15;
const PIN_HOP_LE = /^\d{4,6}$/;

function useNguoiCoTheTruc(isStation, role) {
  const { data } = useApi(() => (isStation && ROLES[role].crew ? authApi.coTheTruc(role) : Promise.resolve([])), [isStation, role]);
  return data || [];
}

function useIdleLock(phut) {
  const khoa = khoaMan.dangKhoa(); /* AppFrame vẽ lại theo useSessionVersion */
  useLayoutEffect(() => {
    if (khoa || !phut) return;
    const ms = phut * 60 * 1000;
    let t;
    const kiem = () => {
      const con = khoaMan.conLai(ms);
      if (con <= 0) khoaMan.khoa();
      else t = setTimeout(kiem, con);
    };
    /* Máy vừa ngủ dậy: hẹn giờ có thể chưa chạy, nên quá hạn rồi thì khóa chứ không đếm lại */
    const thaoTac = () => { if (khoaMan.conLai(ms) <= 0) khoaMan.khoa(); else khoaMan.thaoTac(); };
    const evs = ["pointerdown", "pointermove", "keydown", "wheel", "touchstart"];
    kiem();
    evs.forEach((e) => window.addEventListener(e, thaoTac, { passive: true }));
    return () => { clearTimeout(t); evs.forEach((e) => window.removeEventListener(e, thaoTac)); };
  }, [khoa, phut]);
  return khoa;
}

function LockScreen({ crew, role, who, isStation }) {
  const [nguoi, setNguoi] = useState(who.name);
  const [ma, setMa] = useState("");
  const [loi, setLoi] = useState("");
  const mo = async (e) => {
    e.preventDefault();
    if (isStation && !PIN_HOP_LE.test(ma)) return setLoi("PIN gồm 4–6 chữ số.");
    if (!isStation && !ma) return setLoi("Nhập mã PIN để mở khóa.");
    try {
      if (isStation && nguoi !== who.name) await authApi.nhanMay(role, crew.find((c) => c.ten === nguoi), ma);
      else await authApi.moKhoa(ma);
    } catch (ex) {
      setLoi(ex.message);
    }
  };
  return (
    <div className="overlay" style={{ position: "fixed", zIndex: 100 }} role="dialog" aria-modal="true" aria-labelledby="khoa-h">
      <form className="modal" onSubmit={mo}>
        <div className="modal-h"><h3 id="khoa-h"><Icon name="lock" /> Màn hình đã khóa</h3></div>
        <div className="modal-b stack">
          <p className="sm muted">Không thao tác 15 phút nên {isStation ? "máy" : "tài khoản"} tự khóa. Dữ liệu đang làm dở vẫn giữ nguyên.</p>
          {isStation ? (
            <>
              <div className="field">
                <label htmlFor="khoa-nguoi">Người trực máy</label>
                <select id="khoa-nguoi" className="input" value={nguoi} onChange={(e) => setNguoi(e.target.value)}>
                  {!crew.some((c) => c.ten === who.name) && <option value={who.name}>{who.name}</option>}
                  {crew.map((c) => <option key={c.ten} value={c.ten}>{c.ten}, {c.viTri}</option>)}
                </select>
              </div>
              <div className="field">
                <label htmlFor="khoa-ma">PIN cá nhân</label>
                <input id="khoa-ma" className="input" type="password" inputMode="numeric" maxLength={6} autoFocus value={ma} onChange={(e) => { setMa(e.target.value.replace(/\D/g, "")); setLoi(""); }} />
              </div>
            </>
          ) : (
            <div className="field">
              <label htmlFor="khoa-ma">Mã PIN của {who.name}</label>
              <input id="khoa-ma" className="input" type="password" autoFocus value={ma} onChange={(e) => { setMa(e.target.value); setLoi(""); }} />
            </div>
          )}
          {loi && <div className="errmsg"><Icon name="alert-circle" /><span>{loi}</span></div>}
        </div>
        <div className="modal-f">
          <Link className="btn btn-text" to={screenPath("F1.0.1")} onClick={() => authApi.dangXuat()}>Đăng xuất</Link>
          <button className="btn btn-primary" type="submit">Mở khóa</button>
        </div>
      </form>
    </div>
  );
}

export default function AppFrame({ code, meta, scope, children }) {
  useSessionVersion();
  const navigate = useNavigate();
  const { leaf, role, r, who, isStation, dutyTitle } = resolveAccount(code, meta);
  /* Màn đã nối API (meta.api) dùng đồng hồ hệ thống; màn còn số liệu mẫu giữ giờ kịch bản của mẫu */
  const dongHo = useDongHo(!!meta.api);
  const day = dongHo ? dongHo.ngay : meta.day || "Thứ Bảy 14/11/2026";
  const time = dongHo ? dongHo.gio : meta.time || "20:31";
  const crew = useNguoiCoTheTruc(isStation, role);
  /* Vào lại ứng dụng: lấy lại người thao tác và ca hiện tại; phiên hết hạn thì client.js đưa về đăng nhập */
  useEffect(() => { if (!USE_MOCK) authApi.lamMoiPhien().catch(() => {}); }, []);
  const tb = useApi(() => thongBaoApi.danhSach(r.notes || []), [role, who.name]);
  const { reload: taiThongBao } = tb;
  useEffect(() => {
    if (USE_MOCK) return;
    const t = setInterval(taiThongBao, 30000);
    return () => clearInterval(t);
  }, [taiThongBao]);
  const notes = tb.data ? tb.data.dong : [];
  const soChuaDoc = tb.data ? tb.data.chuaDoc : 0;
  const moThongBao = async (n) => {
    if (USE_MOCK) return;
    if (!n.daDoc) await thongBaoApi.daDoc(n.id).then(taiThongBao, taiThongBao);
    const man = manCuaThongBao(n, r.leaves);
    if (man) navigate(screenPath(man));
  };
  /* "Chủ nhật 15/11/2026, Ngày kinh doanh 14/11/2026": phần sau xuống dòng nhỏ để thanh đầu đủ chỗ cho tên màn */
  const [homNay, ngayKd] = day.split(", ");

  useBodyClass("is-app", (r.dark || leaf.d === "kds") && "theme-dark");

  const [menuOpen, setMenuOpen] = useState(false);
  const [pop, setPop] = useState(null);
  const [q, setQ] = useState("");
  const qRef = useRef(null);
  useBodyClass(menuOpen && "menu-open");
  const closePop = useCallback(() => setPop(null), []);
  useClickAway(!!pop, closePop);
  useEffect(() => { setMenuOpen(false); setPop(null); setQ(""); }, [code]);
  useEffect(() => {
    if (!menuOpen) return;
    const t = setTimeout(() => qRef.current && qRef.current.focus(), 150);
    const onKey = (e) => { if (e.key === "Escape") setMenuOpen(false); };
    document.addEventListener("keydown", onKey);
    return () => { clearTimeout(t); document.removeEventListener("keydown", onKey); };
  }, [menuOpen]);

  /* Menu theo nhóm nghiệp vụ, chỉ các màn tài khoản được dùng */
  const groups = useMemo(() => {
    const g = {};
    r.leaves.forEach((c) => { const k = c.split(".").slice(0, 2).join("."); (g[k] = g[k] || []).push(c); });
    const order = (c) => BFD.findIndex((x) => x.c === c);
    return Object.keys(GROUPS).filter((k) => g[k]).map((k) => ({ key: k, ...GROUPS[k], items: g[k].slice().sort((a, b) => order(a) - order(b)).map(findLeaf) }));
  }, [r]);
  const ql = khongDau(q.trim());

  const togglePop = (name) => (e) => { e.stopPropagation(); setPop((p) => (p === name ? null : name)); };
  const logout = () => authApi.dangXuat();
  /* Đổi người trực máy: người nhận máy nhập PIN cá nhân (F1.0.1) */
  const [pinFor, setPinFor] = useState(null);
  const [pin, setPin] = useState("");
  const [pinLoi, setPinLoi] = useState("");
  const setDuty = (c) => (e) => { e.preventDefault(); if (c.ten === who.name) return; setPinFor(c); setPin(""); setPinLoi(""); };
  const nhanMay = async (e) => {
    e.preventDefault();
    if (!PIN_HOP_LE.test(pin)) return setPinLoi("PIN gồm 4–6 chữ số.");
    try {
      await authApi.nhanMay(role, pinFor, pin);
      setPinFor(null); setPop(null);
    } catch (ex) {
      setPinLoi(ex.message);
    }
  };
  useEffect(() => { if (pop !== "user") setPinFor(null); }, [pop]);
  const khoa = useIdleLock(USE_MOCK || !isStation ? KHOA_SAU_PHUT : (docPhien() || {}).phutTuKhoa);

  /* Nút quay lại: mọi màn trừ màn làm việc chính của tài khoản */
  let backTo = null;
  if (code !== r.home) {
    const par = PARENT[code];
    backTo = screenPath(par && r.leaves.includes(par) && par !== code ? par : r.home);
  }
  const ctx = (who.shift || "") + (meta.area ? ", Khu " + meta.area : "");
  const login = screenPath("F1.0.1");

  return (
    <ScreenContext.Provider value={{ day, time, shift: who.shift, role, who: who.name, dutyTitle }}>
      <header className="topbar">
        <button className="tb-btn" aria-label="Mở menu" onClick={() => setMenuOpen(true)}><Icon name="menu" /></button>
        <Link className="tb-logo" to={screenPath(r.home)}><Logo /></Link>
        <span className="tb-sep" />
        {backTo && <BackLink className="tb-btn tb-back" to={backTo} title="Quay lại" aria-label="Quay lại"><Icon name="arrow-left" /></BackLink>}
        <span className="tb-page">{leaf.n}</span>
        <span className="grow" />
        {ctx && <span className="tb-ctx"><Icon name="clock-3" />{ctx}</span>}
        <NhanSoLieuMau meta={meta} />
        <span className="tb-time">{homNay}, <b>{time}</b>{ngayKd && <small>{ngayKd}</small>}</span>
        <div className="tb-pop-wrap">
          <button className="tb-btn" aria-label="Thông báo" onClick={togglePop("noti")}>
            <Icon name="bell" />
            {soChuaDoc ? <span className="badge">{soChuaDoc}</span> : null}
          </button>
          <div className={"tb-pop" + (pop === "noti" ? " show" : "")} onClick={(e) => e.stopPropagation()}>
            <div className="pop-h">Thông báo</div>
            {notes.map((n) => <a className={"pop-i" + (n.daDoc ? " muted" : "")} href="#" key={n.id} onClick={(e) => { e.preventDefault(); moThongBao(n); }}><Icon name={n.daDoc ? "check" : "dot"} /><span>{n.noiDung}{n.gio && <small>{n.gio}</small>}</span></a>)}
            {!notes.length && <div className="pop-i muted">{tb.error ? tb.error.message : "Không có thông báo"}</div>}
            {!USE_MOCK && soChuaDoc > 0 && (
              <a className="pop-i" href="#" onClick={(e) => { e.preventDefault(); thongBaoApi.daDocHet().then(taiThongBao, taiThongBao); }}><Icon name="check" />Đánh dấu đã đọc hết</a>
            )}
          </div>
        </div>
        <div className="tb-pop-wrap">
          <button className="tb-user" onClick={togglePop("user")}>
            <span className="avatar">{initials(who.name)}</span>
            <span className="tb-who"><b>{who.name}</b><small>{isStation && <Icon name={r.icon} className="ic-xs" />}{r.label}</small></span>
            <Icon name="chevron-down" />
          </button>
          <div className={"tb-pop" + (pop === "user" ? " show" : "")} onClick={(e) => e.stopPropagation()}>
            {isStation ? (
              <>
                <div className="pop-h">{r.label}, người trực máy</div>
                {crew.map((c) => {
                  const { ten: n, viTri: t } = c;
                  return (
                    <a className={"pop-i" + (n === who.name ? " on" : "")} href="#" key={n} onClick={setDuty(c)}>
                      <span className="avatar">{initials(n)}</span>
                      <span className="grow">{n}<small>{t}</small></span>
                      {n === who.name && <Icon name="check" />}
                    </a>
                  );
                })}
                {pinFor && (
                  <form className="stack" style={{ padding: "8px 16px 12px" }} onSubmit={nhanMay}>
                    <label className="sm" htmlFor="pin-nhan">PIN của <b>{pinFor.ten}</b> để nhận máy</label>
                    <input id="pin-nhan" className="input sm" type="password" inputMode="numeric" maxLength={6} autoFocus value={pin} onChange={(e) => { setPin(e.target.value.replace(/\D/g, "")); setPinLoi(""); }} />
                    {pinLoi && <div className="errmsg"><Icon name="alert-circle" /><span>{pinLoi}</span></div>}
                    <div className="row">
                      <button type="button" className="btn btn-text btn-sm" onClick={() => setPinFor(null)}>Hủy</button>
                      <button type="submit" className="btn btn-primary btn-sm grow">Nhận máy</button>
                    </div>
                  </form>
                )}
                <div className="pop-sep" />
                <Link className="pop-i" to={login} onClick={logout}><Icon name="lock" />Khóa máy và đăng xuất</Link>
              </>
            ) : (
              <>
                {r.leaves.includes("F1.6.8") && <Link className="pop-i" to={screenPath("F1.6.8")}><Icon name="id-card" />Trang cá nhân: lịch ca, công, lỗi</Link>}
                <Link className="pop-i" to={login + "#doi-mat-khau"}><Icon name="key-round" />Đổi mật khẩu</Link>
                <Link className="pop-i" to={login} onClick={logout}><Icon name="log-out" />Đăng xuất</Link>
              </>
            )}
          </div>
        </div>
      </header>

      <aside className="drawer-nav">
        <div className="dw-top">
          <Link className="tb-logo" to={screenPath(r.home)}><Logo /></Link>
          <button className="tb-btn" aria-label="Đóng menu" onClick={() => setMenuOpen(false)}><Icon name="x" /></button>
        </div>
        {isStation ? (
          <div className="dw-me">
            <span className="avatar lg"><Icon name={r.icon} /></span>
            <div><b>{r.label}</b><small>Người trực: {who.name}{dutyTitle ? ", " + dutyTitle : ""}</small></div>
          </div>
        ) : (
          <div className="dw-me">
            <span className="avatar lg">{initials(who.name)}</span>
            <div><b>{who.name}</b><small>{r.label}{who.shift ? ", " + who.shift : ""}</small></div>
          </div>
        )}
        <div className="dw-search"><Icon name="search" /><input ref={qRef} placeholder="Tìm chức năng" value={q} onChange={(e) => setQ(e.target.value)} /></div>
        <nav className="dw-nav">
          {groups.map((g) => {
            const items = g.items.filter((L) => khongDau(L.n).includes(ql));
            if (!items.length) return null;
            return (
              <div className="dw-g" key={g.key}>
                <div className="dw-gh"><Icon name={g.ic} />{g.n}</div>
                {items.map((L) => (
                  <Link key={L.c} className={"dw-i" + (L.c === code ? " on" : "")} to={screenPath(L.c)} onClick={() => setMenuOpen(false)}>{L.n}</Link>
                ))}
              </div>
            );
          })}
        </nav>
        <div className="dw-foot">
          <Link to={login} onClick={logout}><Icon name={isStation ? "lock" : "log-out"} />{isStation ? "Khóa máy và đăng xuất" : "Đăng xuất"}</Link>
        </div>
      </aside>
      <div className="scrim" onClick={() => setMenuOpen(false)} />

      <div className={"app-main" + (r.tablet || leaf.d === "tablet" ? " tab-app" : "") + " " + scope} style={khoa ? { display: "none" } : undefined}>{children}</div>
      {khoa && <LockScreen crew={crew} role={role} who={who} isStation={isStation} />}
    </ScreenContext.Provider>
  );
}
