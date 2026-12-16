import { useScreen } from "../shell";
import { ManPhieuXuat } from "../shell/phieuXuat";

export const meta = { screen: "F1.4.7", api: true };

export default function ScreenF1_4_7() {
  const { role } = useScreen();
  return <ManPhieuXuat kieu={{ lap: role === "kho", loai: "Hủy hết hạn", tieuDe: "Phiếu hủy lô hết hạn", ctx: "Chỉ chọn được lô đã chuyển Hết hạn; lô đã tự khóa từ đầu ngày nên chờ xác nhận không làm lô bị bán", goiY: "het-han" }} />;
}
