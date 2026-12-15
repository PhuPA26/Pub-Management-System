import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-7-2.html */
export const meta = { screen: "F1.7.2", day: "Chủ nhật 15/11/2026", time: "09:15" };

export default function ScreenF1_7_2() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Món bán chạy</h1>
          <p className="ctx">Tính trên dòng hóa đơn đã thanh toán; không tính món hủy và đồ uống trả lại</p>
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
        <div className="seg">
          <span className="on">Theo số lượng</span>
          <span>Theo doanh thu</span>
        </div>
        <div className="chips">
          <span className="chip on">Món ăn</span>
          <span className="chip">Đồ uống</span>
        </div>
        <div className="select">Mọi nhóm món</div>
      </div>
      <div className="content stack-lg">
        <div className="banner b-info">
          <Icon name="sparkles" />
          <div className="grow">
            Danh sách <b>Bán chạy</b> hiển thị cho khách và phục vụ lập lại sau mỗi lần chốt báo cáo ngày, trên 30 ngày
            đã chốt, xếp theo số lượng: 6 món ăn và 2 đồ uống. Chủ quán chỉ được ẩn món, không thêm tay.
          </div>
        </div>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th className="num">Hạng</th>
                <th style={{ minWidth: "210px" }}>Món</th>
                <th>Nhóm</th>
                <th className="num">Số lượng</th>
                <th className="num">Doanh thu (đ)</th>
                <th>Danh sách Bán chạy (lập sau chốt 14/11)</th>
                <th>Dòng lý do trên app khách</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="num b">1</td>
                <td className="b">Nem chua rán</td>
                <td>Mồi nhậu</td>
                <td className="num">38 đĩa</td>
                <td className="num">2.470.000</td>
                <td>
                  <span className="tag s-success">Đang hiện</span>
                </td>
                <td className="sm">Top 1 món ăn 30 ngày qua</td>
              </tr>
              <tr>
                <td className="num b">2</td>
                <td className="b">Ngô chiên bơ</td>
                <td>Mồi nhậu</td>
                <td className="num">31 đĩa</td>
                <td className="num">1.550.000</td>
                <td>
                  <span className="tag s-success">Đang hiện</span>
                </td>
                <td className="sm">Top 2 món ăn 30 ngày qua</td>
              </tr>
              <tr>
                <td className="num b">3</td>
                <td className="b">Ba chỉ nướng</td>
                <td>Nướng</td>
                <td className="num">23 đĩa</td>
                <td className="num">2.760.000</td>
                <td>
                  <span className="tag s-success">Đang hiện</span>
                </td>
                <td className="sm">Top 3 món ăn 30 ngày qua</td>
              </tr>
              <tr className="new">
                <td className="num b">4</td>
                <td className="b">
                  Lẩu thái hải sản
                  <span className="sub">Doanh thu cao nhất ngày</span>
                </td>
                <td>Lẩu</td>
                <td className="num">22 nồi</td>
                <td className="num">6.160.000</td>
                <td>
                  <span className="tag s-success">Đang hiện</span>
                </td>
                <td className="sm">Bán chạy nhất nhóm Lẩu</td>
              </tr>
              <tr>
                <td className="num b">5</td>
                <td className="b">Gà rang muối (nửa con)</td>
                <td>Mồi nhậu</td>
                <td className="num">19 đĩa</td>
                <td className="num">3.420.000</td>
                <td>
                  <span className="tag s-success">Đang hiện</span>
                </td>
                <td className="sm">Cứ 10 bàn có 3 bàn gọi</td>
              </tr>
              <tr>
                <td className="num b">6</td>
                <td className="b">Mực nướng sa tế</td>
                <td>Nướng</td>
                <td className="num">7 đĩa</td>
                <td className="num">
                  900.000
                  <span className="sub">1.050.000 trừ hoàn 150.000 (S07)</span>
                </td>
                <td>
                  <span className="tag s-warning">Đang hiện · hết món</span>
                </td>
                <td className="sm">Cứ 10 bàn có 2 bàn gọi</td>
              </tr>
              <tr className="off">
                <td className="num">7</td>
                <td>Đậu phụ tẩm hành</td>
                <td>Mồi nhậu</td>
                <td className="num">6 đĩa</td>
                <td className="num">270.000</td>
                <td>
                  <span className="tag s-neutral">Không vào danh sách</span>
                </td>
                <td className="sm">Ngoài 6 món ăn đứng đầu 30 ngày</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div className="grid g2">
          <div className="card">
            <div className="card-h">
              <h3>Đồ uống</h3>
            </div>
            <div className="card-b">
              <div className="hbar">
                <span>
                  1 · Bia hơi <span className="tag s-success nodot">Hiện</span>
                </span>
                <span className="tr">
                  <i style={{ width: "100%" }} />
                </span>
                <span className="right b">240 cốc</span>
              </div>
              <div className="hbar">
                <span>
                  2 · Bia Hà Nội chai <span className="tag s-success nodot">Hiện</span>
                </span>
                <span className="tr">
                  <i style={{ width: "78%" }} />
                </span>
                <span className="right b">186 chai</span>
              </div>
              <div className="hbar">
                <span>3 · Coca-Cola lon</span>
                <span className="tr">
                  <i style={{ width: "17%" }} />
                </span>
                <span className="right b">41 lon</span>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Ẩn khỏi danh sách Bán chạy</h3>
            </div>
            <div className="card-b">
              <div className="empty" style={{ padding: "16px" }}>
                <Icon name="eye-off" />
                <div className="mt-2">
                  Chủ quán chưa ẩn món nào. Ẩn trên form món; món bị ẩn hiện nhãn{" "}
                  <span className="tag s-neutral">Chủ quán đã ẩn</span> ở bảng trên và món kế tiếp được đưa vào.
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
