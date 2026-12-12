import { useState } from "react";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-7-4.html */
export const meta = { screen: "F1.7.4", day: "Chủ nhật 15/11/2026", time: "09:25" };

/* Các khoản thất thoát trong kỳ; bấm một dòng để xem chứng từ bên phải (CN-60) */
const KHOAN = [
  { ten: "Hủy hàng hết hạn", lan: "1 phiếu", gt: "70.000", theo: "giá vốn", ct: "HH-20261114-01 · 2 túi đậu phộng rang", chungTu: [["HH-20261114-01", "Đậu phộng rang túi 500 g × 2, lô DP-260813 hết hạn 13/11", "70.000"]] },
  { ten: "Hủy hàng tươi cuối ngày", lan: "1 phiếu", gt: "56.000", theo: "giá vốn", ct: "HC-20261114-01 · 0,4 kg thịt ba chỉ", chungTu: [["HC-20261114-01", "Thịt ba chỉ 0,4 kg còn cuối ngày", "56.000"]] },
  { ten: "Hủy món sau chế biến", lan: "6", gt: "410.000", theo: "giá bán", ct: "Gồm 1 ngô chiên bơ bàn B05 · đều do Đỗ Minh Tuấn duyệt" },
  { ten: "Giảm giá theo chương trình", lan: "19 hóa đơn", gt: "820.000", ct: "KM-11", chungTu: [["KM-11", "Giảm 5% món ăn cho hóa đơn từ 1.000.000 đ, áp trên 19 hóa đơn", "820.000"]] },
  { ten: "Giảm giá ngoài chương trình", lan: "3 hóa đơn", gt: "420.000", ct: "S08 150.000 · B11 120.000 · S01 150.000 · quản lý ca duyệt", chungTu: [["S08", "Đỗ Minh Tuấn duyệt", "150.000"], ["B11", "Đỗ Minh Tuấn duyệt", "120.000"], ["S01", "Đỗ Minh Tuấn duyệt", "150.000"]] },
  { ten: "Hoàn tiền", lan: "1", gt: "150.000", ct: "HT-20261114-01 · bàn S07", chungTu: [["HT-20261114-01", "Mực nướng sa tế bàn S07, Đỗ Minh Tuấn duyệt", "150.000"]] },
  { ten: "Chênh lệch chốt ca", lan: "1", gt: "−20.000", ct: "Ca B · Lê Thị Hoa, Đỗ Minh Tuấn xác nhận", cls: "warn", chungTu: [["CC-20261114-B", "Thiếu 20.000 đ tiền mặt, Lê Thị Hoa lập, Đỗ Minh Tuấn xác nhận", "−20.000"]] },
  { ten: "Chênh lệch kiểm kê", lan: "2", gt: "−252.444", theo: "giá vốn", ct: "Bia −2 chai đã duyệt (−24.444) · tôm sú −0,6 kg chờ duyệt (−228.000)", chungTu: [["Bia Hà Nội chai", "−2 chai, đã duyệt", "−24.444"], ["Tôm sú đông lạnh", "−0,6 kg, chờ chủ quán duyệt", "−228.000"]] },
];
export default function ScreenF1_7_4() {
  const [chon, setChon] = useState("Hủy món sau chế biến");
  const k = KHOAN.find((x) => x.ten === chon);
  return (
    <>
      <header className="ph">
        <div>
          <h1>Kiểm soát thất thoát</h1>
          <p className="ctx">Mọi khoản giảm, hủy, hoàn và chênh lệch trong kỳ, theo người thực hiện và người duyệt</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="file-spreadsheet" />
            Xuất Excel
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="select">Ngày 14/11/2026</div>
        <div className="select">Người duyệt: Tất cả</div>
        <div className="select">Người thực hiện: Tất cả</div>
      </div>
      <div className="content">
        <div className="split-r" style={{ gridTemplateColumns: "minmax(0,1fr) 420px" }}>
          <div className="tbl-wrap">
            <table className="tbl">
              <thead>
                <tr>
                  <th>Khoản</th>
                  <th className="num">Số lần</th>
                  <th className="num">Giá trị (đ)</th>
                  <th>Chứng từ, chi tiết</th>
                </tr>
              </thead>
              <tbody>
                {KHOAN.map((k) => (
                  <tr
                    key={k.ten}
                    className={[k.cls, chon === k.ten && "sel"].filter(Boolean).join(" ") || undefined}
                    tabIndex={0}
                    style={{ cursor: "pointer" }}
                    aria-selected={chon === k.ten}
                    onClick={() => setChon(k.ten)}
                    onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); setChon(k.ten); } }}
                  >
                    <td className="b">{k.ten}</td>
                    <td className="num">{k.lan}</td>
                    <td className="num">
                      {k.gt}
                      {k.theo && <span className="sub">{k.theo}</span>}
                    </td>
                    <td className="sm">{k.ct}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {chon !== "Hủy món sau chế biến" ? (
            <div className="card">
              <div className="card-h"><h3>{k.ten} · {k.lan}</h3></div>
              <div className="card-b">
                <div className="tbl-wrap">
                  <table className="tbl compact">
                    <thead><tr><th>Chứng từ</th><th>Chi tiết</th><th className="num">Giá trị</th></tr></thead>
                    <tbody>{k.chungTu.map(([a, b, c]) => <tr key={a}><td className="b">{a}</td><td className="sm">{b}</td><td className="num">{c}</td></tr>)}</tbody>
                  </table>
                </div>
                <p className="hint mt-2">Bấm một khoản khác ở bảng trái để xem chứng từ của khoản đó.</p>
              </div>
            </div>
          ) : (
          <div className="card">
            <div className="card-h">
              <h3>Hủy món sau chế biến · 6 lần</h3>
            </div>
            <div className="card-b">
              <div className="tbl-wrap">
                <table className="tbl compact">
                  <thead>
                    <tr>
                      <th>Giờ</th>
                      <th>Bàn · món</th>
                      <th>Đề nghị</th>
                      <th className="num">Giá trị</th>
                    </tr>
                  </thead>
                  <tbody>
                    {/* Giờ đề nghị hủy, khớp F1.2.3 và mẫu 01 */}
                    <tr>
                      <td>20:12</td>
                      <td>B10 · Nem chua rán</td>
                      <td>Phạm Thu Trang</td>
                      <td className="num">65.000</td>
                    </tr>
                    <tr>
                      <td>20:17</td>
                      <td>S03 · Gà rang muối</td>
                      <td>Nguyễn Thị Mai</td>
                      <td className="num">180.000</td>
                    </tr>
                    <tr>
                      <td>20:20</td>
                      <td>B05 · Ngô chiên bơ (duyệt 20:22)</td>
                      <td>Trần Văn Nam</td>
                      <td className="num">50.000</td>
                    </tr>
                    <tr className="off">
                      <td colSpan="4" className="center sm">
                        … 3 lần khác, tổng 115.000
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <h4 className="mt-4">Theo người duyệt</h4>
              <div className="hbar">
                <span>Đỗ Minh Tuấn</span>
                <span className="tr">
                  <i style={{ width: "100%" }} />
                </span>
                <span className="right b">6 lần</span>
              </div>
              <p className="hint mt-2">Bấm một khoản ở bảng trái để xem từng chứng từ.</p>
            </div>
          </div>
          )}
        </div>
      </div>
    </>
  );
}
