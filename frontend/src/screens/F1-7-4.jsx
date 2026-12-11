import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-7-4.html */
export const meta = { screen: "F1.7.4", day: "Chủ nhật 15/11/2026", time: "09:25" };

export default function ScreenF1_7_4() {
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
                <tr>
                  <td className="b">Hủy hàng hết hạn</td>
                  <td className="num">1 phiếu</td>
                  <td className="num">
                    70.000
                    <span className="sub">giá vốn</span>
                  </td>
                  <td className="sm">HH-20261114-01 · 2 túi đậu phộng rang</td>
                </tr>
                <tr>
                  <td className="b">Hủy hàng tươi cuối ngày</td>
                  <td className="num">1 phiếu</td>
                  <td className="num">
                    56.000
                    <span className="sub">giá vốn</span>
                  </td>
                  <td className="sm">HC-20261114-01 · 0,4 kg thịt ba chỉ</td>
                </tr>
                <tr className="sel">
                  <td className="b">Hủy món sau chế biến</td>
                  <td className="num">6</td>
                  <td className="num">
                    410.000
                    <span className="sub">giá bán</span>
                  </td>
                  <td className="sm">Gồm 1 ngô chiên bơ bàn B05 · đều do Đỗ Minh Tuấn duyệt</td>
                </tr>
                <tr>
                  <td className="b">Giảm giá theo chương trình</td>
                  <td className="num">19 hóa đơn</td>
                  <td className="num">820.000</td>
                  <td className="sm">KM-11</td>
                </tr>
                <tr>
                  <td className="b">Giảm giá ngoài chương trình</td>
                  <td className="num">3 hóa đơn</td>
                  <td className="num">420.000</td>
                  <td className="sm">S08 150.000 · B11 120.000 · S01 150.000 · quản lý ca duyệt</td>
                </tr>
                <tr>
                  <td className="b">Hoàn tiền</td>
                  <td className="num">1</td>
                  <td className="num">150.000</td>
                  <td className="sm">HT-20261114-01 · bàn S07</td>
                </tr>
                <tr className="warn">
                  <td className="b">Chênh lệch chốt ca</td>
                  <td className="num">1</td>
                  <td className="num">−20.000</td>
                  <td className="sm">Ca B · Lê Thị Hoa, Đỗ Minh Tuấn xác nhận</td>
                </tr>
                <tr>
                  <td className="b">Chênh lệch kiểm kê</td>
                  <td className="num">2</td>
                  <td className="num">
                    −252.444
                    <span className="sub">giá vốn</span>
                  </td>
                  <td className="sm">Bia −2 chai đã duyệt (−24.444) · tôm sú −0,6 kg chờ duyệt (−228.000)</td>
                </tr>
              </tbody>
            </table>
          </div>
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
                    <tr>
                      <td>19:42</td>
                      <td>B05 · Ngô chiên bơ</td>
                      <td>Trần Văn Nam</td>
                      <td className="num">50.000</td>
                    </tr>
                    <tr>
                      <td>19:58</td>
                      <td>S03 · Gà rang muối</td>
                      <td>Nguyễn Thị Mai</td>
                      <td className="num">180.000</td>
                    </tr>
                    <tr>
                      <td>20:20</td>
                      <td>B09 · Nem chua rán</td>
                      <td>Phạm Thu Trang</td>
                      <td className="num">65.000</td>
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
        </div>
      </div>
    </>
  );
}
