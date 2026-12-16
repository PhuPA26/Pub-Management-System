import { useScreen } from "../shell";
import { ManPhieuXuat } from "../shell/phieuXuat";

export const meta = { screen: "F1.4.8", api: true };

export default function ScreenF1_4_8() {
  const { role } = useScreen();
  return <ManPhieuXuat kieu={{ lap: role === "beptruong", loai: "Hủy hàng tươi cuối ngày", tieuDe: "Phiếu hủy hàng tươi cuối ngày", ctx: "Hàng tươi trong ngày luôn về 0 cuối ngày; phần lệch giữa sổ sách và số cân hiện ở báo cáo thất thoát", goiY: "tuoi", coLo: false }} />;
}
