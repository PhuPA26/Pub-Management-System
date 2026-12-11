import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-15.html */
export const meta = { screen: "F1.4.15", day: "Thứ Hai 16/11/2026", time: "09:00" };

export default function ScreenF1_4_15() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Phiếu điều chỉnh kho</h1>
          <p className="ctx">Sửa sai của chứng từ gốc bằng phiếu mới; không sửa, không xóa chứng từ gốc</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Lập phiếu điều chỉnh
          </button>
        </div>
      </header>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="list-h">Phiếu điều chỉnh</div>
            <div className="li on">
              <div className="t1">
                ĐC-20261116-01 <span className="tag s-warning">Nháp</span>
              </div>
              <div className="t2">Đơn giá PN-20261114-03 · tôm sú</div>
            </div>
            <div className="li">
              <div className="t1">
                ĐC-20261114-01 <span className="tag s-success">Đã ghi sổ</span>
              </div>
              <div className="t2">Từ kiểm kê KK-20261114-01 · bia −2 chai · tự lập</div>
            </div>
            <div className="li">
              <div className="t1">
                ĐC-20261109-01 <span className="tag s-success">Đã ghi sổ</span>
              </div>
              <div className="t2">Số lượng PN-20261108-01 · thịt ba chỉ</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div>
                <h2>ĐC-20261116-01</h2>
                <div className="muted sm">Lập bởi Vũ Văn Hải · 16/11/2026 09:00</div>
              </div>
              <span className="tag s-warning">Nháp</span>
            </div>
            <div className="card-b">
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Chứng từ gốc bị ghi sai <span className="req">*</span>
                  </label>
                  <div className="select">PN-20261114-03</div>
                  <span className="hint">Chọn phiếu nhập, phiếu trả nhà cung cấp hoặc phiếu hủy.</span>
                </div>
                <div className="field c6">
                  <label>
                    Loại điều chỉnh <span className="req">*</span>
                  </label>
                  <div className="seg">
                    <span>Số lượng</span>
                    <span className="on">Đơn giá</span>
                  </div>
                </div>
                <div className="field c12">
                  <label>
                    Lý do <span className="req">*</span>
                  </label>
                  <div className="textarea">
                    Nhà cung cấp xuất hóa đơn 370.000 đ/kg, phiếu nhập ghi nhầm 380.000 đ/kg
                  </div>
                </div>
              </div>
              <div className="tbl-wrap mt-4">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Nguyên liệu</th>
                      <th>Lô</th>
                      <th className="num">Trên chứng từ gốc</th>
                      <th className="num">Đúng</th>
                      <th className="num">Chênh</th>
                      <th className="num">Giá trị chênh</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="b">Tôm sú đông lạnh</td>
                      <td>TOM-261114</td>
                      <td className="num">380.000 đ/kg × 3,0</td>
                      <td className="num edit b">370.000 đ/kg</td>
                      <td className="num">−10.000 đ/kg</td>
                      <td className="num">−30.000 đ</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <p className="hint mt-2">
                Ghi sổ phiếu điều chỉnh đơn giá thì giá vốn bình quân của tôm sú được tính lại.
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Xóa nháp</button>
              <button className="btn btn-primary">
                <Icon name="save" />
                Lưu phiếu điều chỉnh
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
