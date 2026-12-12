import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-3-3.html */
export const meta = { screen: "F1.3.3", day: "Thứ Hai 16/11/2026", time: "10:00" };

export default function ScreenF1_3_3() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu ban hành giá › <b>BG-20261116-01</b>
          </div>
          <h1 className="mt-2">Phiếu ban hành giá bán</h1>
          <p className="ctx">Giá cũ không bị sửa; mỗi lần đổi giá là một phiếu mới có giờ hiệu lực</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Nháp</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="doc-meta">
              <div>
                <div className="k">Số phiếu</div>
                <div className="v">BG-20261116-01</div>
              </div>
              <div>
                <div className="k">Người lập</div>
                <div className="v">Phạm Quốc Hưng (chủ quán)</div>
              </div>
              <div>
                <div className="k">Ngày lập</div>
                <div className="v">16/11/2026 10:00</div>
              </div>
              <div className="field">
                <label>
                  Hiệu lực từ <span className="req">*</span>
                </label>
                <input className="input" defaultValue="20/11/2026 06:00" />
              </div>
            </div>
            <div className="card-b" style={{ paddingTop: "0" }}>
              <div className="field">
                <label>
                  Lý do <span className="req">*</span>
                </label>
                <input className="input" defaultValue="Giá nhập mực và tôm tăng từ tháng 11" />
              </div>
              <div className="row between mt-4">
                <h3>Các món đổi giá</h3>
                <button className="btn btn-secondary btn-sm">
                  <Icon name="plus" />
                  Thêm món
                </button>
              </div>
              <div className="tbl-wrap mt-2">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Món</th>
                      <th>Đơn vị</th>
                      <th className="num">Giá hiện hành</th>
                      <th className="num">Giá mới</th>
                      <th className="num">Chênh lệch</th>
                      <th />
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="b">M034 Mực nướng sa tế</td>
                      <td>Đĩa</td>
                      <td className="num">150.000 đ</td>
                      <td className="num edit">165.000 đ</td>
                      <td className="num">+10,0%</td>
                      <td className="num">
                        <Icon name="x" className="ic-sm" />
                      </td>
                    </tr>
                    <tr>
                      <td className="b">M041 Lẩu thái hải sản</td>
                      <td>Nồi</td>
                      <td className="num">280.000 đ</td>
                      <td className="num edit">295.000 đ</td>
                      <td className="num">+5,4%</td>
                      <td className="num">
                        <Icon name="x" className="ic-sm" />
                      </td>
                    </tr>
                    <tr className="new">
                      <td className="b">M045 Tôm sú nướng muối ớt</td>
                      <td>Đĩa</td>
                      <td className="num">190.000 đ</td>
                      <td className="num">
                        <input className="input sm num err" defaultValue="0 đ" />
                      </td>
                      <td className="num">—</td>
                      <td className="num">
                        <Icon name="x" className="ic-sm" />
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <p className="errmsg mt-2">
                <Icon name="alert-circle" />
                Giá mới của Tôm sú nướng muối ớt phải lớn hơn 0. Nhập giá hoặc bỏ dòng.
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Xóa nháp</button>
              <button className="btn btn-secondary">Lưu nháp</button>
              <button className="btn btn-primary">
                <Icon name="stamp" />
                Ban hành phiếu
              </button>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Phiếu đã ban hành</h3>
            </div>
            <div className="card-b">
              <div className="history">
                <div className="ev">
                  <div className="t">BG-20261001-01 · hiệu lực 01/10/2026 06:00</div>
                  Bia hơi 14.000 → 15.000 đ / cốc · 1 món
                </div>
                <div className="ev">
                  <div className="t">BG-20260815-02 · hiệu lực 20/08/2026 06:00</div>
                  Thêm 4 món nướng mới · 4 món
                </div>
                <div className="ev">
                  <div className="t">BG-20260501-01 · hiệu lực 01/05/2026 06:00</div>
                  Điều chỉnh mùa hè · 12 món
                </div>
              </div>
              <p className="hint">Hóa đơn luôn lấy giá của phiếu có hiệu lực tại giờ gọi món.</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
