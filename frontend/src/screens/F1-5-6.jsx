import { Link } from "react-router-dom";
import { useState } from "react";
import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-6.html */
export const meta = { screen: "F1.5.6", persona: "qlB", time: "21:15" };

export default function ScreenF1_5_6() {
  const { role } = useScreen();
  const [tt, setTt] = useState("cho");
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu hoàn tiền › <b>HT-20261114-01</b>
          </div>
          <h1 className="mt-2">Phiếu hoàn tiền</h1>
          <p className="ctx">
            Tham chiếu hóa đơn gốc HD-20261114-0039 (bàn S07) · hoàn trong ngày kinh doanh thì quản lý ca duyệt
          </p>
        </div>
        <div className="acts">
          {tt === "cho" && <span className="tag s-warning">Chờ duyệt</span>}
          {tt === "duyet" && <span className="tag s-success">Đã duyệt</span>}
          {tt === "tu-choi" && <span className="tag s-danger">Từ chối</span>}
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="doc-meta">
              <div>
                <div className="k">Số phiếu</div>
                <div className="v">HT-20261114-01</div>
              </div>
              <div>
                <div className="k">Hóa đơn gốc</div>
                <div className="v">
                  <Link to="/man-hinh/F1-5-5">HD-20261114-0039</Link>
                </div>
              </div>
              <div>
                <div className="k">Người lập</div>
                <div className="v">Lê Thị Hoa</div>
              </div>
              <div>
                <div className="k">Người duyệt · quản lý ca</div>
                <div className="v">Đỗ Minh Tuấn</div>
              </div>
            </div>
            <div className="card-b" style={{ paddingTop: "0" }}>
              <div className="tbl-wrap">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th style={{ width: "40px" }} />
                      <th>Món trên hóa đơn gốc</th>
                      <th className="num">SL đã tính</th>
                      <th className="num">SL hoàn</th>
                      <th>Đã phục vụ?</th>
                      <th className="num">Số tiền hoàn</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="sel">
                      <td>
                        <span className="check on" />
                      </td>
                      <td className="b">Mực nướng sa tế</td>
                      <td className="num">1</td>
                      <td className="num">
                        <span className="stepper sm">
                          <span>−</span>
                          <b>1</b>
                          <span>+</span>
                        </span>
                      </td>
                      <td>
                        <span className="tag s-neutral">Đã phục vụ</span>
                      </td>
                      <td className="num b">150.000 đ</td>
                    </tr>
                    <tr>
                      <td>
                        <span className="check" />
                      </td>
                      <td>Lẩu thái hải sản</td>
                      <td className="num">1</td>
                      <td className="num muted">0</td>
                      <td>
                        <span className="tag s-neutral">Đã phục vụ</span>
                      </td>
                      <td className="num muted">—</td>
                    </tr>
                    <tr>
                      <td>
                        <span className="check" />
                      </td>
                      <td>Ba chỉ nướng</td>
                      <td className="num">2</td>
                      <td className="num muted">0</td>
                      <td>
                        <span className="tag s-neutral">Đã phục vụ</span>
                      </td>
                      <td className="num muted">—</td>
                    </tr>
                  </tbody>
                  <tfoot>
                    <tr>
                      <td colSpan="5">Tổng hoàn</td>
                      <td className="num">150.000 đ</td>
                    </tr>
                  </tfoot>
                </table>
              </div>
              <div className="form-grid mt-4">
                <div className="field c8">
                  <label>
                    Lý do <span className="req">*</span>
                  </label>
                  <textarea className="textarea" style={{ minHeight: "44px" }} defaultValue="Khách phàn nàn đĩa mực nướng sa tế bị cháy, quản lý ca đồng ý hoàn tiền món" />
                </div>
                <div className="field c4">
                  <label>
                    Phương thức hoàn <span className="req">*</span>
                  </label>
                  <div className="seg">
                    <span className="on">Tiền mặt</span>
                    <span>Chuyển khoản</span>
                  </div>
                </div>
              </div>
              <div className="grid g2 mt-4">
                <div className="banner b-info">
                  <Icon name="package" />
                  <div className="grow">
                    Món đã phục vụ: <b>không hoàn nhập kho</b>. Món chưa phục vụ thì hoàn nhập theo định mức khi duyệt.
                  </div>
                </div>
                <div className="banner">
                  <Icon name="star" />
                  <div className="grow">Hóa đơn không gắn tài khoản khách nên không trừ điểm.</div>
                </div>
              </div>
            </div>
            <div className="card-f">
              {tt === "duyet" ? (
                <span className="sm muted">
                  <Icon name="check-circle-2" /> Đã duyệt hoàn 150.000 đ tiền mặt, trừ vào tiền mặt ca B.
                </span>
              ) : tt === "tu-choi" ? (
                <span className="sm muted">
                  <Icon name="alert-triangle" /> Đã từ chối, phiếu trả về thu ngân.
                </span>
              ) : role === "quanly" ? (
                <>
                  <button className="btn btn-danger-o" onClick={() => setTt("tu-choi")}>Từ chối</button>
                  <span className="grow" />
                  <button className="btn btn-primary" onClick={() => setTt("duyet")}>
                    <Icon name="check" />
                    Duyệt hoàn 150.000 đ
                  </button>
                </>
              ) : (
                <>
                  <span className="sm muted grow">
                    <Icon name="hourglass" />{" "}
                    {role === "chuquan"
                      ? "Hoàn trong ngày kinh doanh nên quản lý ca duyệt; chủ quán chỉ duyệt phiếu quá ngày."
                      : "Đã gửi, chờ quản lý ca duyệt. Người lập không tự duyệt."}
                  </span>
                  {role === "thungan" && <button className="btn btn-secondary">Rút lại phiếu</button>}
                </>
              )}
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <h3>Ai duyệt</h3>
              <div className="checklist mt-2 sm">
                <div className="ci">
                  <span className="grow">Trong ngày kinh doanh của hóa đơn</span>
                  <b>Quản lý ca</b>
                </div>
                <div className="ci">
                  <span className="grow">Quá ngày kinh doanh</span>
                  <b>Chủ quán</b>
                </div>
                <div className="ci">
                  <span className="grow">Hoàn tiền mặt sau khi ca đã chốt</span>
                  <b className="danger-t">Không cho</b>
                </div>
              </div>
              <p className="hint mt-3">Hoàn tiền mặt trừ vào tiền mặt của ca đang mở.</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
