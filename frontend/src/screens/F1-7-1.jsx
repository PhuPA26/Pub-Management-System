import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-7-1.html */
export const meta = { screen: "F1.7.1", day: "Chủ nhật 15/11/2026", time: "09:10" };

/* Doanh thu thuần theo khung giờ, triệu đồng: [khung, 14/11, 07/11]. Tổng 14/11 = 48,6 (làm tròn từ 48,65) */
const KHUNG_GIO = [
  ["10–12", 1.1, 1.0], ["12–14", 1.8, 1.6], ["14–16", 1.4, 1.3], ["16–18", 4.5, 3.9],
  ["18–20", 11.6, 10.3], ["20–22", 13.2, 12.1], ["22–24", 9.7, 9.2], ["24–02", 5.3, 4.7],
];
export default function ScreenF1_7_1() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Báo cáo doanh thu</h1>
          <p className="ctx">Doanh thu thuần theo ngày kinh doanh (06:00 – 05:59 hôm sau)</p>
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
        <div className="chips">
          <span className="chip on">Ngày</span>
          <span className="chip">Tuần</span>
          <span className="chip">Tháng</span>
          <span className="chip">Tùy chọn</span>
        </div>
        <div className="select">So với: Thứ Bảy 07/11</div>
        <div className="select">Mọi khu vực</div>
        <div className="grow" />
        <span className="tag s-success">Đã chốt 00:55</span>
      </div>
      <div className="content stack-lg">
        <div className="grid g4">
          <div className="card kpi">
            <div className="k">Doanh thu thuần</div>
            <div className="v">48.650.000</div>
            <div className="d success-t">▲ 7,6% so với 45.200.000</div>
          </div>
          <div className="card kpi">
            <div className="k">Số hóa đơn</div>
            <div className="v">62</div>
            <div className="d muted">Ca A 14 · Ca B 48</div>
          </div>
          <div className="card kpi">
            <div className="k">Lượt khách</div>
            <div className="v">218</div>
            <div className="d muted">Bình quân 223.000 đ/khách</div>
          </div>
          <div className="card kpi">
            <div className="k">Giảm giá</div>
            <div className="v">1.240.000</div>
            <div className="d muted">Theo chương trình 820.000 · ngoài 420.000</div>
          </div>
        </div>
        <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.4fr) minmax(0,1fr)" }}>
          <div className="tbl-wrap">
            <table className="tbl">
              <thead>
                <tr>
                  <th>Chỉ tiêu (đồng)</th>
                  <th className="num">Ca A</th>
                  <th className="num">Ca B</th>
                  <th className="num">Cả ngày</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Tạm tính</td>
                  <td className="num">7.760.000</td>
                  <td className="num">41.300.000</td>
                  <td className="num">49.060.000</td>
                </tr>
                <tr>
                  <td>Giảm giá</td>
                  <td className="num">−110.000</td>
                  <td className="num">−1.130.000</td>
                  <td className="num">−1.240.000</td>
                </tr>
                <tr>
                  <td>Phụ thu phòng riêng</td>
                  <td className="num">0</td>
                  <td className="num">980.000</td>
                  <td className="num">980.000</td>
                </tr>
                <tr>
                  <td>Hoàn tiền</td>
                  <td className="num">0</td>
                  <td className="num">−150.000</td>
                  <td className="num">−150.000</td>
                </tr>
                <tr>
                  <td>Phí decor và cọc decor bị giữ</td>
                  <td className="num">0</td>
                  <td className="num">0</td>
                  <td className="num">0</td>
                </tr>
              </tbody>
              <tfoot>
                <tr>
                  <td>Doanh thu thuần</td>
                  <td className="num">7.650.000</td>
                  <td className="num">41.000.000</td>
                  <td className="num">48.650.000</td>
                </tr>
              </tfoot>
            </table>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Theo phương thức thanh toán</h3>
            </div>
            <div className="card-b">
              <div className="hbar">
                <span>Chuyển khoản</span>
                <span className="tr">
                  <i style={{ width: "55%" }} />
                </span>
                <span className="right b">26.950.000</span>
              </div>
              <div className="hbar">
                <span>
                  Tiền mặt <span className="cap muted">(đã trừ hoàn 150.000)</span>
                </span>
                <span className="tr">
                  <i style={{ width: "39%" }} />
                </span>
                <span className="right b">19.200.000</span>
              </div>
              <div className="hbar">
                <span>Thẻ</span>
                <span className="tr">
                  <i style={{ width: "5%" }} />
                </span>
                <span className="right b">2.500.000</span>
              </div>
              <div className="divider" />
              <div className="row between b">
                <span>Cộng</span>
                <span>48.650.000</span>
              </div>
            </div>
          </div>
        </div>
        <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.4fr) minmax(0,1fr)" }}>
          <div className="card">
            <div className="card-h">
              <h3>Theo khung giờ</h3>
              <div className="legend">
                <span>14/11</span>
                <span className="prev">07/11</span>
              </div>
            </div>
            <div className="card-b">
              {/* Nhãn giá trị và trục (UI-10): doanh thu thuần theo khung giờ, triệu đồng; tổng 14/11 = 48,65 triệu (mẫu 05) */}
              <div className="row" style={{ alignItems: "stretch", gap: "8px" }}>
                <div className="bars-y">
                  <span>14 tr</span>
                  <span>7 tr</span>
                  <span>0</span>
                </div>
                <div className="bars grow">
                  {KHUNG_GIO.map(([khung, nay, truoc]) => [
                    <div key={khung + "-t"} className="b prev" style={{ height: (truoc / 14) * 100 + "%" }} title={`07/11 · ${khung} · ${truoc.toLocaleString("vi-VN")} triệu đ`} />,
                    <div key={khung + "-n"} className={"b" + (nay >= 11 ? " hi" : "")} style={{ height: (nay / 14) * 100 + "%" }} title={`14/11 · ${khung} · ${nay.toLocaleString("vi-VN")} triệu đ`}>
                      <span className="bars-v">{nay.toLocaleString("vi-VN")}</span>
                    </div>,
                  ])}
                </div>
              </div>
              <div className="bars-x" style={{ marginLeft: "42px" }}>
                <span>10–12</span>
                <span>12–14</span>
                <span>14–16</span>
                <span>16–18</span>
                <span>18–20</span>
                <span>20–22</span>
                <span>22–24</span>
                <span>24–02</span>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Theo khu vực</h3>
            </div>
            <div className="card-b">
              <div className="hbar">
                <span>Tầng 1 (B01–B16)</span>
                <span className="tr">
                  <i style={{ width: "44%" }} />
                </span>
                <span className="right b">21.300.000</span>
              </div>
              <div className="hbar">
                <span>Sân (S01–S10)</span>
                <span className="tr">
                  <i style={{ width: "35%" }} />
                </span>
                <span className="right b">16.900.000</span>
              </div>
              <div className="hbar">
                <span>Tầng 2 VIP (P01–P04)</span>
                <span className="tr">
                  <i style={{ width: "21%" }} />
                </span>
                <span className="right b">10.450.000</span>
              </div>
              <p className="hint mt-3">Doanh thu thuần đã trừ giảm giá và hoàn tiền của hóa đơn trong khu.</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
