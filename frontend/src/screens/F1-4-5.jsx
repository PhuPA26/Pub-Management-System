import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-5.html */
export const meta = { screen: "F1.4.5", day: "Thứ Hai 16/11/2026", time: "08:30" };

export default function ScreenF1_4_5() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu trả nhà cung cấp › <b>TR-20261116-01</b>
          </div>
          <h1 className="mt-2">Phiếu trả nhà cung cấp</h1>
          <p className="ctx">Trả hàng đã nhập kho; trừ theo lô, lô hết hạn trước xuất trước</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Nháp</span>
        </div>
      </header>
      <div className="content">
        <div className="card">
          <div className="doc-meta">
            <div>
              <div className="k">Số phiếu</div>
              <div className="v">TR-20261116-01</div>
            </div>
            <div className="field">
              <label>
                Nhà cung cấp <span className="req">*</span>
              </label>
              <div className="select">Đại lý bia Minh Phát</div>
            </div>
            <div className="field">
              <label>Phiếu nhập gốc</label>
              <div className="select">—</div>
              <span className="hint">Không bắt buộc</span>
            </div>
            <div>
              <div className="k">Người lập</div>
              <div className="v">Vũ Văn Hải</div>
            </div>
          </div>
          <div className="card-b" style={{ paddingTop: "0" }}>
            <div className="field">
              <label>
                Lý do <span className="req">*</span>
              </label>
              <div className="textarea" style={{ minHeight: "44px" }}>
                Đại lý đổi lô Coca-Cola cận hạn theo thỏa thuận đổi hàng trong 7 ngày
              </div>
            </div>
            <div className="tbl-wrap mt-4">
              <table className="tbl">
                <thead>
                  <tr>
                    <th>Nguyên liệu</th>
                    <th>Lô</th>
                    <th>Hạn sử dụng</th>
                    <th className="num">Tồn lô</th>
                    <th className="num">Đang giữ</th>
                    <th className="num">SL trả</th>
                    <th className="num">Giá vốn</th>
                    <th className="num">Giá trị</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="b">Coca-Cola lon</td>
                    <td>
                      COC-261020 <span className="tag s-warning">Cận hạn</span>
                    </td>
                    <td>05/12/2026</td>
                    <td className="num">19</td>
                    <td className="num">0</td>
                    <td className="num edit b">19</td>
                    <td className="num">9.167 đ</td>
                    <td className="num">174.173 đ</td>
                  </tr>
                </tbody>
                <tfoot>
                  <tr>
                    <td colSpan="7">Tổng giá trị trả</td>
                    <td className="num">174.173 đ</td>
                  </tr>
                </tfoot>
              </table>
            </div>
            <p className="hint mt-2">
              Không trả quá tồn lô trừ lượng đang giữ cho order chưa thanh toán. Sau khi lưu, số phần còn bán của
              Coca-Cola lon được tính lại.
            </p>
          </div>
          <div className="card-f">
            <button className="btn btn-text">Xóa nháp</button>
            <button className="btn btn-primary">
              <Icon name="save" />
              Lưu phiếu trả
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
