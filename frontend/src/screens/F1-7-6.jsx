import { Link } from "react-router-dom";
import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-7-6.html */
export const meta = { screen: "F1.7.6", day: "Chủ nhật 15/11/2026 · Ngày kinh doanh 14/11/2026", time: "00:53" };

export default function ScreenF1_7_6() {
  const { role } = useScreen();
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Báo cáo ngày › <b>BC-01 · 14/11/2026</b>
          </div>
          <h1 className="mt-2">Chốt báo cáo ngày</h1>
          <p className="ctx">Ngày kinh doanh 06:00 14/11 – 05:59 15/11 · lập tự động sau khi ca B chốt tiền</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Chưa chốt</span>
          <button className="btn btn-secondary">
            <Icon name="file-down" />
            Xuất PDF
          </button>
          <button className="btn btn-secondary">
            <Icon name="file-spreadsheet" />
            Xuất Excel
          </button>
          {/* Quản lý ca chốt; chủ quán chỉ xem (BFD F1.7.6) */}
          {role === "quanly" ? (
            <button className="btn btn-primary">
              <Icon name="lock" />
              Chốt và khóa
            </button>
          ) : (
            <span className="sm muted">Quản lý ca B chốt báo cáo; chủ quán xem</span>
          )}
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="stack-lg">
            <div className="grid g4">
              <div className="card kpi">
                <div className="k">Doanh thu thuần</div>
                <div className="v">48.650.000</div>
              </div>
              <div className="card kpi">
                <div className="k">Hóa đơn · khách</div>
                <div className="v">62 · 218</div>
              </div>
              <div className="card kpi">
                <div className="k">Chênh lệch chốt ca</div>
                <div className="v danger-t">−20.000</div>
                <div className="d muted">Ca B</div>
              </div>
              <div className="card kpi">
                <div className="k">Món trễ hạn</div>
                <div className="v">26</div>
              </div>
            </div>
            <div className="card">
              <div className="card-h">
                <h3>1. Doanh thu</h3>
                <Link className="btn btn-text btn-sm" to="/man-hinh/F1-7-1">
                  Chi tiết
                </Link>
              </div>
              <div className="card-b">
                <div className="grid g4 sm">
                  <div>
                    <div className="muted">Tiền mặt</div>
                    <div className="b">19.200.000</div>
                  </div>
                  <div>
                    <div className="muted">Chuyển khoản</div>
                    <div className="b">26.950.000</div>
                  </div>
                  <div>
                    <div className="muted">Thẻ</div>
                    <div className="b">2.500.000</div>
                  </div>
                  <div>
                    <div className="muted">Ca A · Ca B</div>
                    <div className="b">7.650.000 · 41.000.000</div>
                  </div>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="card-h">
                <h3>2–5. Món bán chạy, tồn kho, ra món, thất thoát</h3>
              </div>
              <div className="card-b">
                <div className="list">
                  <Link
                    className="li"
                    to="/man-hinh/F1-7-2"
                    style={{ display: "block", textDecoration: "none", color: "inherit" }}
                  >
                    <div className="t1">
                      Món bán chạy <span className="muted sm">Nem chua rán 38 đĩa · Bia hơi 240 cốc</span>
                    </div>
                  </Link>{" "}
                  <Link
                    className="li"
                    to="/man-hinh/F1-7-3"
                    style={{ display: "block", textDecoration: "none", color: "inherit" }}
                  >
                    <div className="t1">
                      Tồn kho <span className="muted sm">Bia Hà Nội 172 chai · tôm sú chờ duyệt −0,6 kg</span>
                    </div>
                  </Link>{" "}
                  <Link
                    className="li"
                    to="/man-hinh/F1-7-5"
                    style={{ display: "block", textDecoration: "none", color: "inherit" }}
                  >
                    <div className="t1">
                      Thời gian ra món <span className="muted sm">Bếp 17 trễ · Mực bị chặn 9 lần từ 20:31</span>
                    </div>
                  </Link>{" "}
                  <Link
                    className="li"
                    to="/man-hinh/F1-7-4"
                    style={{ display: "block", textDecoration: "none", color: "inherit" }}
                  >
                    <div className="t1">
                      Kiểm soát thất thoát <span className="muted sm">Hủy món 410.000 · hoàn 150.000</span>
                    </div>
                  </Link>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="card-h">
                <h3>Ghi chú của quản lý ca</h3>
              </div>
              <div className="card-b">
                <textarea className="textarea" style={{ minHeight: "110px" }} defaultValue="Mực nướng hết tồn lúc 20:31, có 9 lần khách gọi bị chặn, đề nghị tăng lượng nhập mực thứ Bảy lên 3,5 kg. Gà rang muối trễ nhiều trong giờ cao điểm, đề nghị bếp trưởng xếp thêm 1 phụ bếp ca B cuối tuần. Chênh lệch tôm sú cần bếp trưởng rà lại định mức lẩu thái. Thịt ba chỉ thừa 0,4 kg, đề nghị giảm lượng nhập thứ Bảy xuống 4,7 kg." />
              </div>
            </div>
          </div>
          <div className="stack-lg">
            <div className="card">
              <div className="card-h">
                <h3>Việc còn mở trước khi chốt</h3>
              </div>
              <div className="card-b">
                <div className="checklist">
                  <div className="ci">
                    <Icon name="check-circle-2" className="success-t" />
                    <span className="grow">Ca A và ca B đã chốt tiền</span>
                  </div>
                  <div className="ci">
                    <Icon name="check-circle-2" className="success-t" />
                    <span className="grow">Không còn hóa đơn mở</span>
                  </div>
                  <div className="ci">
                    <Icon name="check-circle-2" className="success-t" />
                    <span className="grow">Phiếu hủy hàng tươi cuối ngày đã lập (HC-20261114-01)</span>
                  </div>
                  <div className="ci">
                    <Icon name="check-circle-2" className="success-t" />
                    <span className="grow">Bàn đều đã dọn, không còn order</span>
                  </div>
                  <div className="ci">
                    <Icon name="alert-triangle" className="warning-t" />
                    <span className="grow">
                      Chênh lệch tôm sú −0,6 kg chờ chủ quán duyệt{" "}
                      <span className="cap muted">· không chặn chốt, hiện riêng</span>
                    </span>
                  </div>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="card-b">
                <h3>Khi bấm chốt</h3>
                <ul className="sm" style={{ paddingLeft: "18px", margin: "8px 0 0" }}>
                  <li>Khóa số liệu ngày 14/11; sửa sau đó phải mở lại và ghi lý do.</li>
                  <li>Khóa quyền tạm của danh sách đóng quán.</li>
                  <li>Lập lại danh sách Bán chạy hiển thị.</li>
                </ul>
                <p className="hint mt-3">Chỉ quản lý ca B chốt; chủ quán xem.</p>
              </div>
            </div>
            <div className="card">
              <div className="card-h">
                <h3>Lịch sử</h3>
              </div>
              <div className="card-b">
                <div className="history">
                  <div className="ev">
                    <div className="t">00:46</div>
                    Ca B chốt tiền, báo cáo được lập
                  </div>
                  <div className="ev">
                    <div className="t">00:51</div>
                    Đỗ Minh Tuấn thêm ghi chú
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
