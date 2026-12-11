import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { BFD, GROUPS, P2R, PARENT, PERSONAS, ROLES, findLeaf, screenPath } from "../data/bfd";
import { authApi } from "../api/services";
import { Icon } from "./Icon";
import { BackLink, Logo, ScreenContext, initials, useBodyClass, useClickAway } from "./common";
import { store, useSessionVersion } from "./session";

/* Chọn tài khoản cho màn: giữ tài khoản đang đăng nhập nếu được dùng màn này,
   nếu không thì dùng tài khoản của người dùng mẫu của màn (như bản HTML). */
function resolveAccount(code, meta) {
  const leaf = findLeaf(code);
  const personaKey = meta.persona || leaf.p;
  const pageRole = P2R[personaKey];
  let role = store.get("sq-role");
  if (!role || !ROLES[role] || !ROLES[role].leaves.includes(code)) role = pageRole;
  const r = ROLES[role];
  const persona = PERSONAS[personaKey];
  const isStation = r.kind === "station";
  let who, dutyTitle = "";
  if (isStation) {
    const duty = store.get("sq-duty-" + role) || (role === pageRole && persona ? persona.name : r.who.name);
    (r.crew || []).forEach((c) => { const [n, t] = c.split("|"); if (n === duty) dutyTitle = t; });
    who = { name: duty, shift: role === pageRole && persona ? persona.shift : r.who.shift };
  } else {
    who = role === pageRole ? persona || r.who : r.who;
  }
  return { leaf, role, r, who, isStation, dutyTitle };
}

export default function AppFrame({ code, meta, scope, children }) {
  useSessionVersion();
  const { leaf, role, r, who, isStation, dutyTitle } = resolveAccount(code, meta);
  const day = meta.day || "Thứ Bảy 14/11/2026";
  const time = meta.time || "20:31";

  useEffect(() => { if (store.get("sq-role") !== role) store.set("sq-role", role); }, [role]);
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
  const ql = q.trim().toLowerCase();

  const togglePop = (name) => (e) => { e.stopPropagation(); setPop((p) => (p === name ? null : name)); };
  const logout = () => { authApi.dangXuat(); store.del("sq-role"); };
  const setDuty = (name) => (e) => { e.preventDefault(); store.set("sq-duty-" + role, name); setPop(null); };

  /* Nút quay lại: mọi màn trừ màn làm việc chính của tài khoản */
  let backTo = null;
  if (code !== r.home) {
    const par = PARENT[code];
    backTo = screenPath(par && r.leaves.includes(par) && par !== code ? par : r.home);
  }
  const ctx = (who.shift || "") + (meta.area ? " · Khu " + meta.area : "");
  const login = screenPath("F1.0.1");

  return (
    <ScreenContext.Provider value={{ day, time, shift: who.shift, role, who: who.name }}>
      <header className="topbar">
        <button className="tb-btn" aria-label="Mở menu" onClick={() => setMenuOpen(true)}><Icon name="menu" /></button>
        <Link className="tb-logo" to={screenPath(r.home)}><Logo /></Link>
        <span className="tb-sep" />
        {backTo && <BackLink className="tb-btn tb-back" to={backTo} title="Quay lại" aria-label="Quay lại"><Icon name="arrow-left" /></BackLink>}
        <span className="tb-page">{leaf.n}</span>
        <span className="grow" />
        {ctx && <span className="tb-ctx"><Icon name="clock-3" />{ctx}</span>}
        <span className="tb-time">{day} · <b>{time}</b></span>
        <div className="tb-pop-wrap">
          <button className="tb-btn" aria-label="Thông báo" onClick={togglePop("noti")}>
            <Icon name="bell" />
            {r.notes && r.notes.length ? <span className="badge">{r.notes.length}</span> : null}
          </button>
          <div className={"tb-pop" + (pop === "noti" ? " show" : "")} onClick={(e) => e.stopPropagation()}>
            <div className="pop-h">Thông báo</div>
            {(r.notes || []).map((n) => <div className="pop-i" key={n}><Icon name="dot" />{n}</div>)}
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
                <div className="pop-h">{r.label} · người trực máy</div>
                {(r.crew || []).map((c) => {
                  const [n, t] = c.split("|");
                  return (
                    <a className={"pop-i" + (n === who.name ? " on" : "")} href="#" key={n} onClick={setDuty(n)}>
                      <span className="avatar">{initials(n)}</span>
                      <span className="grow">{n}<small>{t}</small></span>
                      {n === who.name && <Icon name="check" />}
                    </a>
                  );
                })}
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
            <div><b>{r.label}</b><small>Người trực: {who.name}{dutyTitle ? " · " + dutyTitle : ""}</small></div>
          </div>
        ) : (
          <div className="dw-me">
            <span className="avatar lg">{initials(who.name)}</span>
            <div><b>{who.name}</b><small>{r.label}{who.shift ? " · " + who.shift : ""}</small></div>
          </div>
        )}
        <div className="dw-search"><Icon name="search" /><input ref={qRef} placeholder="Tìm chức năng" value={q} onChange={(e) => setQ(e.target.value)} /></div>
        <nav className="dw-nav">
          {groups.map((g) => {
            const items = g.items.filter((L) => L.n.toLowerCase().includes(ql));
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

      <div className={"app-main" + (r.tablet || leaf.d === "tablet" ? " tab-app" : "") + " " + scope}>{children}</div>
    </ScreenContext.Provider>
  );
}
