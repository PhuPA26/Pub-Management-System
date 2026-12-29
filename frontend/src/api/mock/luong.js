/* Giả lập luồng gọi món → bếp → hóa đơn → thanh toán, trong bộ nhớ trang (tải lại trang là về đầu).
   Cùng đường dẫn và hình dạng dữ liệu với backend (thiết kế backend 18, 19) nhưng rút gọn: không giữ tồn theo
   nguyên liệu, không voucher, không điểm, không phụ thu. Quy tắc đầy đủ xem ở backend. */
import { store } from "../../shell/session";
import * as db from "./db";

const fail = (status, message) => { const e = new Error(message); e.status = status; throw e; };
const hai = (n) => String(n).padStart(2, "0");
/* Đồng hồ giả lập: 18:40 ngày 14/11/2026 lúc mở trang, rồi chạy theo giờ thật */
const MOC = new Date("2026-11-14T18:40:00").getTime() - Date.now();
const viet = (ms) => { const d = new Date(ms); return `${d.getFullYear()}-${hai(d.getMonth() + 1)}-${hai(d.getDate())} ${hai(d.getHours())}:${hai(d.getMinutes())}:${hai(d.getSeconds())}`; };
const ms = (s) => new Date(s.replace(" ", "T")).getTime();
export const bayGio = () => viet(Date.now() + MOC);

const m = (id, ten, nhom, loai, donViBan, noiCheBien, phut, gia, con = null) => ({ id, ten, nhom, loai, donViBan, noiCheBien, phut, gia, con, trangThai: con === 0 ? "Tạm ngưng" : "Đang bán", lyDo: con === 0 ? "Hết tồn" : null });
const MON = [
  m(1, "Lạc rang tỏi", "Món nhắm", "Món ăn", "đĩa", "Bếp", 5, 35000, 12),
  m(2, "Nem chua rán", "Món nhắm", "Món ăn", "đĩa", "Bếp", 10, 65000, 18),
  m(3, "Ngô chiên bơ", "Món nhắm", "Món ăn", "đĩa", "Bếp", 8, 50000, 14),
  m(4, "Gà rang muối (nửa con)", "Món chính", "Món ăn", "đĩa", "Bếp", 20, 180000, 3),
  m(5, "Mực nướng sa tế", "Món nướng", "Món ăn", "đĩa", "Bếp nướng", 15, 150000, 0),
  m(6, "Ba chỉ nướng", "Món nướng", "Món ăn", "đĩa", "Bếp nướng", 15, 120000, 6),
  m(7, "Lẩu thái hải sản", "Lẩu", "Món ăn", "nồi", "Bếp", 12, 280000, 4),
  m(8, "Bia Hà Nội chai 450 ml", "Bia", "Đồ uống", "chai", "Bar", 3, 18000, 120),
  m(9, "Bia hơi", "Bia", "Đồ uống", "cốc", "Bar", 3, 15000, 96),
  m(10, "Coca-Cola lon", "Nước ngọt", "Đồ uống", "lon", "Bar", 3, 20000, 40),
  m(11, "Đá viên", "Khác", "Khác", "xô", "Bar", 3, 10000),
  m(12, "Khăn lạnh", "Khác", "Khác", "cái", "Bar", 3, 3000),
];
const PT = [
  { id: 1, ma: "TM", ten: "Tiền mặt", laTienMat: true, batBuocMaGd: false, soTaiKhoan: null },
  { id: 2, ma: "CK", ten: "Chuyển khoản", laTienMat: false, batBuocMaGd: true, nganHang: "Ngân hàng A (giả định)", soTaiKhoan: "0123456789", chuTaiKhoan: "SONG QUE", mauNoiDungCk: null },
  { id: 3, ma: "THE", ten: "Thẻ", laTienMat: false, batBuocMaGd: true, soTaiKhoan: null },
];

let seq = 100;
const orders = [], hoaDon = [], huyMon = [], giamGia = [];
const tinh = (d) => (d.trangThai === "Đã hủy" || d.trangThai === "Hủy sau chế biến" ? 0 : d.soLuongGoi - d.soLuongTraLai - d.soLuongHuy);
const themDong = (o, mon, sl, trangThai, goi, ghiChu = null, nguon = "Phục vụ") => {
  o.dong.push({ id: ++seq, mon, soLuongGoi: sl, soLuongTraLai: 0, soLuongHuy: 0, trangThai, goi, han: viet(ms(goi) + mon.phut * 60000), xong: null, ghiChu, nguon });
};
/* Mở order cho bàn vừa xếp; mock/index.js gọi khi POST /ban/:ma/xep */
export function moOrder(b) {
  const o = { id: ++seq, ban: b.ma, so: `OD-20261114-${String(seq).slice(-3)}`, soKhach: b.soKhach || 4, mo: b.gioVao ? `2026-11-14 ${b.gioVao}:00` : bayGio(), mo_: true, dong: [] };
  orders.push(o);
  return o;
}
db.ban.filter((b) => ["phuc-vu", "cho-tt"].includes(b.trangThai) && !b.ghepVoi).forEach((b, i) => {
  b.gioVao = b.gioVao || "18:10";
  b.soKhach = b.soKhach || 4;
  const o = moOrder(b);
  themDong(o, MON[7], 6, "Đã phục vụ", o.mo);
  themDong(o, MON[1], 2, "Đã phục vụ", o.mo);
  if (b.trangThai === "phuc-vu") {
    themDong(o, MON[[3, 6, 2, 5][i % 4]], 1, ["Đang làm", "Chờ làm", "Đã xong"][i % 3], `2026-11-14 18:${25 + (i % 12)}:00`);
    if (i % 5 === 0) themDong(o, MON[9], 2, "Chờ xác nhận", "2026-11-14 18:38:00", null, "QR");
  }
});

export const orderMo = (ma) => orders.find((o) => o.mo_ && o.ban === ma);
const banDb = (ma) => db.ban.find((b) => b.ma === ma) || fail(404, "Không có bàn " + ma);
const cacBan = (o) => db.ban.filter((b) => b.ma === o.ban || b.ghepVoi === o.ban);
const theoId = (ds, id, ten) => ds.find((x) => x.id === Number(id)) || fail(404, "Không tìm thấy " + ten);
const timDong = (id) => { for (const o of orders) { const d = o.dong.find((x) => x.id === Number(id)); if (d) return [o, d]; } return fail(404, "Không tìm thấy dòng order"); };
const mau = (d) => {
  if (!["Chờ làm", "Đang làm"].includes(d.trangThai)) return null;
  const t = ms(bayGio());
  return t > ms(d.han) ? "Đỏ" : (t - ms(d.goi)) / (ms(d.han) - ms(d.goi)) >= 0.8 ? "Vàng" : null;
};
const NHAN = { trong: "Trống", dat: "Đã đặt", "phuc-vu": "Đang phục vụ", "cho-tt": "Chờ thanh toán", "cho-don": "Chờ dọn" };
const tamTinh = (o) => o.dong.reduce((s, d) => s + tinh(d) * d.mon.gia, 0);
const raOrder = (o) => ({
  id: o.id, soOrder: o.so, trangThai: o.mo_ ? "Đang mở" : "Đã đóng", soKhach: o.soKhach, thoiDiemMo: o.mo, banChinh: o.ban,
  banGhep: cacBan(o).filter((b) => b.ma !== o.ban).map((b) => b.ma), trangThaiBan: NHAN[banDb(o.ban).trangThai], tamTinh: tamTinh(o),
  dong: o.dong.map((d) => {
    const h = huyMon.find((x) => x.dong === d && x.trangThai === "Chờ duyệt");
    return { id: d.id, monId: d.mon.id, ten: d.mon.ten, loaiNhom: d.mon.loai, noiCheBien: d.mon.noiCheBien, soLuongGoi: d.soLuongGoi, soLuongTraLai: d.soLuongTraLai, soLuongHuy: d.soLuongHuy, soLuongTinh: tinh(d), gia: d.mon.gia, thanhTien: tinh(d) * d.mon.gia, ghiChu: d.ghiChu, trangThai: d.trangThai, thoiDiemGoi: d.goi, hanRaMon: d.han, mau: mau(d), huyChoDuyet: h ? h.soLuong : null };
  }),
});
const huyTam = (o, lyDo) => hoaDon.filter((h) => h.order === o && h.trangThai === "Tạm").forEach((h) => { h.trangThai = "Đã hủy"; h.lyDoHuy = lyDo; });
const doiTon = (mon, sl) => {
  if (mon.con == null) return;
  mon.con += sl;
  if (mon.con <= 0) Object.assign(mon, { trangThai: "Tạm ngưng", lyDo: "Hết tồn" });
  else if (mon.lyDo === "Hết tồn") Object.assign(mon, { trangThai: "Đang bán", lyDo: null });
};

/* KM-11: 5% món ăn khi order từ 1.000.000; giảm ngoài chương trình đã duyệt chia theo giá trị, phần lẻ vào hóa đơn cuối */
function lapHoaDon(o, body) {
  if (o.dong.some((d) => d.trangThai === "Chờ xác nhận")) fail(409, "Còn món gọi qua QR chờ phục vụ xác nhận");
  if (body.sdt || body.maThanhVien) fail(409, "Giả lập chưa có tài khoản khách; chạy với backend để gắn khách.");
  huyTam(o, "Lập lại hóa đơn");
  const daTra = {};
  hoaDon.filter((h) => h.order === o && h.trangThai === "Đã thanh toán").forEach((h) => h.dong.forEach((x) => { daTra[x.dongOrderId] = (daTra[x.dongOrderId] || 0) + x.soLuong; }));
  const con = o.dong.map((d) => ({ d, sl: tinh(d) - (daTra[d.id] || 0) })).filter((x) => x.sl > 0);
  if (!con.length) fail(409, "Order không còn món cần tính tiền");
  const tach = body.tach || [con.map((x) => ({ dongOrderId: x.d.id, soLuong: x.sl }))];
  let ngoai = hoaDon.some((h) => h.order === o && h.trangThai === "Đã thanh toán" && h.tienGiamNgoaiCt) ? 0 : giamGia.filter((g) => g.order === o && g.trangThai === "Đã duyệt").reduce((s, g) => s + g.soTienGiam, 0);
  const tongNgoai = ngoai, coKm = tamTinh(o) >= 1000000;
  const nghin = (x) => Math.round(x / 1000) * 1000;
  return tach.map((hd, i) => {
    const dong = hd.map((x) => { const c = con.find((y) => y.d.id === x.dongOrderId) || fail(422, "Dòng không còn phải tính tiền"); return { id: ++seq, dongOrderId: c.d.id, ten: c.d.mon.ten, soLuong: x.soLuong, donGia: c.d.mon.gia, thanhTien: x.soLuong * c.d.mon.gia, anKm: c.d.mon.loai === "Món ăn" }; });
    const tt = dong.reduce((s, x) => s + x.thanhTien, 0);
    const km = coKm ? nghin(dong.filter((x) => x.anKm).reduce((s, x) => s + x.thanhTien, 0) * 0.05) : 0;
    const gn = Math.min(tt - km, i === tach.length - 1 ? ngoai : nghin((tongNgoai * tt) / tamTinh(o)));
    ngoai -= gn;
    const h = { id: ++seq, order: o, soHoaDon: `HD-20261114-${String(seq).padStart(4, "0")}`, trangThai: "Tạm", phienBan: 1, soLanIn: 0, dong, tamTinh: tt, tienGiamUuDai: km, tienGiamNgoaiCt: gn, tongPhaiTra: tt - km - gn, khoan: [], thoiDiemLap: bayGio(), thoiDiemThanhToan: null };
    hoaDon.push(h);
    return raHoaDon(h);
  });
}
const raHoaDon = ({ order, ...h }) => ({ ...h, orderId: order.id, soOrder: order.so, ban: order.ban, soKhach: order.soKhach, chuongTrinh: h.tienGiamUuDai ? { ma: "KM-11", ten: "Giảm 5% món ăn" } : null, voucher: null, khach: null, phuThuPhongRieng: 0, phuThuNgayLe: 0, phiDecor: 0, truCoc: 0, diemCong: 0, nguoiLap: { hoTen: "Lê Thị Hoa" } });
const raGiam = ({ order, ...g }) => ({ ...g, orderId: order.id, ban: order.ban });

const dong = (fn) => ({ id }, body) => { const [o, d] = timDong(id); if (!o.mo_) fail(409, "Order đã đóng"); fn(o, d, body); return raOrder(o); };
const tram = () => (store.get("sq-role") === "bar" ? ["Bar"] : ["Bếp", "Bếp nướng"]);

export const routesLuong = {
  "GET /he-thong/dong-ho": () => ({ bayGio: bayGio() }),
  "GET /goi-mon/thuc-don": () => [...new Set(MON.map((x) => x.nhom))].map((nhom) => ({ nhom, loai: MON.find((x) => x.nhom === nhom).loai, mon: MON.filter((x) => x.nhom === nhom).map((x) => ({ id: x.id, ten: x.ten, donViBan: x.donViBan, gia: x.gia, noiCheBien: x.noiCheBien, trangThai: x.trangThai, soPhanConBan: x.con })) })),
  "GET /ban/:ma/order": ({ ma }) => raOrder(orderMo(banDb(ma).ghepVoi || ma) || fail(409, `Bàn ${ma} không có order đang mở`)),
  "GET /order/:id": ({ id }) => raOrder(theoId(orders, id, "order")),
  "POST /order/:id/gui-mon": ({ id }, body) => {
    const o = theoId(orders, id, "order"), daGui = [], biChan = [];
    body.dong.forEach((x) => {
      const mon = theoId(MON, x.monId, "món");
      if (mon.trangThai !== "Đang bán" || (mon.con != null && x.soLuong > mon.con)) return biChan.push({ monId: mon.id, ten: mon.ten, soPhanConLai: mon.con || 0, lyDo: "Không đủ tồn (QT-BG-03)" });
      themDong(o, mon, x.soLuong, "Chờ làm", bayGio(), x.ghiChu);
      doiTon(mon, -x.soLuong);
      return daGui.push({ monId: mon.id, ten: mon.ten, soLuong: x.soLuong });
    });
    if (daGui.length) { huyTam(o, "Gọi thêm món"); cacBan(o).forEach((b) => { b.trangThai = "phuc-vu"; }); }
    return { daGui, biChan, order: raOrder(o) };
  },
  "POST /order/dong/:id/huy": dong((o, d, b) => {
    if (d.trangThai !== "Chờ làm") fail(409, `Dòng đang ${d.trangThai}; đề nghị hủy để quản lý ca duyệt`);
    huyTam(o, "Hủy món"); doiTon(d.mon, b.soLuong);
    if (b.soLuong >= tinh(d)) d.trangThai = "Đã hủy"; else d.soLuongHuy += b.soLuong;
  }),
  "POST /order/dong/:id/de-nghi-huy": dong((o, d, b) => { huyMon.push({ id: ++seq, order: o, dong: d, soLuong: b.soLuong, lyDo: b.lyDo, thoiDiem: bayGio(), trangThai: "Chờ duyệt" }); }),
  "POST /order/dong/:id/tra-lai": dong((o, d, b) => { huyTam(o, "Trả lại đồ uống"); d.soLuongTraLai += b.soLuong; doiTon(d.mon, b.soLuong); }),
  "POST /order/dong/:id/xac-nhan-qr": dong((o, d) => { d.trangThai = "Chờ làm"; d.goi = bayGio(); d.han = viet(ms(d.goi) + d.mon.phut * 60000); }),
  "POST /order/dong/:id/tu-choi-qr": dong((o, d) => { doiTon(d.mon, tinh(d)); d.trangThai = "Đã hủy"; }),
  "POST /order/dong/:id/da-phuc-vu": dong((o, d) => { d.trangThai = "Đã phục vụ"; }),
  "POST /ban/:ma/yeu-cau-thanh-toan": ({ ma }) => { const o = orderMo(ma) || fail(409, "Bàn không có order đang mở"); if (!tamTinh(o)) fail(409, "Order chưa có món tính tiền"); cacBan(o).forEach((b) => { b.trangThai = "cho-tt"; }); return { ok: true }; },
  "POST /ban/:ma/don-xong": ({ ma }) => { const b = banDb(ma); if (b.trangThai !== "cho-don") fail(409, `Bàn ${ma} đang ${NHAN[b.trangThai]}`); Object.assign(b, { trangThai: "trong", gioVao: undefined, soKhach: undefined }); return { ok: true }; },

  "GET /huy-mon/cho-duyet": () => huyMon.filter((h) => h.trangThai === "Chờ duyệt").map((h) => ({ id: h.id, ban: h.order.ban, soOrder: h.order.so, mon: h.dong.mon.ten, trangThaiDong: h.dong.trangThai, soLuong: h.soLuong, lyDo: h.lyDo, nguoiDeNghi: { hoTen: "Trần Văn Nam" }, thoiDiem: h.thoiDiem, giaTriUocTinh: h.soLuong * h.dong.mon.gia })),
  "POST /huy-mon/:id/duyet": ({ id }) => { const h = theoId(huyMon, id, "đề nghị"); h.trangThai = "Đã duyệt"; huyTam(h.order, "Hủy món sau chế biến"); if (h.soLuong >= tinh(h.dong)) h.dong.trangThai = "Hủy sau chế biến"; else h.dong.soLuongHuy += h.soLuong; return { trangThai: h.trangThai }; },
  "POST /huy-mon/:id/tu-choi": ({ id }) => { const h = theoId(huyMon, id, "đề nghị"); h.trangThai = "Từ chối"; return { trangThai: h.trangThai }; },

  "GET /bep/phieu": () => ({
    phieu: orders.filter((o) => o.mo_).flatMap((o) => o.dong.filter((d) => tram().includes(d.mon.noiCheBien) && ["Chờ làm", "Đang làm", "Đã xong"].includes(d.trangThai)).map((d) => ({ id: d.id, ban: o.ban, mon: d.mon.ten, noiCheBien: d.mon.noiCheBien, soLuong: tinh(d), ghiChu: d.ghiChu, trangThai: d.trangThai, thoiDiemGoi: d.goi, hanRaMon: d.han, thoiDiemXong: d.xong || d.han, mau: mau(d) }))).sort((a, b) => (a.thoiDiemGoi < b.thoiDiemGoi ? -1 : 1)),
    mon: MON.filter((x) => tram().includes(x.noiCheBien)).map((x) => ({ id: x.id, ten: x.ten, noiCheBien: x.noiCheBien, trangThai: x.trangThai, lyDoTamNgung: x.lyDo })),
  }),
  "POST /bep/dong/:id/bat-dau": dong((o, d) => { d.trangThai = "Đang làm"; }),
  "POST /bep/dong/:id/xong": dong((o, d) => { d.trangThai = "Đã xong"; d.xong = bayGio(); }),
  "POST /bep/mon/:id/bao-het": ({ id }) => { Object.assign(theoId(MON, id, "món"), { trangThai: "Tạm ngưng", lyDo: "Bếp báo hết" }); return { ok: true }; },
  "POST /bep/mon/:id/mo-ban-lai": ({ id }) => { Object.assign(theoId(MON, id, "món"), { trangThai: "Đang bán", lyDo: null }); return { ok: true }; },

  "GET /thu-ngan/ban-cho-thanh-toan": () => orders.filter((o) => o.mo_).map((o) => {
    const g = giamGia.filter((x) => x.order === o).pop();
    const monChuaRa = o.dong.filter((x) => x.soLuongGoi > x.soLuongTraLai + x.soLuongHuy && ["Chờ xác nhận", "Chờ làm", "Đang làm", "Đã xong"].includes(x.trangThai))
      .map((x) => ({ ten: x.mon.ten, soLuong: x.soLuongGoi - x.soLuongTraLai - x.soLuongHuy, trangThai: x.trangThai }));
    return { orderId: o.id, soOrder: o.so, ban: o.ban, trangThaiBan: NHAN[banDb(o.ban).trangThai], soKhach: o.soKhach, gioVao: o.mo, tamTinh: tamTinh(o), monChuaRa, hoaDonTam: hoaDon.filter((h) => h.order === o && h.trangThai === "Tạm").map((h) => ({ id: h.id, soHoaDon: h.soHoaDon })), deNghiGiam: g ? raGiam(g) : null };
  }).sort((a, b) => (a.trangThaiBan === b.trangThaiBan ? 0 : a.trangThaiBan === "Chờ thanh toán" ? -1 : 1)),
  "POST /order/:id/hoa-don": ({ id }, body) => lapHoaDon(theoId(orders, id, "order"), body),
  "GET /hoa-don/:id": ({ id }) => raHoaDon(theoId(hoaDon, id, "hóa đơn")),
  "GET /hoa-don/:id/uu-dai": () => ({ chuongTrinh: [], voucher: [], chiDungVoucherKhiQuetQr: true }),
  "POST /hoa-don/:id/in": ({ id }) => { const h = theoId(hoaDon, id, "hóa đơn"); h.soLanIn += 1; return { ...raHoaDon(h), tieuDe: h.trangThai === "Tạm" ? "HÓA ĐƠN TẠM TÍNH" : "HÓA ĐƠN THANH TOÁN", banIn: null, chuyenKhoan: null }; },
  "GET /phuong-thuc-tt": () => PT,
  "POST /hoa-don/:id/thanh-toan": ({ id }, body) => {
    const h = theoId(hoaDon, id, "hóa đơn"), o = h.order;
    if (h.trangThai !== "Tạm") fail(409, `Hóa đơn đang ${h.trangThai}`);
    if (body.khoan.reduce((s, k) => s + k.soTien, 0) !== h.tongPhaiTra) fail(409, "Tổng các khoản khác tổng phải trả");
    Object.assign(h, { trangThai: "Đã thanh toán", thoiDiemThanhToan: bayGio(), khoan: body.khoan.map((k) => ({ id: ++seq, phuongThuc: PT.find((p) => p.id === k.phuongThucTtId), soTien: k.soTien, tienKhachDua: k.tienKhachDua, tienThua: k.tienKhachDua ? k.tienKhachDua - k.soTien : null, maGiaoDich: k.maGiaoDich })) });
    const daTra = hoaDon.filter((x) => x.order === o && x.trangThai === "Đã thanh toán").reduce((s, x) => s + x.tamTinh, 0);
    if (daTra >= tamTinh(o)) { cacBan(o).forEach((b) => Object.assign(b, { trangThai: "cho-don", ghepVoi: undefined, ghep: [], gioVao: undefined, soKhach: undefined })); o.mo_ = false; }
    return { ...raHoaDon(h), orderDaDong: !o.mo_ };
  },
  "POST /order/:id/de-nghi-giam-gia": ({ id }, body) => {
    const o = theoId(orders, id, "order"), tyLe = Math.round((body.mucGiam * 10000) / tamTinh(o)) / 100;
    giamGia.push({ id: ++seq, order: o, soTienGiam: body.mucGiam, tyLeTrenTamTinh: tyLe, nhomLyDo: body.nhomLyDo, lyDoChiTiet: body.lyDoChiTiet, nguoiDeNghi: { hoTen: "Lê Thị Hoa" }, thoiDiem: bayGio(), capDuyet: tyLe > 20 ? "Chủ quán" : "Quản lý ca", trangThai: "Chờ duyệt", lyDoTuChoi: null });
    return { ok: true };
  },
  "GET /giam-gia": (_, __, q) => giamGia.filter((g) => g.trangThai === q.trangThai).map(raGiam),
  "POST /giam-gia/:id/duyet": ({ id }) => { const g = theoId(giamGia, id, "đề nghị"); g.trangThai = "Đã duyệt"; huyTam(g.order, "Có giảm giá ngoài chương trình được duyệt"); return raGiam(g); },
  "POST /giam-gia/:id/tu-choi": ({ id }, body) => { const g = theoId(giamGia, id, "đề nghị"); Object.assign(g, { trangThai: "Từ chối", lyDoTuChoi: body.lyDo }); return raGiam(g); },
  "POST /khach-hang/tao-nhanh": () => fail(409, "Giả lập chưa có tài khoản khách; chạy với backend để gắn khách."),
};

/* Bổ sung cho order của bàn trong GET /phuc-vu/ban-cua-toi */
export const viecCuaOrder = (o) => ({ id: o.id, choXacNhanQr: o.dong.filter((d) => d.trangThai === "Chờ xác nhận").length, choBung: o.dong.filter((d) => d.trangThai === "Đã xong").length, khachGoiThanhToan: false });
