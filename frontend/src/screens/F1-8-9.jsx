import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-9.html */
export const meta = { screen: "F1.8.9", day: "Chủ nhật 15/11/2026", time: "10:30" };

export default function ScreenF1_8_9() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Đợt phát voucher › <b>DPV-2026-11-02</b>
          </div>
          <h1 className="mt-2">Đợt phát voucher khách quen</h1>
          <p className="ctx">Mời khách quen lâu chưa quay lại</p>
        </div>
        <div className="acts">
          <span className="tag s-neutral">Nháp</span>
          <button className="btn btn-secondary">Lưu nháp</button>
          <button className="btn btn-primary">
            <Icon name="send" />
            Phát và gửi thông báo
          </button>
        </div>
      </header>
      <div className="content stack-lg">
        <div className="card">
          <div className="card-b">
            <div className="form-grid">
              <div className="field c4">
                <label>
                  Mẫu voucher <span className="req">*</span>
                </label>
                <div className="select">VC-05 · Cảm ơn khách quen</div>
              </div>
              <div className="field c2">
                <label>
                  Hạn dùng <span className="req">*</span>
                </label>
                <input className="input" defaultValue="15/12/2026" />
              </div>
              <div className="field c6">
                <label>Lời nhắn trên app</label>
                <textarea className="textarea" style={{ minHeight: "44px" }} defaultValue="Lâu rồi chưa gặp! Quán tặng bạn 10% cho lần ghé tới." />
              </div>
            </div>
            <div className="fs mt-4">
              <div className="fs-t">Điều kiện lọc khách</div>
            </div>
            <div className="form-grid">
              <div className="field c4">
                <label>Hạng</label>
                <div className="opt-row">
                  <span className="check">Thành viên</span>
                  <span className="check on">Bạc</span>
                  <span className="check on">Vàng</span>
                </div>
              </div>
              <div className="field c4">
                <label>Chi tiêu 12 tháng từ</label>
                <input className="input num" defaultValue="5.000.000 đ" />
              </div>
              <div className="field c4">
                <label>Lần ghé gần nhất</label>
                <div className="select">Cách đây trên 30 ngày</div>
              </div>
            </div>
          </div>
        </div>
        <div className="card">
          <div className="card-h">
            <h3>Danh sách khách nhận · 36 khách (1 khách bị bỏ khỏi đợt)</h3>
            <span className="hint">Chỉ tài khoản đã kích hoạt, không bị khóa</span>
          </div>
          <div className="card-b">
            <div className="tbl-wrap">
              <table className="tbl compact">
                <thead>
                  <tr>
                    <th>
                      <span className="check on" />
                    </th>
                    <th>Khách</th>
                    <th>Số điện thoại</th>
                    <th>Hạng</th>
                    <th className="num">Chi tiêu 12 tháng</th>
                    <th>Lần ghé gần nhất</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>
                      <span className="check on" />
                    </td>
                    <td className="b">Lê Hoàng Phúc</td>
                    <td>09xx xxx 112</td>
                    <td>
                      <span className="tag s-brand">Vàng</span>
                    </td>
                    <td className="num">21.400.000</td>
                    <td>02/10/2026</td>
                  </tr>
                  <tr>
                    <td>
                      <span className="check on" />
                    </td>
                    <td className="b">Đỗ Thị Hạnh</td>
                    <td>09xx xxx 540</td>
                    <td>
                      <span className="tag s-brand">Bạc</span>
                    </td>
                    <td className="num">6.120.000</td>
                    <td>28/09/2026</td>
                  </tr>
                  <tr>
                    <td>
                      <span className="check" />
                    </td>
                    <td className="b">
                      Vũ Đức Anh <span className="cap muted">· bỏ khỏi đợt</span>
                    </td>
                    <td>09xx xxx 019</td>
                    <td>
                      <span className="tag s-brand">Bạc</span>
                    </td>
                    <td className="num">5.380.000</td>
                    <td>11/10/2026</td>
                  </tr>
                  <tr className="off">
                    <td colSpan="6" className="center sm">
                      … 34 khách khác
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <p className="hint mt-3">
              Mỗi khách nhận một voucher gắn với tài khoản, dùng một lần, không chuyển nhượng. Sau khi phát, đợt khóa và
              chỉ xem.
            </p>
          </div>
        </div>
      </div>
    </>
  );
}
