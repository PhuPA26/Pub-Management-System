import { Link } from "react-router-dom";
import { ROLES, findLeaf, screenPath } from "../data/bfd";
import { store, useSessionVersion } from "./session";

/* Màn báo không có quyền: thay cho việc tự đổi sang tài khoản khác khi mở đường dẫn một màn.
   Backend thật vẫn phải kiểm tra quyền theo phiên ở mọi API; màn này chỉ là lớp giao diện. */
export default function NoAccess({ code }) {
  useSessionVersion();
  const leaf = findLeaf(code);
  const r = ROLES[store.get("sq-role")];
  const duoc = Object.values(ROLES).filter((x) => x.leaves.includes(code)).map((x) => x.label);
  return (
    <div style={{ maxWidth: 600, margin: "80px auto", padding: 24, textAlign: "center" }}>
      <h1>{r ? "Không có quyền mở màn này" : "Cần đăng nhập"}</h1>
      <p className="mt-2"><b>{leaf.c} {leaf.n}</b></p>
      <p className="muted mt-2">
        {r ? `Tài khoản đang dùng (${r.label}) không được dùng màn này.` : "Màn này thuộc hệ thống quản lý của quán."}
        {duoc.length ? ` Màn dành cho: ${duoc.join(", ")}.` : ""}
      </p>
      <p className="mt-4 row" style={{ justifyContent: "center", gap: "12px" }}>
        {r && <Link className="btn btn-secondary" to={screenPath(r.home)}>Về màn chính của tôi</Link>}
        <Link className="btn btn-primary" to={screenPath("F1.0.1")} state={{ from: code }}>
          {r ? "Đăng nhập tài khoản khác" : "Đăng nhập"}
        </Link>
      </p>
    </div>
  );
}
