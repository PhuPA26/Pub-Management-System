import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-0-3.html */
export const meta = { screen: "F1.0.3", time: "10:30" };

export default function ScreenF1_0_3() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Khu vực và bàn</h1>
          <p className="ctx">3 khu vực · 30 bàn · mỗi bàn có một mã QR cố định cho khách gọi món</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="printer" />
            In mã QR khu đang chọn
          </button>
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm khu vực
          </button>
        </div>
      </header>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="list-h">Khu vực</div>
            <div className="li on">
              <div className="t1">
                Tầng 1 trong nhà <span className="muted sm">16 bàn</span>
              </div>
              <div className="t2">B01–B16 · 4–6 chỗ · có điều hòa</div>
            </div>
            <div className="li">
              <div className="t1">
                Sân trước <span className="muted sm">10 bàn</span>
              </div>
              <div className="t2">S01–S10 · 4–8 chỗ · chỉ mở khi không mưa</div>
            </div>
            <div className="li">
              <div className="t1">
                Tầng 2 phòng riêng <span className="muted sm">4 phòng</span>
              </div>
              <div className="t2">P01–P04 · 10–12 chỗ · phòng VIP, có phụ thu</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h2>Tầng 1 trong nhà</h2>
              <div className="row">
                <span className="lbl sm">Đang dùng</span>
                <span className="toggle on" />
              </div>
            </div>
            <div className="card-b">
              <div className="form-grid">
                <div className="field c4">
                  <label>
                    Tên khu vực <span className="req">*</span>
                  </label>
                  <div className="input">Tầng 1 trong nhà</div>
                </div>
                <div className="field c3">
                  <label>
                    Tiền tố mã bàn <span className="req">*</span>
                  </label>
                  <div className="input">B</div>
                </div>
                <div className="field c5">
                  <label>Loại khu</label>
                  <div className="seg">
                    <span className="on">Bàn thường</span>
                    <span>Phòng VIP</span>
                  </div>
                  <span className="hint">Phòng VIP chỉ quản lý ca xếp.</span>
                </div>
              </div>
              <div className="row between mt-6">
                <div className="fs" style={{ margin: "0" }}>
                  <div className="fs-t">Các bàn trong khu</div>
                </div>
                <button className="btn btn-secondary btn-sm">
                  <Icon name="plus" />
                  Thêm bàn
                </button>
              </div>
              <div className="tbl-wrap mt-3">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Mã bàn</th>
                      <th className="num">Số chỗ tiêu chuẩn</th>
                      <th>Bàn liền kề ghép được</th>
                      <th>Mã QR gọi món</th>
                      <th>Trạng thái</th>
                      <th />
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="b">B04</td>
                      <td className="num">6</td>
                      <td>B05</td>
                      <td className="sm">QR-B04-7K2F</td>
                      <td>
                        <span className="tag s-success">Đang dùng</span>
                      </td>
                      <td className="num dots">⋯</td>
                    </tr>
                    <tr className="sel">
                      <td className="b">B05</td>
                      <td className="num">
                        <div className="input sm num" style={{ width: "70px", marginLeft: "auto" }}>
                          6
                        </div>
                      </td>
                      <td>
                        <div className="chips">
                          <span className="chip on">B04 ✕</span>
                          <span className="chip on">B06 ✕</span>
                          <span className="chip">+ Thêm</span>
                        </div>
                      </td>
                      <td>
                        QR-B05-9M3A{" "}
                        <button className="btn btn-text btn-sm">
                          <Icon name="printer" />
                          In
                        </button>
                      </td>
                      <td>
                        <span className="tag s-success">Đang dùng</span>
                      </td>
                      <td className="num dots">⋯</td>
                    </tr>
                    <tr>
                      <td className="b">B06</td>
                      <td className="num">6</td>
                      <td>B05</td>
                      <td className="sm">QR-B06-2P8C</td>
                      <td>
                        <span className="tag s-success">Đang dùng</span>
                      </td>
                      <td className="num dots">⋯</td>
                    </tr>
                    <tr>
                      <td className="b">B07</td>
                      <td className="num">4</td>
                      <td>B08</td>
                      <td className="sm">QR-B07-5T1Q</td>
                      <td>
                        <span className="tag s-success">Đang dùng</span>
                      </td>
                      <td className="num dots">⋯</td>
                    </tr>
                    <tr>
                      <td className="b">B08</td>
                      <td className="num">4</td>
                      <td>B07</td>
                      <td className="sm">QR-B08-8W4N</td>
                      <td>
                        <span className="tag s-success">Đang dùng</span>
                      </td>
                      <td className="num dots">⋯</td>
                    </tr>
                  </tbody>
                </table>
                <div className="pager">
                  <span>5 / 16 bàn</span>
                  <span>Xem thêm</span>
                </div>
              </div>
              <div className="banner mt-4">
                <Icon name="qr-code" />
                <div className="grow">
                  Mã QR của bàn cố định, in một lần để dán tại bàn. Chỉ tạo lại khi mã bị lộ; mã cũ hết hiệu lực ngay.
                </div>
                <button className="btn btn-secondary btn-sm">Tạo lại mã B05</button>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Hủy thay đổi</button>
              <button className="btn btn-primary">Lưu khu vực</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
