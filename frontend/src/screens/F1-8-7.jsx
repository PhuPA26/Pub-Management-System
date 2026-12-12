import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-7.html */
export const meta = { screen: "F1.8.7", day: "Chủ nhật 15/11/2026", time: "10:10" };

export default function ScreenF1_8_7() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Chính sách điểm và hạng › <b>Bản 02 · hiệu lực 01/01/2027</b>
          </div>
          <h1 className="mt-2">Chính sách điểm và hạng thành viên</h1>
          <p className="ctx">Bản đang áp dụng: Bản 01 từ 01/03/2026 · bản mới chỉ áp cho giao dịch từ ngày hiệu lực</p>
        </div>
        <div className="acts">
          <span className="tag s-neutral">Nháp</span>
          <button className="btn btn-secondary">Lưu nháp</button>
          <button className="btn btn-primary">Ban hành</button>
        </div>
      </header>
      <div className="content stack-lg">
        <div className="card">
          <div className="card-b">
            <div className="fs">
              <div className="fs-t">Thông tin chính sách</div>
            </div>
            <div className="form-grid">
              <div className="field c3">
                <label>
                  Tích điểm <span className="req">*</span>
                </label>
                <input className="input" defaultValue="10.000 đ = 1 điểm" />
                <span className="hint">Tính trên tiền món sau giảm và phụ thu, không tính phí decor</span>
              </div>
              <div className="field c3">
                <label>
                  Hạn điểm <span className="req">*</span>
                </label>
                <div className="select">12 tháng kể từ ngày tích</div>
              </div>
              <div className="field c3">
                <label>
                  Kỳ xét hạng <span className="req">*</span>
                </label>
                <div className="select">Ngày 01 hằng tháng</div>
                <span className="hint">Theo chi tiêu 12 tháng gần nhất</span>
              </div>
              <div className="field c3">
                <label>
                  Ngày hiệu lực <span className="req">*</span>
                </label>
                <input className="input" defaultValue="01/01/2027" />
              </div>
            </div>
          </div>
        </div>
        <div className="card">
          <div className="card-h">
            <h3>Các hạng và ngưỡng chi tiêu</h3>
            <button className="btn btn-text btn-sm">
              <Icon name="plus" />
              Thêm hạng
            </button>
          </div>
          <div className="card-b">
            <div className="tbl-wrap">
              <table className="tbl">
                <thead>
                  <tr>
                    <th>Hạng</th>
                    <th className="num">Chi tiêu 12 tháng từ (đ)</th>
                    <th>Là khách quen</th>
                    <th>Voucher tặng khi lên hạng</th>
                    <th>Hiện trên hóa đơn và đặt bàn</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="b">Thành viên</td>
                    <td className="num">0</td>
                    <td>Không</td>
                    <td className="muted">—</td>
                    <td>
                      <span className="toggle on" />
                    </td>
                    <td />
                  </tr>
                  <tr>
                    <td className="b">Bạc</td>
                    <td className="num">
                      <input className="input sm num" defaultValue="5.000.000" />
                    </td>
                    <td>
                      <span className="tag s-brand">Có</span>
                    </td>
                    <td>
                      <div className="select sm">Tặng 1 Nem chua rán</div>
                    </td>
                    <td>
                      <span className="toggle on" />
                    </td>
                    <td>
                      <Icon name="trash-2" className="muted" />
                    </td>
                  </tr>
                  <tr className="new">
                    <td className="b">Vàng</td>
                    <td className="num">
                      <input className="input sm num" defaultValue="20.000.000" />
                    </td>
                    <td>
                      <span className="tag s-brand">Có</span>
                    </td>
                    <td>
                      <div className="select sm">Giảm 200.000 đ, hóa đơn từ 1.000.000</div>
                      <span className="sub">Bản 01: không tặng</span>
                    </td>
                    <td>
                      <span className="toggle on" />
                    </td>
                    <td>
                      <Icon name="trash-2" className="muted" />
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <p className="hint mt-3">
              Ngưỡng phải tăng dần. Khách quen là hạng Bạc trở lên; ưu đãi khách quen chỉ trao qua voucher, giảm giá
              ngoài chương trình không nhận lý do "khách quen".
            </p>
          </div>
        </div>
      </div>
    </>
  );
}
