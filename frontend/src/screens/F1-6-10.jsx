import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-10.html */
export const meta = { screen: "F1.6.10", time: "15:45" };

export default function ScreenF1_6_10() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Đăng ký ca › <b>Tuần 23/11 – 29/11/2026</b>
          </div>
          <h1 className="mt-2">Đăng ký ca mong muốn</h1>
          <p className="ctx">Gửi trước 24:00 thứ Năm 19/11 để quản lý ca xếp lịch tuần · còn 5 ngày</p>
        </div>
        <div className="acts">
          <span className="tag s-neutral">Chưa gửi</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="card-b">
              <div className="tbl-wrap">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Ngày</th>
                      <th className="center">Ca A · 10:00–16:00</th>
                      <th className="center">Ca B · 16:00–24:00</th>
                      <th>Ghi chú</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="b">T2 23/11</td>
                      <td className="center">
                        <span className="check" />
                      </td>
                      <td className="center">
                        <span className="check on" />
                      </td>
                      <td />
                    </tr>
                    <tr>
                      <td className="b">T3 24/11</td>
                      <td className="center">
                        <span className="check" />
                      </td>
                      <td className="center">
                        <span className="check on" />
                      </td>
                      <td />
                    </tr>
                    <tr>
                      <td className="b">T4 25/11</td>
                      <td className="center">
                        <span className="check" />
                      </td>
                      <td className="center">
                        <span className="check" />
                      </td>
                      <td className="sm">Xin nghỉ: lịch thi</td>
                    </tr>
                    <tr>
                      <td className="b">T5 26/11</td>
                      <td className="center">
                        <span className="check on" />
                      </td>
                      <td className="center">
                        <span className="check on" />
                      </td>
                      <td className="sm">Làm được cả hai, ưu tiên B</td>
                    </tr>
                    <tr>
                      <td className="b">T6 27/11</td>
                      <td className="center">
                        <span className="check" />
                      </td>
                      <td className="center">
                        <span className="check on" />
                      </td>
                      <td />
                    </tr>
                    <tr>
                      <td className="b">T7 28/11</td>
                      <td className="center">
                        <span className="check" />
                      </td>
                      <td className="center">
                        <span className="check on" />
                      </td>
                      <td />
                    </tr>
                    <tr>
                      <td className="b">CN 29/11</td>
                      <td className="center">
                        <span className="check" />
                      </td>
                      <td className="center">
                        <span className="check on" />
                      </td>
                      <td />
                    </tr>
                  </tbody>
                </table>
              </div>
              <div className="field mt-4">
                <label>
                  Ghi chú chung <span className="opt">(không bắt buộc)</span>
                </label>
                <div className="textarea">
                  <span className="ph-t">Ví dụ: muốn làm khu sân</span>
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-secondary">Lưu nháp</button>
              <button className="btn btn-primary">
                <Icon name="send" />
                Gửi đăng ký
              </button>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <h3>Tóm tắt</h3>
              <dl className="kv mt-2">
                <dt>Nhân viên</dt>
                <dd>Trần Văn Nam · phục vụ</dd>
                <dt>Số ca đăng ký</dt>
                <dd>7 ca, 6 ngày</dd>
                <dt>Ngày nghỉ</dt>
                <dd>T4 25/11</dd>
              </dl>
              <p className="hint mt-3">
                Đăng ký là mong muốn, không phải lịch chính thức. Quản lý ca xem đăng ký khi lập lịch tuần. Đăng ký ca
                không cần đang trong ca.
              </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
