import { useState } from "react";
import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-9.html */
export const meta = { screen: "F1.5.9", persona: "qlB", day: "Chủ nhật 15/11/2026 · Ngày kinh doanh 14/11/2026", time: "00:40" };

export default function ScreenF1_5_9() {
  const { role } = useScreen();
  const [xacNhan, setXacNhan] = useState("");
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Chốt ca › <b>CC-20261114-B</b>
          </div>
          <h1 className="mt-2">Phiếu chốt ca B · 14/11/2026</h1>
          <p className="ctx">Thu ngân Lê Thị Hoa · 48 hóa đơn đã thanh toán · quản lý ca nhận: Đỗ Minh Tuấn</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Chờ quản lý ca xác nhận</span>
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
                      <th>Chỉ tiêu</th>
                      <th className="num">Số hệ thống</th>
                      <th className="num">Thực tế</th>
                      <th className="num">Chênh lệch</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>Tiền đầu ca</td>
                      <td className="num">2.000.000</td>
                      <td />
                      <td />
                    </tr>
                    <tr>
                      <td>Tiền mặt thu theo hóa đơn</td>
                      <td className="num">17.850.000</td>
                      <td />
                      <td />
                    </tr>
                    <tr>
                      <td>Tiền mặt hoàn (HT-20261114-01)</td>
                      <td className="num">−150.000</td>
                      <td />
                      <td />
                    </tr>
                    <tr>
                      <td>Thu cọc decor bằng tiền mặt</td>
                      <td className="num">0</td>
                      <td />
                      <td />
                    </tr>
                    <tr>
                      <td>Hoàn cọc decor bằng tiền mặt</td>
                      <td className="num">0</td>
                      <td />
                      <td />
                    </tr>
                    <tr className="bad">
                      <td className="b">Tiền mặt phải có trong két</td>
                      <td className="num b">19.700.000</td>
                      <td className="num">
                        <input className="input sm num" style={{ width: "140px", marginLeft: "auto" }} defaultValue="19.680.000" />
                      </td>
                      <td className="num danger-t b">−20.000</td>
                    </tr>
                    <tr>
                      <td className="b">Chuyển khoản (gồm cọc thu, hoàn qua chuyển khoản)</td>
                      <td className="num">21.400.000</td>
                      <td className="num">
                        <input className="input sm num" style={{ width: "140px", marginLeft: "auto" }} defaultValue="21.400.000" />
                      </td>
                      <td className="num">0</td>
                    </tr>
                    <tr>
                      <td className="b">Thẻ</td>
                      <td className="num">1.900.000</td>
                      <td className="num">
                        <input className="input sm num" style={{ width: "140px", marginLeft: "auto" }} defaultValue="1.900.000" />
                      </td>
                      <td className="num">0</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <div className="field mt-4">
                <label>
                  Lý do chênh lệch <span className="req">*</span>
                </label>
                <textarea className="textarea" defaultValue="Thiếu 20.000 đ, nghi trả thừa tiền lẻ giờ cao điểm." />
              </div>
              <div className="row mt-3">
                <button className="btn btn-text btn-sm">
                  <Icon name="calculator" />
                  Đếm tiền theo mệnh giá
                </button>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-secondary">
                <Icon name="printer" />
                In phiếu
              </button>
              {xacNhan ? (
                <span className="sm muted">
                  <Icon name="check-circle-2" /> {xacNhan}
                </span>
              ) : role === "quanly" ? (
                <>
                  <button className="btn btn-text" onClick={() => setXacNhan("Đã trả lại thu ngân đếm lại.")}>Trả lại thu ngân đếm lại</button>
                  <button className="btn btn-primary" onClick={() => setXacNhan("Đã xác nhận nhận bàn giao ca B lúc 00:40.")}>
                    <Icon name="check" />
                    Xác nhận nhận bàn giao
                  </button>
                </>
              ) : (
                <span className="sm muted">
                  <Icon name="hourglass" /> Đã gửi phiếu, chờ quản lý ca Đỗ Minh Tuấn đếm lại và xác nhận.
                </span>
              )}
            </div>
          </div>
          <div className="stack-lg">
            <div className="card kpi">
              <div className="k">Chênh lệch tiền mặt</div>
              <div className="v danger-t">−20.000 đ</div>
              <div className="d muted">
                Dưới ngưỡng 50.000 đ: không báo chủ quán ngay, vẫn hiện trên báo cáo kiểm soát
              </div>
            </div>
            <div className="card">
              <div className="card-b">
                <h3>Sau khi xác nhận</h3>
                <ul className="sm mt-2" style={{ paddingLeft: "18px", lineHeight: "24px", margin: "8px 0 0" }}>
                  <li>Hóa đơn của ca B không hoàn tiền mặt được nữa.</li>
                  <li>Việc "chốt ca" của Lê Thị Hoa trên danh sách đóng quán được đánh dấu xong 00:40.</li>
                  <li>Số liệu chuyển sang chốt báo cáo ngày.</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
