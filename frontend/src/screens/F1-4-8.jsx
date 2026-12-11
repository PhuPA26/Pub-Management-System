import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-8.html */
export const meta = { screen: "F1.4.8", time: "23:45" };

export default function ScreenF1_4_8() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu hủy hàng tươi › <b>HC-20261114-01</b>
          </div>
          <h1 className="mt-2">Phiếu hủy hàng tươi cuối ngày</h1>
          <p className="ctx">
            Hàng tươi trong ngày luôn về 0 cuối ngày; phần lệch giữa sổ sách và số cân chuyển thành chênh lệch kiểm kê
          </p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Nháp</span>
        </div>
      </header>
      <div className="content">
        <div className="banner b-info">
          <Icon name="list-checks" />
          <div className="grow">
            Bạn có tên trong danh sách đóng quán 14/11 với việc "Lập phiếu hủy hàng tươi cuối ngày".
          </div>
        </div>
        <div className="card mt-4">
          <div className="doc-meta">
            <div>
              <div className="k">Số phiếu</div>
              <div className="v">HC-20261114-01</div>
            </div>
            <div>
              <div className="k">Ngày kinh doanh</div>
              <div className="v">14/11/2026</div>
            </div>
            <div>
              <div className="k">Người lập</div>
              <div className="v">Bếp trưởng</div>
            </div>
            <div>
              <div className="k">Xác nhận · quản lý ca B</div>
              <div className="v muted">Đỗ Minh Tuấn</div>
            </div>
          </div>
          <div className="card-b" style={{ paddingTop: "0" }}>
            <div className="tbl-wrap">
              <table className="tbl">
                <thead>
                  <tr>
                    <th>Nguyên liệu tươi</th>
                    <th className="num">Tồn sổ sách</th>
                    <th className="num">Đang giữ</th>
                    <th className="num">Hủy theo sổ sách</th>
                    <th className="num">Số cân thực tế</th>
                    <th className="num">Lệch → kiểm kê</th>
                    <th className="num">Giá trị hủy</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="b">Thịt ba chỉ</td>
                    <td className="num">0,4 kg</td>
                    <td className="num">0</td>
                    <td className="num">0,4 kg</td>
                    <td className="num edit b">0,4 kg</td>
                    <td className="num">0</td>
                    <td className="num">56.000 đ</td>
                  </tr>
                  <tr>
                    <td className="b">Mực ống tươi</td>
                    <td className="num">0</td>
                    <td className="num">0</td>
                    <td className="num">0</td>
                    <td className="num edit">0</td>
                    <td className="num">0</td>
                    <td className="num">0 đ</td>
                  </tr>
                </tbody>
                <tfoot>
                  <tr>
                    <td colSpan="6">Tổng giá trị hủy</td>
                    <td className="num">56.000 đ</td>
                  </tr>
                </tfoot>
              </table>
            </div>
            <p className="hint mt-2">
              Hủy theo sổ sách = tồn sổ sách − lượng đang giữ của bàn chưa thanh toán (phần đang giữ trừ kho khi bàn
              thanh toán). Nếu số cân khác số hủy theo sổ sách, phần lệch hiện ở cột "Lệch → kiểm kê" và chuyển sang
              biên bản kiểm kê.
            </p>
          </div>
          <div className="card-f">
            <button className="btn btn-secondary">Lưu nháp</button>
            <button className="btn btn-primary">
              <Icon name="send" />
              Gửi quản lý ca B xác nhận
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
