import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-8.html */
export const meta = { screen: "F1.8.8", day: "Chủ nhật 15/11/2026", time: "10:20" };

export default function ScreenF1_8_8() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Mẫu voucher</h1>
          <p className="ctx">Voucher chỉ phát từ mẫu đã ban hành</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm mẫu
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          <span className="chip on">
            Tất cả <span className="n">5</span>
          </span>
          <span className="chip">Đổi điểm</span>
          <span className="chip">Sinh nhật</span>
          <span className="chip">Lên hạng</span>
          <span className="chip">Đợt phát</span>
        </div>
      </div>
      <div className="content">
        <div className="split-r">
          <div className="tbl-wrap">
            <table className="tbl">
              <thead>
                <tr>
                  <th>Mã</th>
                  <th>Tên</th>
                  <th>Nguồn phát</th>
                  <th>Giảm</th>
                  <th className="num">Hóa đơn từ</th>
                  <th className="num">Hiệu lực</th>
                  <th>Trạng thái</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>VC-01</td>
                  <td className="b">Đổi 100 điểm</td>
                  <td>Đổi điểm · 100 điểm</td>
                  <td>50.000 đ</td>
                  <td className="num">300.000</td>
                  <td className="num">30 ngày</td>
                  <td>
                    <span className="tag s-success">Đang dùng</span>
                  </td>
                </tr>
                <tr>
                  <td>VC-02</td>
                  <td className="b">Đổi 300 điểm</td>
                  <td>Đổi điểm · 300 điểm</td>
                  <td>150.000 đ</td>
                  <td className="num">800.000</td>
                  <td className="num">30 ngày</td>
                  <td>
                    <span className="tag s-success">Đang dùng</span>
                  </td>
                </tr>
                <tr>
                  <td>VC-03</td>
                  <td className="b">Mừng sinh nhật</td>
                  <td>Sinh nhật</td>
                  <td>15%, trần 150.000</td>
                  <td className="num">400.000</td>
                  <td className="num">Trong tháng sinh</td>
                  <td>
                    <span className="tag s-success">Đang dùng</span>
                  </td>
                </tr>
                <tr>
                  <td>VC-04</td>
                  <td className="b">Chào hạng Bạc</td>
                  <td>Lên hạng</td>
                  <td>Tặng 1 Nem chua rán</td>
                  <td className="num">200.000</td>
                  <td className="num">60 ngày</td>
                  <td>
                    <span className="tag s-success">Đang dùng</span>
                  </td>
                </tr>
                <tr className="sel">
                  <td>VC-05</td>
                  <td className="b">Cảm ơn khách quen</td>
                  <td>Đợt phát</td>
                  <td>10%, trần 100.000</td>
                  <td className="num">500.000</td>
                  <td className="num">Theo đợt</td>
                  <td>
                    <span className="tag s-success">Đang dùng</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>VC-05 · Cảm ơn khách quen</h3>
            </div>
            <div className="card-b stack">
              <div className="field">
                <label>
                  Nguồn phát <span className="req">*</span>
                </label>
                <div className="select">Đợt phát cho khách quen</div>
              </div>
              <div className="field">
                <label>
                  Loại giảm <span className="req">*</span>
                </label>
                <div className="opt-row">
                  <span className="radio on">Theo %</span>
                  <span className="radio">Số tiền</span>
                  <span className="radio">Tặng món</span>
                </div>
              </div>
              <div className="grid g2">
                <div className="field">
                  <label>Mức giảm</label>
                  <input className="input num" defaultValue="10%" />
                </div>
                <div className="field">
                  <label>Mức trần</label>
                  <input className="input num" defaultValue="100.000 đ" />
                </div>
              </div>
              <div className="grid g2">
                <div className="field">
                  <label>Hóa đơn tối thiểu</label>
                  <input className="input num" defaultValue="500.000 đ" />
                </div>
                <div className="field">
                  <label>Số ngày hiệu lực</label>
                  <input className="input num" defaultValue="Theo đợt" />
                </div>
              </div>
              <div className="field">
                <label>Phạm vi món</label>
                <div className="select">Mọi món, trừ phí decor</div>
              </div>
              <p className="hint">
                Mỗi hóa đơn áp một ưu đãi: voucher hoặc chương trình giảm giá, lấy mức lợi hơn cho khách.
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Ngừng dùng</button>
              <button className="btn btn-primary">Lưu</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
