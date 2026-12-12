/* Các hàm API theo nghiệp vụ. Màn hình chỉ gọi các hàm ở đây.
   Thêm endpoint mới: thêm hàm ở đây và (khi chưa có backend) thêm route cùng tên trong ./mock/index.js. */
import { http, token } from "./client";

/* F1.0.1 Đăng nhập */
export const authApi = {
  async dangNhap(tenDangNhap, matKhau) {
    const r = await http.post("/auth/dang-nhap", { tenDangNhap, matKhau });
    token.set(r.token);
    return r;
  },
  async moMay(may, nguoiTruc, matKhau) {
    const r = await http.post("/auth/may", { may, nguoiTruc, matKhau });
    token.set(r.token);
    return r;
  },
  doiMatKhau: (matKhauCu, matKhauMoi) => http.post("/auth/doi-mat-khau", { matKhauCu, matKhauMoi }),
  dangXuat: () => token.set(null),
};

/* F1.1 Bàn */
export const banApi = {
  khuVuc: () => http.get("/khu-vuc"),
  danhSach: (khuVuc) => http.get("/ban", { khuVuc }),
  /* nhanDatTruoc = true khi xếp bàn Đã đặt cho đúng khách đã đặt (QT-BG-01); ghep = các bàn liền kề ghép thêm */
  xepBan: (ma, soKhach, nhanDatTruoc = false, ghep = []) => http.post(`/ban/${encodeURIComponent(ma)}/xep`, { soKhach, nhanDatTruoc, ghep }),
};
