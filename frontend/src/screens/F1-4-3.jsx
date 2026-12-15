import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-3.html */
export const meta = { screen: "F1.4.3", day: "Chủ nhật 15/11/2026", time: "09:30" };

export default function ScreenF1_4_3() {
  const { role } = useScreen();
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Đề nghị nhập hàng › <b>DN-20261115-02</b>
          </div>
          <h1 className="mt-2">Phiếu đề nghị nhập hàng</h1>
          <p className="ctx">Căn cứ để thủ kho đặt hàng nhà cung cấp; không làm thay đổi tồn</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Chờ thủ kho</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="doc-meta">
              <div>
                <div className="k">Số phiếu</div>
                <div className="v">DN-20261115-02</div>
              </div>
              <div>
                <div className="k">Người đề nghị</div>
                <div className="v">Hoàng Văn Bình (bếp trưởng)</div>
              </div>
              <div>
                <div className="k">Lập lúc</div>
                <div className="v">15/11/2026 09:10</div>
              </div>
              <div className="field">
                <label>
                  Ngày cần hàng <span className="req">*</span>
                </label>
                <input className="input" defaultValue="21/11/2026 (thứ Bảy)" />
              </div>
            </div>
            <div className="card-b" style={{ paddingTop: "0" }}>
              <div className="tbl-wrap">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Nguyên liệu</th>
                      <th>Loại</th>
                      <th className="num">Tồn khả dụng hiện tại</th>
                      <th className="num">Lượng cần</th>
                      <th>Ghi chú</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="b">Mực ống tươi</td>
                      <td>Tươi</td>
                      <td className="num muted">—</td>
                      <td className="num edit">3,5 kg</td>
                      <td className="sm">Thứ Bảy 14/11 hết lúc 20:31, 9 lần gọi bị chặn</td>
                    </tr>
                    <tr>
                      <td className="b">Thịt ba chỉ</td>
                      <td>Tươi</td>
                      <td className="num muted">—</td>
                      <td className="num edit">4,7 kg</td>
                      <td className="sm">14/11 thừa 0,4 kg phải hủy</td>
                    </tr>
                    <tr>
                      <td className="b">Tôm sú đông lạnh</td>
                      <td>Có HSD</td>
                      <td className="num">1,4 kg</td>
                      <td className="num edit">3,0 kg</td>
                      <td className="sm" />
                    </tr>
                    <tr className="new">
                      <td>
                        <div className="select sm">
                          <span className="ph-t">Chọn nguyên liệu</span>
                        </div>
                      </td>
                      <td />
                      <td />
                      <td className="num">
                        <input className="input sm num" defaultValue="0" />
                      </td>
                      <td />
                    </tr>
                  </tbody>
                </table>
              </div>
              <div className="field mt-4">
                <label>Ghi chú chung</label>
                <textarea className="textarea" defaultValue="Theo ghi chú báo cáo ngày 14/11 của quản lý ca." />
              </div>
            </div>
            <div className="card-f">
              {role === "kho" ? (
                <>
                  <button className="btn btn-text">Hủy đề nghị</button>
                  <button className="btn btn-primary">
                    <Icon name="package-plus" />
                    Lập phiếu nhập từ đề nghị
                  </button>
                </>
              ) : (
                <>
                  <span className="sm muted grow">
                    <Icon name="hourglass" /> Đã gửi thủ kho. Thủ kho đặt hàng và lập phiếu nhập.
                  </span>
                  <button className="btn btn-secondary">Rút lại đề nghị</button>
                </>
              )}
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Các đề nghị gần đây</h3>
            </div>
            <div className="card-b">
              <div className="checklist sm">
                <div className="ci">
                  <span className="grow">
                    <b>DN-20261115-02</b>
                    <br />
                    <span className="muted">Bếp trưởng · cần 21/11</span>
                  </span>
                  <span className="tag s-warning">Chờ thủ kho</span>
                </div>
                <div className="ci">
                  <span className="grow">
                    <b>DN-20261115-01</b>
                    <br />
                    <span className="muted">Ngô Thị Lan (bar) · cần 17/11</span>
                  </span>
                  <span className="tag s-info">Đã đặt hàng</span>
                </div>
                <div className="ci">
                  <span className="grow">
                    <b>DN-20261113-01</b>
                    <br />
                    <span className="muted">Bếp trưởng · cần 14/11</span>
                  </span>
                  <span className="tag s-success">Đã nhập</span>
                </div>
              </div>
              <p className="hint mt-2">Bếp, bar lập đề nghị; thủ kho xử lý.</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
