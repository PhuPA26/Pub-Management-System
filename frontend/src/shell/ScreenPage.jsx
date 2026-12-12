import { useEffect, useLayoutEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { ROLES, findLeaf } from "../data/bfd";
import AppFrame from "./AppFrame";
import KioskFrame from "./KioskFrame";
import NoAccess from "./NoAccess";
import SiteFrame, { QrFrame } from "./SiteFrame";
import { fitTables } from "./behaviors";
import { store, useSessionVersion } from "./session";
import NotFound from "../pages/NotFound";

/* Mỗi lá BFD là một file src/screens/F1-x-y.jsx, tải khi mở màn */
const modules = import.meta.glob("../screens/F1-*.jsx");
const loaderOf = (id) => modules[`../screens/${id}.jsx`];

/* Đường dẫn /man-hinh/F1-x-y: tải màn và đặt vào khung theo meta.frame
   app (mặc định) hệ thống nội bộ · site trang khách · qr gọi món tại bàn · kiosk máy chấm công · bare không khung */
export default function ScreenPage() {
  useSessionVersion();
  const { file: id } = useParams();
  const [mod, setMod] = useState(null);
  const load = loaderOf(id);

  useEffect(() => {
    let live = true;
    if (load) load().then((m) => live && setMod({ id, Comp: m.default, meta: m.meta || {} }));
    return () => { live = false; };
  }, [id, load]);

  const code = id.replace(/-/g, ".");
  const leaf = findLeaf(code);
  const ready = mod && mod.id === id;
  const frame = ready ? mod.meta.frame || "app" : null;

  useEffect(() => {
    if (!ready || !leaf) return;
    document.title = frame === "bare" ? "Đăng nhập – Sông Quê" : leaf.n + " – Sông Quê";
  }, [ready, frame, leaf]);
  useLayoutEffect(() => { if (ready) fitTables(); }, [ready, id]);

  if (!load || !leaf) return <NotFound />;
  if (!ready) return null;

  const { Comp, meta } = mod;
  const scope = "pg-" + id;
  const page = <Comp />;
  switch (frame) {
    case "site": return <SiteFrame id={id} meta={meta} title={leaf.n} scope={scope}>{page}</SiteFrame>;
    case "qr": return <QrFrame meta={meta} scope={scope}>{page}</QrFrame>;
    case "kiosk": {
      /* Máy chấm công cũng là tài khoản máy: chỉ mở sau khi đăng nhập may.chamcong ở F1.0.1 */
      const r = ROLES[store.get("sq-role")];
      if (!r || !r.leaves.includes(code)) return <NoAccess code={code} />;
      return <KioskFrame meta={meta} scope={scope}>{page}</KioskFrame>;
    }
    case "bare": return <div className={scope}>{page}</div>;
    default: {
      /* Màn nội bộ chỉ mở khi tài khoản đang đăng nhập được dùng màn đó (không tự đổi tài khoản) */
      const r = ROLES[store.get("sq-role")];
      if (!r || !r.leaves.includes(code)) return <NoAccess code={code} />;
      return <AppFrame code={code} meta={meta} scope={scope}>{page}</AppFrame>;
    }
  }
}
