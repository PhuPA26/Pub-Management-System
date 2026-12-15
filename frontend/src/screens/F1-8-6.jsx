import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-6.html */
export const meta = { screen: "F1.8.6", day: "Chủ nhật 15/11/2026", time: "10:00" };

export default function ScreenF1_8_6() {
  const { role } = useScreen();
  return (
    <>
      <header className="ph">
        <div>
          <h1>Hồ sơ khách hàng</h1>
          <p className="ctx">Chủ quán thao tác; quản lý ca chỉ xem</p>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" defaultValue="0912" />
        </div>
        <div className="chips">
          <span className="chip on">Mọi hạng</span>
          <span className="chip">Thành viên</span>
          <span className="chip">Bạc</span>
          <span className="chip">Vàng</span>
          <span className="chip">Chưa kích hoạt</span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="list-h">3 khách khớp "0912"</div>
            <div className="li on">
              <div className="t1">
                Nguyễn Quang Huy <span className="tag s-brand">Bạc</span>
              </div>
              <div className="t2">0912 345 678 · ghé 14/11</div>
            </div>
            <div className="li">
              <div className="t1">
                Phạm Thị Thu <span className="tag s-neutral">Thành viên</span>
              </div>
              <div className="t2">0912 008 315 · ghé 02/11</div>
            </div>
            <div className="li">
              <div className="t1">
                0912 771 204 <span className="tag s-warning">Chưa kích hoạt</span>
              </div>
              <div className="t2">Thu ngân tạo nhanh 13/11 · 31 điểm</div>
            </div>
          </div>
          <div className="stack-lg">
            <div className="card">
              <div className="card-h">
                <div>
                  <h2>Nguyễn Quang Huy</h2>
                  <div className="sm muted">0912 345 678 · sinh 22/03/1994 · đăng ký 15/03/2026</div>
                </div>
                <div className="row">
                  <span className="tag s-success">Đang hoạt động</span>
                  {/* Chủ quán thao tác; quản lý ca chỉ xem */}
                  {role === "chuquan" && (
                    <button className="btn btn-danger-o btn-sm">
                      <Icon name="lock" />
                      Khóa tài khoản
                    </button>
                  )}
                </div>
              </div>
              <div className="card-b grid g4">
                <div className="kpi" style={{ padding: "0" }}>
                  <div className="k">Hạng</div>
                  <div className="v">Bạc</div>
                  <div className="d muted">từ 01/11/2026</div>
                </div>
                <div className="kpi" style={{ padding: "0" }}>
                  <div className="k">Chi tiêu 12 tháng</div>
                  <div className="v">7.850.000</div>
                  <div className="d muted">Vàng từ 20.000.000</div>
                </div>
                <div className="kpi" style={{ padding: "0" }}>
                  <div className="k">Điểm</div>
                  <div className="v">270</div>
                  <div className="d muted">40 hết hạn 30/11</div>
                </div>
                <div className="kpi" style={{ padding: "0" }}>
                  <div className="k">Lần ghé · gần nhất</div>
                  <div className="v">9</div>
                  <div className="d muted">14/11/2026</div>
                </div>
              </div>
            </div>
            <div className="grid">
              <div className="card">
                <div className="card-h">
                  <h3>Sổ điểm</h3>
                </div>
                <div className="card-b">
                  <div className="tbl-wrap">
                    <table className="tbl compact">
                      <thead>
                        <tr>
                          <th>Ngày</th>
                          <th>Nội dung</th>
                          <th className="num">Điểm</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr>
                          <td>14/11</td>
                          <td>HD-20261114-0012</td>
                          <td className="num success-t">+64</td>
                        </tr>
                        <tr>
                          <td>10/11</td>
                          <td>Đổi voucher 50.000 đ</td>
                          <td className="num danger-t">−100</td>
                        </tr>
                        <tr>
                          <td>07/11</td>
                          <td>HD-20261107-0031</td>
                          <td className="num success-t">+103</td>
                        </tr>
                        <tr>
                          <td>24/10</td>
                          <td>HD-20261024-0018</td>
                          <td className="num success-t">+163</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
              <div className="card">
                <div className="card-h">
                  <h3>Voucher</h3>
                </div>
                <div className="card-b">
                  <div className="tbl-wrap">
                    <table className="tbl compact">
                      <thead>
                        <tr>
                          <th style={{ minWidth: "170px" }}>Voucher</th>
                          <th>Nguồn</th>
                          <th>Hạn</th>
                          <th>Trạng thái</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr>
                          <td>Giảm 50.000 đ</td>
                          <td>Đổi điểm</td>
                          <td>10/12</td>
                          <td>
                            <span className="tag s-success">Còn hiệu lực</span>
                          </td>
                        </tr>
                        <tr>
                          <td>Giảm 10% tối đa 100.000</td>
                          <td>Đợt phát</td>
                          <td>30/11</td>
                          <td>
                            <span className="tag s-success">Còn hiệu lực</span>
                          </td>
                        </tr>
                        <tr>
                          <td>Tặng 1 Nem chua rán</td>
                          <td>Lên hạng</td>
                          <td>31/12</td>
                          <td>
                            <span className="tag s-success">Còn hiệu lực</span>
                          </td>
                        </tr>
                        <tr className="off">
                          <td>Giảm 50.000 đ</td>
                          <td>Đổi điểm</td>
                          <td>—</td>
                          <td>
                            <span className="tag s-neutral">Đã dùng 24/10</span>
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            </div>
            <p className="hint">
              Khóa tài khoản vi phạm cần nhập lý do; tài khoản bị khóa không tích, không dùng điểm và voucher.
            </p>
          </div>
        </div>
      </div>
    </>
  );
}
