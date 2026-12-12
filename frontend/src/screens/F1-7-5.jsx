import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-7-5.html */
export const meta = { screen: "F1.7.5", day: "Chủ nhật 15/11/2026", time: "09:30" };

export default function ScreenF1_7_5() {
  /* Thủ kho chỉ xem phần món bị chặn do hết tồn (BFD F1.7.5) */
  const laKho = useScreen().role === "kho";
  return (
    <>
      <header className="ph">
        <div>
          <h1>Thời gian ra món và món bị chặn</h1>
          <p className="ctx">Thời gian tính từ lúc gửi (hoặc phục vụ xác nhận dòng QR) đến lúc báo xong</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="file-spreadsheet" />
            Xuất Excel
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="select">Ngày 14/11/2026</div>
        <div className="chips">
          <span className="chip on">Tất cả trạm</span>
          <span className="chip">Bếp</span>
          <span className="chip">Bếp nướng</span>
          <span className="chip">Bar</span>
        </div>
        <div className="select">Khung giờ: cả ngày</div>
      </div>
      <div className="content stack-lg">
        {!laKho && (<>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Nơi làm</th>
                <th className="num">Số món</th>
                <th className="num">Thời gian trung bình</th>
                <th className="num">Trễ hạn</th>
                <th className="num">Tỷ lệ trễ</th>
                <th>Trễ nhiều nhất</th>
              </tr>
            </thead>
            <tbody>
              <tr className="warn">
                <td className="b">Bếp</td>
                <td className="num">214</td>
                <td className="num">11 phút 40 giây</td>
                <td className="num b">17</td>
                <td className="num">7,9%</td>
                <td>Gà rang muối, 19:30–20:30 (6 lần)</td>
              </tr>
              <tr>
                <td className="b">Bếp nướng</td>
                <td className="num">86</td>
                <td className="num">13 phút 05 giây</td>
                <td className="num b">5</td>
                <td className="num">5,8%</td>
                <td>Mực nướng sa tế</td>
              </tr>
              <tr>
                <td className="b">Bar</td>
                <td className="num">512</td>
                <td className="num">2 phút 10 giây</td>
                <td className="num b">4</td>
                <td className="num">0,8%</td>
                <td className="muted">—</td>
              </tr>
            </tbody>
            <tfoot>
              <tr>
                <td>Cả quán</td>
                <td className="num">812</td>
                <td className="num" />
                <td className="num">26</td>
                <td className="num">3,2%</td>
                <td />
              </tr>
            </tfoot>
          </table>
        </div>
        </>)}
        <div className={laKho ? undefined : "grid g2"}>
          {!laKho && (<div className="card">
            <div className="card-h">
              <h3>Dòng trễ hạn theo khung giờ · Bếp</h3>
            </div>
            <div className="card-b">
              <div className="bars" style={{ height: "140px" }}>
                <div className="b" style={{ height: "6%" }} />
                <div className="b" style={{ height: "12%" }} />
                <div className="b" style={{ height: "30%" }} />
                <div className="b hi" style={{ height: "100%" }} />
                <div className="b" style={{ height: "42%" }} />
                <div className="b" style={{ height: "18%" }} />
              </div>
              <div className="bars-x">
                <span>16–18</span>
                <span>18–19</span>
                <span>19–19:30</span>
                <span>19:30–20:30</span>
                <span>20:30–22</span>
                <span>22–24</span>
              </div>
              <p className="hint mt-3">Mốc vàng ở 80% thời gian chế biến chuẩn, đỏ khi quá hạn ra món.</p>
            </div>
          </div>)}
          <div className="card">
            <div className="card-h">
              <h3>Món bị chặn do hết tồn</h3>
              {!laKho && <span className="tag s-neutral">Thủ kho xem được phần này</span>}
            </div>
            <div className="card-b">
              <div className="tbl-wrap">
                <table className="tbl compact">
                  <thead>
                    <tr>
                      <th>Món</th>
                      <th className="num">Lần gọi bị chặn</th>
                      <th>Từ lúc</th>
                      <th>Nguyên liệu thiếu</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="bad">
                      <td className="b">Mực nướng sa tế</td>
                      <td className="num b">9</td>
                      <td>20:31</td>
                      <td>Mực ống tươi</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <p className="hint mt-3">Gồm cả lượt gọi trên app phục vụ và qua QR.</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
