import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Icon } from "../shell";
import "./F1-6-8.css";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-8.html */
export const meta = { screen: "F1.6.8", time: "15:40" };

export default function ScreenF1_6_8() {
  const { hash } = useLocation();
  const [tab, setTab] = useState("lich");
  /* Mở thẳng tab bằng #lich hoặc #cong */
  useEffect(() => { if (hash === "#lich" || hash === "#cong") setTab(hash.slice(1)); }, [hash]);
  const tabProps = (p) => ({ className: "tab" + (tab === p ? " on" : ""), onClick: () => setTab(p) });
  return (
    <>
      <header className="ph">
        <div className="me-hero">
          <span className="avatar">TN</span>
          <div>
            <h1>Trần Văn Nam</h1>
            <p className="ctx">NV-011 · Phục vụ chính thức · khu Tầng 1 · vào làm 15/06/2024</p>
          </div>
        </div>
        <div className="acts">
          <Link className="btn btn-secondary" to="/man-hinh/F1-6-5#lap">
            <Icon name="arrow-left-right" />
            Xin đổi ca
          </Link>
          <Link className="btn btn-primary" to="/man-hinh/F1-6-10">
            <Icon name="calendar-plus" />
            Đăng ký ca tuần sau
          </Link>
        </div>
      </header>
      <div className="content stack-lg">
        <div className="grid g4">
          <div className="card kpi next-shift">
            <div className="k">Ca tiếp theo</div>
            <div className="v">16:00 hôm nay</div>
            <div className="d">Ca B · Tầng 1 · bắt đầu sau 20 phút</div>
          </div>
          <div className="card kpi">
            <div className="k">Giờ công tháng 11</div>
            <div className="v">86 giờ 30</div>
            <div className="d muted">11 ca, tính đến 13/11</div>
          </div>
          <div className="card kpi">
            <div className="k">Lỗi tháng này</div>
            <div className="v warning-t">2</div>
            <div className="d muted">1 đi muộn · 1 hủy món</div>
          </div>
          <div className="card kpi">
            <div className="k">Ca tuần này</div>
            <div className="v">6 ca</div>
            <div className="d muted">Nghỉ thứ Tư 11/11</div>
          </div>
        </div>
        <div className="card">
          <div className="card-h" style={{ paddingBottom: "0" }}>
            <div className="tabs" id="tabs" style={{ border: "0", width: "100%" }}>
              <span {...tabProps("lich")}>
                Lịch làm
              </span>
              <span {...tabProps("cong")}>
                Công và lỗi
              </span>
            </div>
          </div>
          <div className="card-b">
            <section className={"pane" + (tab === "lich" ? " on" : "")} id="p-lich">
              <div className="row between">
                <h3>Tuần 09/11 – 15/11/2026</h3>
                <div className="seg">
                  <span>‹</span>
                  <span className="on">Tuần này</span>
                  <span>Tuần sau ›</span>
                </div>
              </div>
              <div className="cal mt-3" style={{ gridTemplateColumns: "repeat(7,1fr)" }}>
                <div className="ch">T2 09/11</div>
                <div className="ch">T3 10/11</div>
                <div className="ch">T4 11/11</div>
                <div className="ch">T5 12/11</div>
                <div className="ch">T6 13/11</div>
                <div className="ch" style={{ background: "var(--accent-100)" }}>
                  T7 14/11 · hôm nay
                </div>
                <div className="ch">CN 15/11</div>
                <div>
                  <span className="cell-pill">Ca B · Tầng 1</span>
                  <span className="cap muted">16:00–24:00</span>
                </div>
                <div>
                  <span className="cell-pill">Ca B · Tầng 1</span>
                  <span className="cap muted">16:00–24:00</span>
                </div>
                <div>
                  <span className="cell-pill off">Nghỉ</span>
                </div>
                <div>
                  <span className="cell-pill">Ca B · Tầng 1</span>
                  <span className="cap muted">16:00–24:00</span>
                </div>
                <div>
                  <span className="cell-pill">Ca B · Tầng 1</span>
                  <span className="cap muted">16:00–24:00</span>
                </div>
                <div style={{ background: "var(--accent-100)" }}>
                  <span className="cell-pill">Ca B · Tầng 1</span>
                  <span className="cap b">Bắt đầu sau 20 phút</span>
                </div>
                <div>
                  <span className="cell-pill">Ca B · Tầng 1</span>
                  <span className="cap muted">16:00–24:00</span>
                </div>
              </div>
              <p className="hint mt-3">
                Chỉ hiện lịch đã được chủ quán công bố. Muốn đổi ca, gửi phiếu xin đổi ca để quản lý ca duyệt.
              </p>
            </section>
            <section className={"pane" + (tab === "cong" ? " on" : "")} id="p-cong">
              <h3>Lỗi đang ghi nhận trong tháng 11</h3>
              <div className="tbl-wrap mt-3">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Ngày</th>
                      <th>Lỗi</th>
                      <th>Chi tiết</th>
                      <th>Ảnh hưởng</th>
                      <th>Người ghi nhận</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="warn">
                      <td>10/11</td>
                      <td>
                        <span className="tag s-warning">Đi muộn</span>
                      </td>
                      <td>Chấm vào 16:05, ca bắt đầu 16:00</td>
                      <td>Trừ 5 phút công</td>
                      <td className="sm">Hệ thống chấm công</td>
                    </tr>
                    <tr>
                      <td>06/11</td>
                      <td>
                        <span className="tag s-danger">Hủy món sau chế biến</span>
                      </td>
                      <td>Gọi trùng 1 Ngô chiên bơ bàn B07</td>
                      <td>Ghi nhận, không trừ công</td>
                      <td className="sm">Đỗ Minh Tuấn duyệt</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <h3 className="mt-6">Chấm công gần đây</h3>
              <div className="tbl-wrap mt-3">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Ngày</th>
                      <th>Ca</th>
                      <th>Vào</th>
                      <th>Ra</th>
                      <th className="num">Giờ công</th>
                      <th>Ghi chú</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>13/11</td>
                      <td>B · Tầng 1</td>
                      <td>15:57</td>
                      <td>00:03</td>
                      <td className="num">8 giờ 00</td>
                      <td />
                    </tr>
                    <tr>
                      <td>12/11</td>
                      <td>B · Tầng 1</td>
                      <td>16:00</td>
                      <td>23:58</td>
                      <td className="num">7 giờ 58</td>
                      <td />
                    </tr>
                    <tr className="warn">
                      <td>10/11</td>
                      <td>B · Tầng 1</td>
                      <td>16:05</td>
                      <td>00:01</td>
                      <td className="num">7 giờ 55</td>
                      <td>
                        <span className="tag s-warning">Đi muộn 5 phút</span>
                      </td>
                    </tr>
                    <tr>
                      <td>09/11</td>
                      <td>B · Tầng 1</td>
                      <td>15:58</td>
                      <td>00:00</td>
                      <td className="num">8 giờ 00</td>
                      <td />
                    </tr>
                  </tbody>
                </table>
              </div>
              <p className="hint mt-3">Thấy sai giờ chấm hoặc quên chấm? Báo quản lý ca để bổ sung kèm lý do.</p>
            </section>
          </div>
        </div>
      </div>
    </>
  );
}
