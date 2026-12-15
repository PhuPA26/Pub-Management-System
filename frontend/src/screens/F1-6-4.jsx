import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-4.html */
export const meta = { screen: "F1.6.4", day: "Chủ nhật 15/11/2026 · Ngày kinh doanh 14/11/2026", time: "00:52" };

export default function ScreenF1_6_4() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Danh sách đóng quán › <b>Ngày kinh doanh 14/11/2026</b>
          </div>
          <h1 className="mt-2">Danh sách đóng quán</h1>
          <p className="ctx">
            Lập lúc 23:30 bởi Đỗ Minh Tuấn · người có tên được thao tác sau giờ ca đúng việc được giao
          </p>
        </div>
        <div className="acts">
          <span className="tag s-info">Đang hiệu lực</span>
        </div>
      </header>
      <div className="content stack-lg">
        <div className="banner b-info">
          <Icon name="lock-keyhole" />
          <div className="grow">
            Quyền tạm tự khóa khi chốt báo cáo ngày hoặc lúc <b>02:00</b>, mốc nào đến trước.
          </div>
        </div>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Nhân viên</th>
                <th>Việc được giao</th>
                <th>Xong việc</th>
                <th>Trạng thái</th>
                <th />
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="b">
                  Đỗ Minh Tuấn
                  <span className="sub">Quản lý ca B</span>
                </td>
                <td>
                  <div className="chips">
                    <span className="chip">Xác nhận hủy hàng tươi</span>
                    <span className="chip">Nhận bàn giao chốt ca</span>
                    <span className="chip">Kiểm kê</span>
                    <span className="chip">Chốt báo cáo ngày</span>
                  </div>
                </td>
                <td>—</td>
                <td>
                  <span className="tag s-warning">Đang làm</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr>
                <td className="b">
                  Lê Thị Hoa
                  <span className="sub">Thu ngân thanh toán</span>
                </td>
                <td>
                  <div className="chips">
                    <span className="chip">Thanh toán bàn cuối</span>
                    <span className="chip">Chốt ca</span>
                  </div>
                </td>
                <td>00:40</td>
                <td>
                  <span className="tag s-success">Xong</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr>
                <td className="b">
                  Ngô Thị Lan
                  <span className="sub">Pha chế</span>
                </td>
                <td>
                  <div className="chips">
                    <span className="chip">Kiểm kê đồ uống</span>
                  </div>
                </td>
                <td>00:50</td>
                <td>
                  <span className="tag s-success">Xong</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr>
                <td className="b">Hoàng Văn Bình <span className="sub">Bếp trưởng</span></td>
                <td>
                  <div className="chips">
                    <span className="chip">Lập phiếu hủy hàng tươi</span>
                  </div>
                </td>
                <td>23:45</td>
                <td>
                  <span className="tag s-success">Xong</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr className="new">
                <td>
                  <div className="select sm">
                    <span className="ph-t">Thêm nhân viên ở lại</span>
                  </div>
                </td>
                <td>
                  <div className="select sm">
                    <span className="ph-t">Chọn việc</span>
                  </div>
                </td>
                <td />
                <td />
                <td />
              </tr>
            </tbody>
          </table>
        </div>
        <div className="row" style={{ justifyContent: "flex-end" }}>
          <button className="btn btn-primary">
            <Icon name="save" />
            Lưu danh sách
          </button>
        </div>
      </div>
    </>
  );
}
