import { Link } from "react-router-dom";
import { Icon, CtxLine } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-2-5.html */
export const meta = { screen: "F1.2.5", time: "20:40" };

export default function ScreenF1_2_5() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Theo dõi ra món trong ca</h1>
          <p className="ctx">
            <CtxLine extra="Tự cập nhật" />
          </p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="refresh-cw" />
            Làm mới
          </button>
        </div>
      </header>
      <div className="content stack-lg">
        <div className="grid g4">
          <div className="card kpi">
            <div className="k">Dòng quá hạn</div>
            <div className="v danger-t">2</div>
            <div className="d muted">bếp nướng 1 · bếp nóng 1</div>
          </div>
          <div className="card kpi">
            <div className="k">Dòng sắp trễ</div>
            <div className="v warning-t">3</div>
            <div className="d muted">đã dùng ≥ 80% thời gian chuẩn</div>
          </div>
          <div className="card kpi">
            <div className="k">QR chờ quá 5 phút</div>
            <div className="v">1</div>
            <div className="d muted">S06 · 7 phút</div>
          </div>
          <div className="card kpi">
            <div className="k">Món đang bị chặn</div>
            <div className="v">1</div>
            <div className="d muted">Mực nướng sa tế · từ 20:31</div>
          </div>
        </div>
        <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.6fr) minmax(0,1fr)", alignItems: "start" }}>
          <div>
            <h3>Dòng đỏ và vàng của mọi bàn</h3>
            <div className="tbl-wrap mt-2">
              <table className="tbl">
                <thead>
                  <tr>
                    <th>Bàn</th>
                    <th>Món</th>
                    <th>Trạm</th>
                    <th>Gọi</th>
                    <th>Hạn ra món</th>
                    <th>Trạng thái dòng</th>
                    <th className="num">Còn / trễ</th>
                  </tr>
                </thead>
                <tbody>
                  <tr className="bad">
                    <td className="b">S02</td>
                    <td>Mực nướng sa tế × 1</td>
                    <td>Bếp nướng</td>
                    <td>20:31</td>
                    <td>20:39</td>
                    <td>
                      <span className="tag s-info">Đang làm</span> <span className="tag s-danger">Quá hạn</span>
                    </td>
                    <td className="num danger-t b">Trễ 1 phút</td>
                  </tr>
                  <tr className="bad">
                    <td className="b">B10</td>
                    <td>Gà rang muối × 1</td>
                    <td>Bếp nóng</td>
                    <td>20:19</td>
                    <td>20:39</td>
                    <td>
                      <span className="tag s-info">Đang làm</span> <span className="tag s-danger">Quá hạn</span>
                    </td>
                    <td className="num danger-t b">Trễ 1 phút</td>
                  </tr>
                  <tr className="warn">
                    <td className="b">P02</td>
                    <td>Lẩu thái hải sản × 2</td>
                    <td>Bếp nóng</td>
                    <td>20:29</td>
                    <td>20:41</td>
                    <td>
                      <span className="tag s-info">Đang làm</span> <span className="tag s-warning">Sắp trễ</span>
                    </td>
                    <td className="num">1 phút</td>
                  </tr>
                  <tr className="warn">
                    <td className="b">S05</td>
                    <td>Ba chỉ nướng × 2</td>
                    <td>Bếp nướng</td>
                    <td>20:28</td>
                    <td>20:42</td>
                    <td>
                      <span className="tag s-neutral">Chờ làm</span> <span className="tag s-warning">Sắp trễ</span>
                    </td>
                    <td className="num">2 phút</td>
                  </tr>
                  <tr className="warn">
                    <td className="b">B15</td>
                    <td>Nem chua rán × 2</td>
                    <td>Bếp nóng</td>
                    <td>20:32</td>
                    <td>20:42</td>
                    <td>
                      <span className="tag s-info">Đang làm</span> <span className="tag s-warning">Sắp trễ</span>
                    </td>
                    <td className="num">2 phút</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          <div className="stack-lg">
            <div className="card">
              <div className="card-h">
                <h3>Dòng QR chờ xác nhận quá 5 phút</h3>
              </div>
              <div className="card-b">
                <div className="checklist">
                  <div className="ci">
                    <div className="grow">
                      <b>S06 · Bia hơi × 6, Lạc rang tỏi × 1</b>
                      <div className="cap muted">Gửi 20:33 · phục vụ sân Nguyễn Thị Mai</div>
                    </div>
                    <span className="tag s-warning">Chờ xác nhận</span>
                  </div>
                </div>
                <button className="btn btn-secondary btn-sm mt-2">
                  <Icon name="bell-ring" />
                  Nhắc phục vụ sân
                </button>
              </div>
            </div>
            <div className="card">
              <div className="card-h">
                <h3>Món đang bị chặn do hết tồn</h3>
              </div>
              <div className="card-b">
                <div className="checklist">
                  <div className="ci">
                    <div className="grow">
                      <b>Mực nướng sa tế</b>
                      <div className="cap muted">Tạm ngưng từ 20:31 · 3 lần gọi bị chặn trong ca</div>
                    </div>
                    <span className="tag s-danger">Tạm ngưng</span>
                  </div>
                </div>
                <p className="hint mt-2">
                  Báo phục vụ để nói với khách ngay khi gọi.{" "}
                  <Link to="/man-hinh/F1-3-5">Xem tình trạng bán của món</Link>.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
