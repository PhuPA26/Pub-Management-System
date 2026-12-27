/* Các hàm API theo nghiệp vụ. Màn hình chỉ gọi các hàm ở đây.
   Máy chủ trả dữ liệu theo docs/design/thiet-ke-backend.md; hàm ở đây đổi sang dạng màn cần.
   Thêm endpoint mới: thêm hàm ở đây và (nếu muốn chạy được khi không có backend) thêm route cùng tên,
   cùng hình dạng dữ liệu trong ./mock/index.js. */
import { ROLES } from "../data/bfd";
import { datGhiNho, docPhien, ghiPhien, khoaMan, store } from "../shell/session";
import { USE_MOCK, http, ketThucPhien, token } from "./client";

const gioPhut = (t) => (t ? t.slice(11, 16) : undefined);

/* ----- F1.0.1 Đăng nhập ----- */

/* Tên đăng nhập trong dữ liệu mẫu db/seed.sql; truc: người trực dùng cho nút "vào nhanh" */
export const TAI_KHOAN_MAU = {
  chuquan: { user: "nv001" },
  quanly: { user: "nv002" },
  beptruong: { user: "nv011" },
  nhanvien: { user: "nv007" },
  thungan: { user: "may-thu-ngan", truc: "nv005" },
  phucvu: { user: "may-phuc-vu", truc: "nv007" },
  bep: { user: "may-bep", truc: "nv011" },
  bar: { user: "may-quay-bar", truc: "nv012" },
  kho: { user: "may-kho", truc: "nv013" },
  chamcong: { user: "may-cham-cong" },
};
/* Mã thiết bị đã đăng ký trong dữ liệu mẫu; máy thật nhập mã của mình một lần rồi trình duyệt nhớ */
export const MA_THIET_BI_MAU = {
  thungan: "DEV-POS-01", phucvu: "DEV-TAB-T1", bep: "DEV-KDS-BEP", bar: "DEV-KDS-BAR", kho: "DEV-PC-KHO", chamcong: "DEV-CHAMCONG",
};

const VI_TRI = {
  CHU_QUAN: "Chủ quán", QUAN_LY_CA: "Quản lý ca", THU_NGAN: "Thu ngân", PHUC_VU: "Phục vụ", BEP_TRUONG: "Bếp trưởng",
  PHU_BEP: "Phụ bếp", PHA_CHE: "Pha chế", THU_KHO: "Thủ kho",
};
const VAI_THU_NGAN = { "Phụ trách bàn": "Thu ngân phụ trách bàn", "Thanh toán": "Thu ngân thanh toán", "Cả hai": "Thu ngân (cả hai vai)" };
const TEN_CA = { A: "Ca A", B: "Ca B", BEP_TRUONG: "Ca bếp trưởng", KHO: "Ca kho" };

/* Tài khoản cá nhân → khóa trong ROLES (menu và quyền mở màn). Máy chủ vẫn kiểm quyền ở từng API. */
function roleCuaToi(r) {
  if (r.vaiTro.includes("CHU_QUAN")) return "chuquan";
  if (r.vaiTro.includes("QUAN_LY_CA")) return "quanly";
  if (r.laBepTruong) return "beptruong";
  return "nhanvien";
}

function luuPhien(r) {
  if (USE_MOCK) return;
  const ca = r.caHienTai;
  const ketThuc = ca && gioPhut(ca.ketThuc);
  ghiPhien({
    hoTen: r.nguoiThaoTac ? r.nguoiThaoTac.hoTen : "",
    ca: ca ? `${TEN_CA[ca.ca] || "Ca " + ca.ca}, ${gioPhut(ca.batDau)}–${ketThuc === "00:00" ? "24:00" : ketThuc}${ca.khuVuc ? ", " + ca.khuVuc.ten : ""}`
      : r.viTri === "CHU_QUAN" ? "" : "Ngoài ca",
    chucDanh: (ca && VAI_THU_NGAN[ca.vaiThuNgan]) || VI_TRI[r.viTri] || "",
    phutTuKhoa: r.taiKhoan.phutTuKhoa,
  });
}

const nguoiTruc = (ds) => (ds || []).map((x) => ({ ten: x.nhanVien.hoTen, tenDangNhap: x.tenDangNhap, viTri: x.viTri, dangTruc: x.dangTruc }));
const KHOA_THIET_BI = (role) => "sq-thiet-bi-" + role;

export const authApi = {
  /* Trả khóa ROLES của người vừa đăng nhập. nho = false: đóng tab hoặc trình duyệt là phải đăng nhập lại */
  async dangNhap(tenDangNhap, matKhau, nho = true) {
    const r = await http.post("/auth/dang-nhap", { tenDangNhap, matKhau });
    datGhiNho(nho);
    token.set(r.token);
    luuPhien(r);
    khoaMan.mo();
    return roleCuaToi(r);
  },
  maThietBi: (role) => store.get(KHOA_THIET_BI(role)) || MA_THIET_BI_MAU[role],
  /* Bước 1: mở máy bằng mật khẩu của máy. Trả danh sách người được trực (rỗng với máy chấm công).
     Chưa gỡ khóa màn hình ở bước này: phải có PIN của người trực ở bước 2 */
  async moMay(role, maDinhDanh, matKhau, nho = true) {
    const may = USE_MOCK ? ROLES[role].user : TAI_KHOAN_MAU[role].user;
    const r = await http.post("/auth/may", { may, maDinhDanh, matKhau });
    datGhiNho(nho);
    token.set(r.token);
    if (!USE_MOCK) store.set(KHOA_THIET_BI(role), maDinhDanh);
    luuPhien(r);
    return nguoiTruc(r.coTheTruc);
  },
  /* Bước 2, và khi đổi người trực: nguoi là một dòng của danh sách người được trực */
  async nhanMay(role, nguoi, maPin) {
    if (nguoi.dangTruc) {
      await authApi.moKhoa(maPin);
      return authApi.lamMoiPhien();
    }
    const r = await http.post("/auth/may/nhan-may", { tenDangNhap: nguoi.tenDangNhap, maPin });
    if (USE_MOCK) store.set("sq-duty-" + role, nguoi.ten);
    luuPhien(r);
    khoaMan.mo();
  },
  async coTheTruc(role) {
    if (USE_MOCK) return ROLES[role].crew.map((c) => { const [ten, viTri] = c.split("|"); return { ten, tenDangNhap: ten, viTri }; });
    /* dangTruc của danh sách này cũ ngay khi đổi người trực, nên màn so theo tên người thao tác */
    return nguoiTruc(await http.get("/auth/may/co-the-truc")).map((x) => ({ ...x, dangTruc: false }));
  },
  async lamMoiPhien() { if (!USE_MOCK) luuPhien(await http.get("/auth/toi")); },
  async moKhoa(maPin) { await http.post("/auth/mo-khoa", { maPin }); khoaMan.mo(); },
  async doiMatKhau(matKhauCu, matKhauMoi) {
    const r = await http.post("/auth/doi-mat-khau", { matKhauCu, matKhauMoi });
    if (r.token) token.set(r.token); /* token cũ hết hiệu lực khi đổi mật khẩu */
  },
  dangXuat() {
    const role = store.get("sq-role");
    const phien = docPhien();
    /* Máy dùng chung: đóng lượt trực của người đang trực. Gửi khi token còn, không chờ kết quả */
    if (!USE_MOCK && token.get() && ROLES[role] && ROLES[role].crew && phien && phien.hoTen) http.post("/auth/may/giao-may").catch(() => {});
    ketThucPhien();
  },
};

/* ----- Thông báo trên thanh đầu ----- */
export const thongBaoApi = {
  async danhSach(mau) {
    if (USE_MOCK) return { dong: mau.map((n) => ({ id: n, noiDung: n })), chuaDoc: mau.length };
    const r = await http.get("/thong-bao", { soDong: 20 });
    return { dong: r.duLieu.map((x) => ({ id: x.id, noiDung: x.noiDung, gio: gioPhut(x.thoiDiem), daDoc: x.daDoc, loai: x.loai, bang: x.bangLienQuan })), chuaDoc: r.demChuaDoc };
  },
  daDocHet: () => http.post("/thong-bao/da-doc-het"),
  daDoc: (id) => http.post(`/thong-bao/${id}/da-doc`),
};

export const heThongApi = {
  dongHo: () => http.get("/he-thong/dong-ho"),
};

/* ----- F1.1 Bàn ----- */
const TRANG_THAI_BAN = { "Trống": "trong", "Đã đặt": "dat", "Đang phục vụ": "phuc-vu", "Chờ thanh toán": "cho-tt", "Chờ dọn": "cho-don" };

const doiBan = (b) => ({
  orderId: b.order ? b.order.id : undefined,
  vaoLuc: b.order ? b.order.gioVao : undefined,
  choXacNhanQr: b.order ? b.order.choXacNhanQr || 0 : 0,
  choBung: b.order ? b.order.choBung || 0 : 0,
  khachGoiTT: !!(b.order && b.order.khachGoiThanhToan),
  ma: b.ma,
  khuVuc: b.khuVuc.ma,
  soCho: b.soCho,
  trangThai: TRANG_THAI_BAN[b.trangThai],
  lienKe: b.lienKe,
  phucVu: b.phucVu || [],
  sapDen: b.sapDen,
  gioVao: b.order ? gioPhut(b.order.gioVao) : undefined,
  soKhach: b.order ? b.order.soKhach : undefined,
  ghepVoi: b.order && b.order.vaiBan === "Bàn ghép" ? b.order.banChinh : undefined,
  gioHen: b.datTruoc ? gioPhut(b.datTruoc.gioHen) : undefined,
  datTruoc: b.datTruoc ? { ten: b.datTruoc.tenKhach, soKhach: b.datTruoc.soKhach } : undefined,
});

export const banApi = {
  khuVuc: async () => (await http.get("/khu-vuc")).map((k) => ({ ma: k.ma, ten: k.ten, loai: k.loaiXep === "VIP" ? "vip" : "thuong", soBan: k.soBan, soBanTrong: k.soBanTrong, trongTheoSoCho: k.banTrongTheoSoCho || {} })),
  danhSach: async (khuVuc) => (await http.get("/ban", { khuVuc })).duLieu.map(doiBan),
  soNhomCho: async () => (await http.get("/dat-ban", { loai: "Danh sách chờ", trangThai: "Chờ đến" })).tongSo,
  /* nhanDatTruoc = true khi xếp bàn Đã đặt cho đúng khách đã đặt (QT-BG-01); ghep = các bàn liền kề ghép thêm */
  async xepBan(ma, soKhach, nhanDatTruoc = false, ghep = []) {
    const r = await http.post(`/ban/${encodeURIComponent(ma)}/xep`, { soKhach, nhanDatTruoc, ghep });
    const d = r.datCanChuyen;
    return { ...doiBan(r), datCanChuyen: d && { ten: d.tenKhach, soKhach: d.soKhach, gioHen: gioPhut(d.gioHen) } };
  },
  /* Thu ngân báo quản lý ca đang trực có khách tại quầy muốn phòng VIP (QT-BG-01); ma: phòng khách chọn, có thể bỏ trống */
  chuyenYeuCauVip: (soKhach, ma) => http.post("/ban/yeu-cau-vip", { soKhach, ban: ma }),
};

/* ----- F1.2 Gọi món, bếp và bar, duyệt hủy món ----- */
export const goiMonApi = {
  async banCuaToi() {
    const r = await http.get("/phuc-vu/ban-cua-toi");
    return { ban: r.ban.map(doiBan), tenKhu: r.khuVucId && r.ban[0] ? r.ban[0].khuVuc.ten : "Mọi khu vực", thongBao: r.thongBao };
  },
  thucDon: () => http.get("/goi-mon/thuc-don"),
  orderCuaBan: (ma) => http.get(`/ban/${encodeURIComponent(ma)}/order`),
  order: (id) => http.get(`/order/${id}`),
  guiMon: (orderId, dong) => http.post(`/order/${orderId}/gui-mon`, { dong }),
  huyDong: (id, soLuong, lyDo) => http.post(`/order/dong/${id}/huy`, { soLuong, lyDo }),
  deNghiHuy: (id, soLuong, lyDo) => http.post(`/order/dong/${id}/de-nghi-huy`, { soLuong, lyDo }),
  /* Món đã bưng ra bị lỗi (QT-BG-14); cachXuLy: "Làm lại" hoặc "Bỏ khỏi hóa đơn" */
  khachTraMon: (id, soLuong, lyDo, cachXuLy) => http.post(`/order/dong/${id}/khach-tra-mon`, { soLuong, lyDo, cachXuLy }),
  /* Khách đi mà không trả tiền (QT-HD-12): chưa gọi món thì đóng ngay, đã dùng món thì chờ quản lý ca duyệt */
  khachDi: (ma, lyDo) => http.post(`/ban/${encodeURIComponent(ma)}/khach-di`, { lyDo }),
  khachBoVe: (ma, lyDo) => http.post(`/ban/${encodeURIComponent(ma)}/khach-bo-ve`, { lyDo }),
  boVeChoDuyet: () => http.get("/khach-bo-ve/cho-duyet"),
  duyetBoVe: (id) => http.post(`/khach-bo-ve/${id}/duyet`),
  tuChoiBoVe: (id, lyDo) => http.post(`/khach-bo-ve/${id}/tu-choi`, { lyDo }),
  traLai: (id, soLuong) => http.post(`/order/dong/${id}/tra-lai`, { soLuong }),
  xacNhanQr: (id) => http.post(`/order/dong/${id}/xac-nhan-qr`),
  tuChoiQr: (id) => http.post(`/order/dong/${id}/tu-choi-qr`, {}),
  daPhucVu: (id) => http.post(`/order/dong/${id}/da-phuc-vu`),
  yeuCauThanhToan: (ma) => http.post(`/ban/${encodeURIComponent(ma)}/yeu-cau-thanh-toan`),
  donXong: (ma) => http.post(`/ban/${encodeURIComponent(ma)}/don-xong`),
  huyChoDuyet: () => http.get("/huy-mon/cho-duyet"),
  duyetHuy: (id) => http.post(`/huy-mon/${id}/duyet`),
  tuChoiHuy: (id, lyDo) => http.post(`/huy-mon/${id}/tu-choi`, { lyDo }),
};

export const bepApi = {
  /* Máy bếp, máy bar: máy chủ tự chọn trạm theo loại máy */
  phieu: () => http.get("/bep/phieu"),
  batDau: (id) => http.post(`/bep/dong/${id}/bat-dau`),
  xong: (id) => http.post(`/bep/dong/${id}/xong`),
  baoHet: (monId) => http.post(`/bep/mon/${monId}/bao-het`, {}),
  moBanLai: (monId) => http.post(`/bep/mon/${monId}/mo-ban-lai`),
};

/* ----- F1.5 Hóa đơn và thanh toán ----- */
/* Giữ khách đã gắn khi phải lập lại hóa đơn (tách, đổi voucher) */
export const khachCuaHoaDon = (h) => (!h || !h.khach ? {} : { khachCuaHoaDonId: h.id });

export const hoaDonApi = {
  banCho: () => http.get("/thu-ngan/ban-cho-thanh-toan"),
  /* Lập (hoặc lập lại) hóa đơn tạm; d: { maThanhVien | sdt, voucherId, tach }. Trả danh sách hóa đơn */
  lap: (orderId, d = {}) => http.post(`/order/${orderId}/hoa-don`, d),
  /* Gắn hoặc bỏ khách của một hóa đơn tách, không lập lại các hóa đơn khác */
  ganKhach: (orderId, hoaDonId, d = {}) => http.post(`/order/${orderId}/hoa-don`, { ...d, hoaDonId }),
  xem: (id) => http.get(`/hoa-don/${id}`),
  uuDai: (id) => http.get(`/hoa-don/${id}/uu-dai`),
  in: (id) => http.post(`/hoa-don/${id}/in`),
  thanhToan: (id, phienBan, khoan) => http.post(`/hoa-don/${id}/thanh-toan`, { phienBan, khoan }),
  phuongThuc: () => http.get("/phuong-thuc-tt"),
  taoKhachNhanh: (sdt) => http.post("/khach-hang/tao-nhanh", { sdt }),
  deNghiGiam: (orderId, d) => http.post(`/order/${orderId}/de-nghi-giam-gia`, d),
  giamGia: async () => {
    /* Máy chủ mặc định chỉ trả Chờ duyệt khi không gửi trangThai; gọi từng trạng thái để có đủ */
    const ds = await Promise.all(["Chờ duyệt", "Đã duyệt", "Từ chối"].map((trangThai) => http.get("/giam-gia", { trangThai })));
    return ds.flat();
  },
  duyetGiam: (id) => http.post(`/giam-gia/${id}/duyet`),
  tuChoiGiam: (id, lyDo) => http.post(`/giam-gia/${id}/tu-choi`, { lyDo }),
};
