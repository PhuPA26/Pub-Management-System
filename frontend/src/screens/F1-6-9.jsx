import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-9.html */
export const meta = { screen: "F1.6.9", day: "Chủ nhật 15/11/2026", time: "09:00" };

export default function ScreenF1_6_9() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Bảng công tháng</h1>
          <p className="ctx">Căn cứ để chủ quán tính lương; tính lương nằm ngoài hệ thống</p>
        </div>
        <div className="acts">
          <button className="btn btn-primary">
            <Icon name="file-spreadsheet" />
            Xuất Excel
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="select">Tháng 11/2026 (đến 14/11)</div>
        <div className="chips">
          <span className="chip on">Phục vụ</span>
          <span className="chip">Thu ngân</span>
          <span className="chip">Bếp</span>
          <span className="chip">Pha chế</span>
          <span className="chip">Tất cả</span>
        </div>
      </div>
      <div className="content stack-lg">
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Nhân viên</th>
                <th className="num">Số ca</th>
                <th className="num">Tổng giờ công</th>
                <th className="num">Đi muộn</th>
                <th className="num">Về sớm</th>
                <th className="num">Bổ sung chấm công</th>
                <th className="num">Giờ làm thêm</th>
              </tr>
            </thead>
            <tbody>
              <tr className="sel">
                <td className="b">Trần Văn Nam</td>
                <td className="num">12</td>
                <td className="num">94 giờ 18 phút</td>
                <td className="num warning-t b">2</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num">0</td>
              </tr>
              <tr>
                <td className="b">Phạm Thu Trang</td>
                <td className="num">11</td>
                <td className="num">72 giờ 00 phút</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num">0</td>
              </tr>
              <tr>
                <td className="b">Nguyễn Thị Mai</td>
                <td className="num">11</td>
                <td className="num">70 giờ 00 phút</td>
                <td className="num">1</td>
                <td className="num">0</td>
                <td className="num">1</td>
                <td className="num">0</td>
              </tr>
              <tr className="off">
                <td colSpan="7" className="center sm">
                  … 5 phục vụ chính thức và phục vụ bán thời gian khác
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div className="card">
          <div className="card-h">
            <h3>Chi tiết theo ngày · Trần Văn Nam</h3>
          </div>
          <div className="card-b">
            <div className="tbl-wrap">
              <table className="tbl compact">
                <thead>
                  <tr>
                    <th>Ngày</th>
                    <th>Ca</th>
                    <th>Vào</th>
                    <th>Ra</th>
                    <th className="num">Giờ công tính</th>
                    <th>Đi muộn</th>
                    <th>Về sớm</th>
                    <th>Bổ sung</th>
                    <th>Ghi chú</th>
                  </tr>
                </thead>
                <tbody>
                  <tr className="warn">
                    <td>14/11</td>
                    <td>B</td>
                    <td>16:12</td>
                    <td>00:14</td>
                    <td className="num">7 giờ 48 phút</td>
                    <td>12 phút</td>
                    <td>—</td>
                    <td>—</td>
                    <td className="sm">14 phút sau 24:00 không xác nhận làm thêm</td>
                  </tr>
                  <tr>
                    <td>13/11</td>
                    <td>B</td>
                    <td>15:57</td>
                    <td>00:03</td>
                    <td className="num">8 giờ 00 phút</td>
                    <td>—</td>
                    <td>—</td>
                    <td>—</td>
                    <td />
                  </tr>
                  <tr>
                    <td>12/11</td>
                    <td>B</td>
                    <td>16:00</td>
                    <td>23:58</td>
                    <td className="num">7 giờ 58 phút</td>
                    <td>—</td>
                    <td>—</td>
                    <td>—</td>
                    <td />
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
