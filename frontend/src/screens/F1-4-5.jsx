import { useScreen } from "../shell";
import { ManPhieuXuat } from "../shell/phieuXuat";

export const meta = { screen: "F1.4.5", api: true };

export default function ScreenF1_4_5() {
  const { role } = useScreen();
  return <ManPhieuXuat kieu={{ lap: role === "kho", loai: "Trả nhà cung cấp", tieuDe: "Phiếu trả nhà cung cấp", ctx: "Trả hàng đã nhập kho; trừ theo lô, lưu phiếu là ghi sổ ngay", coNcc: true, batLyDo: true, nutGui: "Lưu phiếu trả" }} />;
}
