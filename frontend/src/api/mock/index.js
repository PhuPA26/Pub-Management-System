/* Máy chủ giả lập: khớp đường dẫn REST và trả dữ liệu trong ./db.js.
   Mỗi mục routes là một endpoint mà backend thật cần làm, cùng đường dẫn và hình dạng dữ liệu. */
import { ROLES } from "../../data/bfd";
import { ApiError } from "../errors";
import * as db from "./db";
import { bayGio, moOrder, orderMo, routesLuong, viecCuaOrder } from "./luong";

const delay = (ms) => new Promise((r) => setTimeout(r, ms));
const clone = (x) => JSON.parse(JSON.stringify(x));
const fail = (status, message) => { const e = new Error(message); e.status = status; throw e; };

/* Đặt trước bị chiếm bàn bởi khách vãng lai, chờ chuyển bàn ở F1.1.2 (giữ trong bộ nhớ) */
const DAT_CAN_CHUYEN = [];

/* Nhãn trạng thái bàn của CSDL (thiết kế backend 17) */
const NHAN_BAN = { trong: "Trống", dat: "Đã đặt", "phuc-vu": "Đang phục vụ", "cho-tt": "Chờ thanh toán", "cho-don": "Chờ dọn" };
const NGAY = "2026-11-14 ";
const giay = (hm) => (hm ? NGAY + hm + ":00" : null);
const khuCua = (ma) => { const k = db.khuVuc.find((x) => x.ma === ma); return { ma: k.ma, ten: k.ten, loaiXep: k.loai === "vip" ? "VIP" : "Thường" }; };
const banRa = (x) => ({
  ma: x.ma, khuVuc: khuCua(x.khuVuc), soCho: x.soCho, trangThai: NHAN_BAN[x.trangThai], lienKe: x.lienKe, phucVu: x.phucVu, sapDen: !!x.sapDen,
  order: x.gioVao ? { soKhach: x.soKhach, gioVao: giay(x.gioVao), banChinh: x.ghepVoi || x.ma, banGhep: x.ghep || [], vaiBan: x.ghepVoi ? "Bàn ghép" : "Bàn chính" } : null,
  datTruoc: x.gioHen ? { tenKhach: x.datTruoc ? x.datTruoc.ten : "Khách đặt trước", soKhach: x.datTruoc ? x.datTruoc.soKhach : null, gioHen: giay(x.gioHen) } : null,
});
const LOAI_MAY = { thungan: "Thu ngân", phucvu: "Phục vụ", bep: "Bếp", bar: "Quầy bar", kho: "Kho", chamcong: "Chấm công" };
const VAI = { chuquan: "CHU_QUAN", quanly: "QUAN_LY_CA", beptruong: "BEP_BAR", nhanvien: "PHUC_VU" };
let mayDangMo = null;
const coTheTruc = (k) => (ROLES[k].crew || []).map((c) => { const [n, t] = c.split("|"); return { nhanVien: { hoTen: n }, tenDangNhap: n, viTri: t, dangTruc: false }; });

const routes = {
  /* ----- Đăng nhập (F1.0.1) ----- */
  "POST /auth/dang-nhap": (_, body) => {
    const key = Object.keys(ROLES).find((k) => ROLES[k].kind === "personal" && ROLES[k].user === (body.tenDangNhap || "").trim().toLowerCase());
    if (!key || !body.matKhau) fail(401, "Sai tên đăng nhập hoặc mật khẩu.");
    return { token: "mock-" + key, taiKhoan: { loai: "Cá nhân", tenDangNhap: ROLES[key].user }, nguoiThaoTac: { hoTen: ROLES[key].who.name }, vaiTro: [VAI[key]], laBepTruong: key === "beptruong" };
  },
  "POST /auth/may": (_, body) => {
    const key = Object.keys(ROLES).find((k) => ROLES[k].kind === "station" && ROLES[k].user === body.may);
    if (!key) fail(401, "Máy không hợp lệ.");
    mayDangMo = key;
    return { token: "mock-" + key, taiKhoan: { loai: "Máy", loaiMay: LOAI_MAY[key], tenDangNhap: body.may }, nguoiThaoTac: null, vaiTro: [], coTheTruc: coTheTruc(key) };
  },
  "POST /auth/may/nhan-may": (_, body) => ({ taiKhoan: { loai: "Máy", loaiMay: LOAI_MAY[mayDangMo] }, nguoiThaoTac: { hoTen: body.tenDangNhap }, vaiTro: [] }),
  "POST /auth/may/giao-may": () => ({ ok: true }),
  "POST /auth/mo-khoa": () => ({ ok: true }),
  "POST /auth/doi-mat-khau": () => ({ ok: true }),

  /* ----- Sơ đồ bàn (F1.1.1) ----- */
  "GET /khu-vuc": () =>
    db.khuVuc.map((k) => ({ ...khuCua(k.ma), soBan: db.ban.filter((x) => x.khuVuc === k.ma).length, soBanTrong: db.ban.filter((x) => x.khuVuc === k.ma && x.trangThai === "trong").length })),
  "GET /ban": (_, __, q) => ({ duLieu: db.ban.filter((x) => !q.khuVuc || x.khuVuc === q.khuVuc).map(banRa) }),
  "GET /dat-ban": () => ({ duLieu: [], tongSo: 1 }),
  "POST /ban/yeu-cau-vip": () => ({ quanLyCa: [ROLES.quanly.who.name] }),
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
    const gioVao = body.gioVao || bayGio().slice(11, 16);
    /* QT-BG-02: bàn Trống có khách đặt sắp đến vẫn xếp được khách vãng lai (đã cảnh báo ở màn);
       khi đó đặt trước cần chuyển sang bàn khác ở danh sách đặt bàn (F1.1.2) */
    const datCanChuyen = t.datTruoc && !body.nhanDatTruoc ? { tenKhach: t.datTruoc.ten, soKhach: t.datTruoc.soKhach, gioHen: giay(t.gioHen) } : null;
    if (datCanChuyen) DAT_CAN_CHUYEN.push({ ...datCanChuyen, tuBan: ma });
    Object.assign(t, { trangThai: "phuc-vu", soKhach: body.soKhach, gioVao, gioHen: undefined, sapDen: false, datTruoc: undefined, ghep: ghep.map((g) => g.ma) });
    ghep.forEach((g) => Object.assign(g, { trangThai: "phuc-vu", gioVao, ghepVoi: ma }));
    moOrder(t);
    return { ...banRa(t), datCanChuyen, canhBao: [] };
  },
};

const KHU_CUA_TOI = "T1"; /* máy phục vụ giả lập trực tầng 1 */
const tatCa = {
  ...routes,
  ...routesLuong,
  "GET /phuc-vu/ban-cua-toi": () => ({
    khuVucId: 1, thongBao: [],
    ban: db.ban.filter((x) => x.khuVuc === KHU_CUA_TOI).map((x) => {
      const r = banRa(x), o = orderMo(x.ghepVoi || x.ma);
      return r.order && o ? { ...r, order: { ...r.order, ...viecCuaOrder(o) } } : r;
    }),
  }),
};

const compiled = Object.entries(tatCa).map(([key, fn]) => {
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
