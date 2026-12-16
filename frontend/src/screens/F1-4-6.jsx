import { useScreen } from "../shell";
import { ManPhieuXuat } from "../shell/phieuXuat";

export const meta = { screen: "F1.4.6", api: true };

export default function ScreenF1_4_6() {
  const { role } = useScreen();
  return <ManPhieuXuat kieu={{ lap: role === "kho", loai: "Hủy hàng hỏng", tieuDe: "Phiếu xuất hủy hàng hỏng", ctx: "Hàng hỏng, đổ vỡ phát sinh trong ngày; thủ kho lập, quản lý ca xác nhận", lyDoDong: true }} />;
}
