import { Icon, CtxLine } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-3.html */
export const meta = { screen: "F1.1.3", time: "19:40" };

export default function ScreenF1_1_3() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Chuyển và gộp bàn</h1>
          <p className="ctx">
            <CtxLine extra="Bạn được chuyển, gộp bàn thường tầng 1 và sân" />
          </p>
        </div>
      </header>
      <div className="content">
        <div className="row between">
          <div className="seg">
            <span>Chuyển bàn</span>
            <span className="on">Gộp bàn</span>
          </div>
          <span className="hint">
            Chuyển: bàn đích phải <b>Trống</b>. Gộp: bàn đích đang phục vụ. Chuyển giữa bàn thường và phòng VIP chỉ quản
            lý ca làm.
          </span>
        </div>
        <div className="grid mt-4" style={{ gridTemplateColumns: "1fr 80px 1fr", alignItems: "start" }}>
          <div className="card">
            <div className="card-h">
              <h3>Bàn nguồn</h3>
              <span className="tag s-brand">Đang phục vụ</span>
            </div>
            <div className="card-b">
              <div className="row">
                <span style={{ fontSize: "36px", fontWeight: "800", color: "var(--brand-700)" }}>B07</span>
                <span className="muted sm">
                  4 chỗ · 3 khách · vào 19:02
                  <br />
                  Order OD-20261114-044 · 4 dòng · tạm tính 412.000 đ
                </span>
              </div>
              <div className="tbl-wrap mt-3">
                <table className="tbl compact">
                  <tbody>
                    <tr>
                      <td>Bia Hà Nội chai</td>
                      <td className="num">8</td>
                      <td>
                        <span className="tag s-neutral">Đã phục vụ</span>
                      </td>
                    </tr>
                    <tr>
                      <td>Nem chua rán</td>
                      <td className="num">1</td>
                      <td>
                        <span className="tag s-neutral">Đã phục vụ</span>
                      </td>
                    </tr>
                    <tr>
                      <td>Ba chỉ nướng</td>
                      <td className="num">1</td>
                      <td>
                        <span className="tag s-info">Đang làm</span>
                      </td>
                    </tr>
                    <tr>
                      <td>Lạc rang tỏi</td>
                      <td className="num">1</td>
                      <td>
                        <span className="tag s-neutral">Chờ làm</span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
          <div style={{ display: "grid", placeItems: "center", height: "240px" }}>
            <span className="btn-icon" style={{ width: "56px", height: "56px" }}>
              <Icon name="arrow-right" />
            </span>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Bàn đích</h3>
              <span className="muted sm">Chọn một bàn đang phục vụ</span>
            </div>
            <div className="card-b">
              <div className="tables">
                <div className="tcard t-serving sel">
                  <div className="code">B08</div>
                  <div className="seat">4 chỗ · 2 khách</div>
                  <span className="tag s-brand">Đang phục vụ</span>
                  <div className="meta muted">Cùng nhóm bạn</div>
                </div>
                <div className="tcard t-serving">
                  <div className="code">B06</div>
                  <div className="seat">6 chỗ · 5 khách</div>
                  <span className="tag s-brand">Đang phục vụ</span>
                </div>
                <div className="tcard t-pay dim">
                  <div className="code">B04</div>
                  <div className="seat">6 chỗ</div>
                  <span className="tag s-warning">Chờ thanh toán</span>
                </div>
                <div className="tcard t-serving dim">
                  <div className="code">P02</div>
                  <div className="seat">12 chỗ · phòng VIP</div>
                  <span className="tag s-brand">Đang phục vụ</span>
                  <div className="meta muted">Chỉ quản lý ca</div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div className="card mt-4">
          <div className="card-b">
            <h3>Sau khi gộp B07 vào B08</h3>
            <ul className="sm mt-2" style={{ margin: "8px 0 0", paddingLeft: "20px", lineHeight: "26px" }}>
              <li>
                4 dòng order của B07 chuyển sang order OD-20261114-041 của B08; số bàn trên phiếu bếp và bar đổi thành{" "}
                <b>B08</b>.
              </li>
              <li>
                B07 chuyển <span className="tag s-neutral">Chờ dọn</span>, B08 có 5 khách.
              </li>
            </ul>
            <div className="banner b-warning mt-3">
              <Icon name="alert-triangle" />
              <div className="grow">
                <b>B08 có 4 chỗ, sau khi gộp là 5 khách.</b> Kê thêm ghế hoặc gộp sang bàn đủ chỗ. Gộp vẫn được vì khách đã ngồi.
              </div>
            </div>
            <ul className="sm mt-2" style={{ margin: "8px 0 0", paddingLeft: "20px", lineHeight: "26px" }}>
              <li>Hóa đơn tạm đã in của B08 (nếu có) bị hủy, thu ngân in lại khi khách thanh toán.</li>
            </ul>
          </div>
          <div className="card-f">
            <button className="btn btn-text">Hủy</button>
            <button className="btn btn-primary">
              <Icon name="git-merge" />
              Gộp B07 vào B08
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
