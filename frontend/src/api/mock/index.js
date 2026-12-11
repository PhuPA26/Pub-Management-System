/* Máy chủ giả lập: khớp đường dẫn REST và trả dữ liệu trong ./db.js.
   Mỗi mục routes là một endpoint mà backend thật cần làm, cùng đường dẫn và hình dạng dữ liệu. */
import { ROLES } from "../../data/bfd";
import { ApiError } from "../errors";
import * as db from "./db";

const delay = (ms) => new Promise((r) => setTimeout(r, ms));
const clone = (x) => JSON.parse(JSON.stringify(x));
const fail = (status, message) => { const e = new Error(message); e.status = status; throw e; };

const routes = {
  /* ----- Đăng nhập (F1.0.1) ----- */
  "POST /auth/dang-nhap": (_, body) => {
    const key = Object.keys(ROLES).find((k) => ROLES[k].kind === "personal" && ROLES[k].user === (body.tenDangNhap || "").trim().toLowerCase());
    if (!key || !body.matKhau) fail(401, "Sai tên đăng nhập hoặc mật khẩu.");
    return { token: "mock-" + key, taiKhoan: key };
  },
  "POST /auth/may": (_, body) => {
    if (!ROLES[body.may] || ROLES[body.may].kind !== "station") fail(401, "Máy không hợp lệ.");
    return { token: "mock-" + body.may, taiKhoan: body.may, nguoiTruc: body.nguoiTruc };
  },
  "POST /auth/doi-mat-khau": () => ({ ok: true }),

  /* ----- Sơ đồ bàn (F1.1.1) ----- */
  "GET /khu-vuc": () =>
    db.khuVuc.map((k) => ({ ...k, soBan: db.ban.filter((x) => x.khuVuc === k.ma).length, soBanTrong: db.ban.filter((x) => x.khuVuc === k.ma && x.trangThai === "trong").length })),
  "GET /ban": (_, __, q) => db.ban.filter((x) => !q.khuVuc || x.khuVuc === q.khuVuc),
  "POST /ban/:ma/xep": ({ ma }, body) => {
    const t = db.ban.find((x) => x.ma === ma);
    if (!t) fail(404, "Không có bàn " + ma);
    if (t.trangThai !== "trong") fail(409, `Bàn ${ma} không còn Trống.`);
    Object.assign(t, { trangThai: "phuc-vu", soKhach: body.soKhach, gioVao: body.gioVao || "18:40" });
    return t;
  },
};

const compiled = Object.entries(routes).map(([key, fn]) => {
  const [method, pattern] = key.split(" ");
  const names = [];
  const re = new RegExp("^" + pattern.replace(/:(\w+)/g, (_, n) => { names.push(n); return "([^/]+)"; }) + "$");
  return { method, re, names, fn };
});

export async function mockRequest(method, fullPath, body) {
  await delay(120);
  const [path, qs] = fullPath.split("?");
  const query = Object.fromEntries(new URLSearchParams(qs || ""));
  for (const r of compiled) {
    const m = r.method === method && path.match(r.re);
    if (!m) continue;
    const params = Object.fromEntries(r.names.map((n, i) => [n, decodeURIComponent(m[i + 1])]));
    try {
      return clone(r.fn(params, body || {}, query));
    } catch (e) {
      throw new ApiError(e.status || 500, e.message);
    }
  }
  throw new ApiError(404, `Giả lập chưa có ${method} ${path}`);
}
