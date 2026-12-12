/* Máy chủ giả lập: khớp đường dẫn REST và trả dữ liệu trong ./db.js.
   Mỗi mục routes là một endpoint mà backend thật cần làm, cùng đường dẫn và hình dạng dữ liệu. */
import { ROLES } from "../../data/bfd";
import { ApiError } from "../errors";
import * as db from "./db";

const delay = (ms) => new Promise((r) => setTimeout(r, ms));
const clone = (x) => JSON.parse(JSON.stringify(x));
const fail = (status, message) => { const e = new Error(message); e.status = status; throw e; };

/* Đặt trước bị chiếm bàn bởi khách vãng lai, chờ chuyển bàn ở F1.1.2 (giữ trong bộ nhớ) */
const DAT_CAN_CHUYEN = [];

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
    /* QT-BG-01: bàn Trống, hoặc bàn Đã đặt khi đúng khách đã đặt đến nhận */
    if (t.trangThai === "dat") {
      if (!body.nhanDatTruoc) fail(409, `Bàn ${ma} đã đặt cho ${t.datTruoc ? t.datTruoc.ten : "khách khác"} lúc ${t.gioHen}; chỉ xếp cho đúng khách đã đặt.`);
    } else if (t.trangThai !== "trong") {
      fail(409, `Bàn ${ma} không còn Trống.`);
    }
    /* Ghép bàn: chỉ bàn Trống nằm trong danh sách liền kề của bàn chính */
    const ghep = (body.ghep || []).map((m) => {
      const g = db.ban.find((x) => x.ma === m);
      if (!g || !t.lienKe.includes(m)) fail(409, `Bàn ${m} không liền kề ${ma}.`);
      if (g.trangThai !== "trong") fail(409, `Bàn ${m} không còn Trống nên không ghép được.`);
      return g;
    });
    const gioVao = body.gioVao || "18:40";
    /* QT-BG-02: bàn Trống có khách đặt sắp đến vẫn xếp được khách vãng lai (đã cảnh báo ở màn);
       khi đó đặt trước cần chuyển sang bàn khác ở danh sách đặt bàn (F1.1.2) */
    const datCanChuyen = t.datTruoc && !body.nhanDatTruoc ? { ...t.datTruoc, gioHen: t.gioHen } : null;
    if (datCanChuyen) DAT_CAN_CHUYEN.push({ ...datCanChuyen, tuBan: ma });
    Object.assign(t, { trangThai: "phuc-vu", soKhach: body.soKhach, gioVao, gioHen: undefined, sapDen: false, datTruoc: undefined, ghep: ghep.map((g) => g.ma) });
    ghep.forEach((g) => Object.assign(g, { trangThai: "phuc-vu", gioVao, ghepVoi: ma }));
    return { ...t, datCanChuyen };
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
