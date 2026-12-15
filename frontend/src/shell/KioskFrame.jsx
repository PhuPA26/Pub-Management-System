import { Link } from "react-router-dom";
import { screenPath } from "../data/bfd";
import { Icon } from "./Icon";
import { Logo, ScreenContext, useBodyClass } from "./common";
import { store } from "./session";
import { authApi } from "../api/services";

/* Máy chấm công tại quầy */
export default function KioskFrame({ meta = {}, scope, children }) {
  useBodyClass("is-app");
  const day = meta.day || "Thứ Bảy 14/11/2026";
  const time = meta.time || "20:31";
  return (
    <ScreenContext.Provider value={{ day, time, shift: "" }}>
      <header className="topbar">
        <span className="tb-logo"><Logo /></span>
        <span className="tb-sep" />
        <span className="tb-page">Máy chấm công · Quầy thu ngân</span>
        <span className="grow" />
        <span className="tb-time">{day} · <b>{time}</b></span>
        <Link className="tb-btn" to={screenPath("F1.0.1")} onClick={() => { authApi.dangXuat(); store.del("sq-role"); }} title="Khóa máy chấm công và đăng xuất" aria-label="Khóa máy chấm công và đăng xuất"><Icon name="log-out" /></Link>
      </header>
      <div className={"app-main tab-app " + scope}>{children}</div>
    </ScreenContext.Provider>
  );
}
