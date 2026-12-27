/* Định dạng dùng chung của các màn đã nối API */
export const so = (n) => Number(n || 0).toLocaleString("vi-VN");
/* Bỏ dấu, chữ thường: so từ khóa tìm kiếm */
export const khongDau = (s) => (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/gi, "d").toLowerCase();
export const tien = (n) => so(n) + " đ";
/* "518.000" → 518000 */
export const docSo = (s) => Number(String(s).replace(/\D/g, "")) || 0;
/* "2026-11-14…" → "14/11/2026" */
export const ngay = (t) => (t ? t.slice(0, 10).split("-").reverse().join("/") : "");
/* "2026-11-14 18:45:00" → "14/11 18:45" */
export const ngayGio = (t) => (t ? ngay(t).slice(0, 5) + " " + gio(t) : "");
/* Số lượng có phần lẻ: 0.6 → "0,6" */
export const sl = (n) => (n == null ? "" : Number(n).toLocaleString("vi-VN", { maximumFractionDigits: 3 }));
/* Cộng ngày: congNgay("2026-11-14", 1) → "2026-11-15" */
export const congNgay = (d, n) => { const x = new Date(d.slice(0, 10) + "T12:00:00"); x.setDate(x.getDate() + n); return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`; };
/* Thứ Hai của tuần chứa ngày d; tên thứ ngắn: "T2" … "CN" */
export const thuHai = (d) => congNgay(d, -((new Date(d + "T12:00:00").getDay() + 6) % 7));
export const thuNgan = (d) => ["CN", "T2", "T3", "T4", "T5", "T6", "T7"][new Date(d + "T12:00:00").getDay()];
/* 468 → "7 giờ 48 phút" */
export const gioPhut = (p) => (p == null ? "" : `${Math.floor(p / 60)} giờ ${String(p % 60).padStart(2, "0")} phút`);
/* "2026-11-14 18:45:00" → "18:45" */
export const gio = (t) => (t ? t.slice(11, 16) : "");

/* In hóa đơn khổ 80 mm: dựng nội dung từ kết quả POST /hoa-don/{id}/in rồi mở hộp thoại in của trình duyệt.
   Dùng textContent nên tên món, tên khách không chèn được HTML. Kiểu in nằm ở styles/components.css (#in-hoa-don). */
export function inHoaDon(h) {
  const khung = document.createElement("div");
  khung.id = "in-hoa-don";
  const dong = (trai, phai, cls) => {
    const d = document.createElement("div");
    if (cls) d.className = cls;
    [trai, phai].forEach((x) => { const s = document.createElement("span"); s.textContent = x || ""; d.appendChild(s); });
    khung.appendChild(d);
  };
  dong("QUÁN NHẬU SÔNG QUÊ", "", "giua dam");
  dong(h.tieuDe, "", "giua dam");
  if (h.banIn) dong(h.banIn, "", "giua");
  dong(h.soHoaDon, "Bàn " + h.ban);
  const luc = h.thoiDiemThanhToan || h.thoiDiemLap;
  dong(ngay(luc) + " " + gio(luc), h.nguoiLap.hoTen, "ke");
  h.dong.forEach((d) => { dong(d.ten); dong(`  ${d.soLuong} × ${so(d.donGia)}`, so(d.thanhTien)); });
  dong("Tiền món", so(h.tamTinh), "tren");
  if (h.tienGiamUuDai) dong("Ưu đãi " + (h.voucher ? h.voucher.ma : h.chuongTrinh ? h.chuongTrinh.ma : ""), "-" + so(h.tienGiamUuDai));
  if (h.tienGiamNgoaiCt) dong("Giảm giá khác", "-" + so(h.tienGiamNgoaiCt));
  if (h.phuThuPhongRieng + h.phuThuNgayLe) dong("Phụ thu", so(h.phuThuPhongRieng + h.phuThuNgayLe));
  if (h.phiDecor) dong("Phí decor", so(h.phiDecor));
  if (h.truCoc) dong("Trừ cọc", "-" + so(h.truCoc));
  dong("TỔNG PHẢI TRẢ", so(h.tongPhaiTra), "dam tren");
  if (h.cocDuTraKhach) dong("Cọc dư trả lại khách", so(h.cocDuTraKhach));
  h.khoan.forEach((k) => { dong(k.phuongThuc.ten, so(k.soTien)); if (k.tienThua) dong("Tiền thừa", so(k.tienThua)); });
  if (h.chuyenKhoan) dong(`CK: ${h.chuyenKhoan.nganHang} ${h.chuyenKhoan.soTaiKhoan}, nội dung ${h.chuyenKhoan.noiDung}`, "", "tren");
  if (h.diemCong) dong("Điểm cộng", so(h.diemCong));
  dong("Giá đã gồm thuế. Cảm ơn quý khách!", "", "giua tren");
  inKhung(khung);
}

/* Gắn khung in vào trang, mở hộp thoại in rồi gỡ ra để lần in sau của màn khác không bị lẫn */
export function inKhung(khung) {
  document.querySelectorAll("#in-hoa-don, #in-trang").forEach((x) => x.remove());
  document.body.appendChild(khung);
  window.addEventListener("afterprint", () => khung.remove(), { once: true });
  window.print();
}

/* In thực đơn đang bán: d = kết quả GET /thuc-don/thuc-don-dang-ban */
export function inThucDon(d) {
  const khung = document.createElement("div");
  khung.id = "in-trang";
  khung.className = "in-td";
  const them = (the, chu, cha = khung) => { const e = document.createElement(the); if (chu) e.textContent = chu; cha.appendChild(e); return e; };
  them("h1", "Thực đơn Quán nhậu Sông Quê");
  d.nhom.forEach((n) => { them("h2", n.ten); n.mon.forEach((m) => { const o = them("div"); them("span", `${m.ten} (${m.donViBan})`, o); them("b", tien(m.gia), o); }); });
  them("p", `In lúc ${ngayGio(d.inLuc)}`);
  inKhung(khung);
}
