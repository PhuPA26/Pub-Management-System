/* Dữ liệu giả lập, theo kịch bản mẫu 01–05: quán Sông Quê, thứ Bảy 14/11/2026, 18:40.
   Thay bằng bảng trong cơ sở dữ liệu khi có backend; tên trường giữ nguyên để màn không phải sửa. */

/* Khu vực: loai "thuong" do thu ngân phụ trách bàn xếp, "vip" chỉ quản lý ca xếp (QT-BG-01) */
export const khuVuc = [
  { ma: "T1", ten: "Tầng 1", loai: "thuong" },
  { ma: "SAN", ten: "Sân", loai: "thuong" },
  { ma: "VIP", ten: "Phòng VIP", loai: "vip" },
];

/* Trạng thái bàn: trong | dat | phuc-vu | cho-tt | cho-don */
const b = (ma, khu, soCho, trangThai, ext = {}) => ({ ma, khuVuc: khu, soCho, trangThai, lienKe: [], phucVu: [], ...ext });
const T1_PV = ["Trần Văn Nam", "Phạm Thu Trang"];
const SAN_PV = ["Nguyễn Thị Mai"];

export const ban = [
  b("B01", "T1", 4, "phuc-vu", { gioVao: "17:55", soKhach: 3, phucVu: T1_PV }),
  b("B02", "T1", 4, "trong", { phucVu: T1_PV }),
  b("B03", "T1", 2, "phuc-vu", { phucVu: T1_PV }),
  b("B04", "T1", 6, "cho-tt", { gioVao: "17:02", phucVu: T1_PV }),
  b("B05", "T1", 6, "trong", { lienKe: ["B06"], phucVu: T1_PV }),
  b("B06", "T1", 6, "phuc-vu", { gioVao: "18:20", soKhach: 5, lienKe: ["B05"], phucVu: T1_PV }),
  b("B07", "T1", 4, "cho-don", { phucVu: T1_PV }),
  b("B08", "T1", 4, "phuc-vu", { phucVu: T1_PV }),
  b("B09", "T1", 6, "dat", { gioHen: "19:15", sapDen: true, phucVu: T1_PV }),
  b("B10", "T1", 4, "phuc-vu", { phucVu: T1_PV }),
  b("B11", "T1", 2, "phuc-vu", { phucVu: T1_PV }),
  b("B12", "T1", 4, "trong", { phucVu: T1_PV }),
  b("B13", "T1", 4, "dat", { gioHen: "20:30", phucVu: T1_PV }),
  b("B14", "T1", 6, "trong", { phucVu: T1_PV }),
  b("B15", "T1", 4, "phuc-vu", { phucVu: T1_PV }),
  b("B16", "T1", 2, "trong", { phucVu: T1_PV }),

  b("S01", "SAN", 6, "phuc-vu", { gioVao: "17:40", soKhach: 6, phucVu: SAN_PV }),
  b("S02", "SAN", 6, "trong", { lienKe: ["S03"], phucVu: SAN_PV }),
  b("S03", "SAN", 6, "phuc-vu", { gioVao: "18:05", soKhach: 4, lienKe: ["S02"], phucVu: SAN_PV }),
  b("S04", "SAN", 8, "phuc-vu", { gioVao: "18:10", soKhach: 8, phucVu: SAN_PV }),
  b("S05", "SAN", 4, "trong", { phucVu: SAN_PV }),
  b("S06", "SAN", 4, "phuc-vu", { phucVu: SAN_PV }),
  b("S07", "SAN", 4, "phuc-vu", { phucVu: SAN_PV }),
  b("S08", "SAN", 8, "phuc-vu", { gioVao: "17:30", soKhach: 7, phucVu: SAN_PV }),
  b("S09", "SAN", 4, "trong", { phucVu: SAN_PV }),
  b("S10", "SAN", 6, "phuc-vu", { phucVu: SAN_PV }),

  b("P01", "VIP", 12, "phuc-vu", { gioVao: "18:00", soKhach: 10, phucVu: ["Đinh Thu Hà"] }),
  b("P02", "VIP", 10, "trong", { phucVu: ["Đinh Thu Hà"] }),
  b("P03", "VIP", 12, "dat", { gioHen: "19:00", phucVu: ["Đinh Thu Hà"] }),
  b("P04", "VIP", 16, "phuc-vu", { gioVao: "18:15", soKhach: 14, phucVu: ["Đinh Thu Hà"] }),
];
