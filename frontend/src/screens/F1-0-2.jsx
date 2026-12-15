import { useState } from "react";
import { Icon } from "../shell";
import "./F1-0-2.css";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-0-2.html */
export const meta = { screen: "F1.0.2", time: "10:20" };

export default function ScreenF1_0_2() {
  const [tab, setTab] = useState("ca-nhan");
  const tabProps = (p) => ({ className: "tab" + (tab === p ? " on" : ""), onClick: () => setTab(p) });
  return (
    <>
      <header className="ph">
        <div>
          <h1>Tài khoản và phân quyền</h1>
          <p className="ctx">23 tài khoản cá nhân · 5 tài khoản máy của quán</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="user-plus" />
            Tạo tài khoản cá nhân
          </button>
          <button className="btn btn-secondary">
            <Icon name="monitor-smartphone" />
            Thêm máy
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="tabs" id="tabs" style={{ border: "0" }}>
          <span {...tabProps("ca-nhan")}>
            Tài khoản cá nhân <span className="n">23</span>
          </span>
          <span {...tabProps("may")}>
            Máy của quán <span className="n">5</span>
          </span>
        </div>
      </div>
      <div className="content">
        <section className={"pane" + (tab === "may" ? " on" : "")} id="p-may">
          <div className="split">
            <div className="list">
              <div className="list-h">Máy đặt tại quán</div>
              <div className="li on">
                <div className="t1">
                  <span>
                    <Icon name="monitor" className="ic-sm" /> Máy thu ngân
                  </span>
                  <span className="tag s-success">Đang mở</span>
                </div>
                <div className="t2">may.thungan · 2 máy tại quầy · trực: Lê Thị Hoa</div>
              </div>
              <div className="li">
                <div className="t1">
                  <span>
                    <Icon name="tablet-smartphone" className="ic-sm" /> Máy phục vụ
                  </span>
                  <span className="tag s-success">Đang mở</span>
                </div>
                <div className="t2">may.phucvu · 6 máy tính bảng</div>
              </div>
              <div className="li">
                <div className="t1">
                  <span>
                    <Icon name="chef-hat" className="ic-sm" /> Máy bếp
                  </span>
                  <span className="tag s-success">Đang mở</span>
                </div>
                <div className="t2">may.bep · màn bếp nóng, bếp nướng</div>
              </div>
              <div className="li">
                <div className="t1">
                  <span>
                    <Icon name="beer" className="ic-sm" /> Máy quầy bar
                  </span>
                  <span className="tag s-success">Đang mở</span>
                </div>
                <div className="t2">may.bar · 1 màn tại quầy bar</div>
              </div>
              <div className="li">
                <div className="t1">
                  <span>
                    <Icon name="package" className="ic-sm" /> Máy kho
                  </span>
                  <span className="tag s-neutral">Đã khóa máy</span>
                </div>
                <div className="t2">may.kho · máy tính phòng kho</div>
              </div>
              <div className="li">
                <div className="t1">
                  <span>
                    <Icon name="fingerprint" className="ic-sm" /> Máy chấm công
                  </span>
                  <span className="tag s-success">Đang mở</span>
                </div>
                <div className="t2">may.chamcong · tại quầy thu ngân · không có người trực, nhân viên chấm bằng tài khoản cá nhân</div>
              </div>
            </div>
            <div className="card">
              <div className="card-h">
                <div>
                  <h2>Máy thu ngân</h2>
                  <div className="muted sm">Tài khoản máy may.thungan · dùng chung cho thu ngân trong ca</div>
                </div>
                <span className="tag s-success">Đang mở</span>
              </div>
              <div className="card-b">
                <div className="fs">
                  <div className="fs-t">Thiết bị được đăng nhập</div>
                </div>
                <div className="tbl-wrap">
                  <table className="tbl compact">
                    <thead>
                      <tr>
                        <th>Thiết bị</th>
                        <th>Vị trí</th>
                        <th>Đăng nhập gần nhất</th>
                        <th />
                      </tr>
                    </thead>
                    <tbody>
                      <tr>
                        <td className="b">QUAY-01</td>
                        <td>Quầy thu ngân, xếp bàn</td>
                        <td>14/11 15:52 · Đặng Thu Hằng</td>
                        <td className="right">
                          <button className="btn btn-text btn-sm">Gỡ máy</button>
                        </td>
                      </tr>
                      <tr>
                        <td className="b">QUAY-02</td>
                        <td>Quầy thu ngân, thanh toán</td>
                        <td>14/11 15:50 · Lê Thị Hoa</td>
                        <td className="right">
                          <button className="btn btn-text btn-sm">Gỡ máy</button>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <p className="hint mt-2">
                  Tài khoản máy chỉ đăng nhập được trên thiết bị đã gắn ở đây. Máy lạ cần chủ quán gắn thêm.
                </p>
                <div className="fs mt-6">
                  <div className="fs-t">Chức năng của máy</div>
                </div>
                <div className="row wrap" style={{ gap: "8px" }}>
                  <span className="chip">Sơ đồ bàn và xếp bàn</span>
                  <span className="chip">Đặt bàn và danh sách chờ</span>
                  <span className="chip">Chuyển, gộp, tách bàn</span>
                  <span className="chip">Hóa đơn và thanh toán</span>
                  <span className="chip">Tách hóa đơn</span>
                  <span className="chip">Tra cứu, in lại hóa đơn</span>
                  <span className="chip">Hoàn tiền</span>
                  <span className="chip">Thu và hoàn cọc decor</span>
                  <span className="chip">Chốt ca thu ngân</span>
                </div>
                <div className="fs mt-6">
                  <div className="fs-t">Người được trực máy</div>
                </div>
                <div className="form-grid">
                  <div className="field c6">
                    <label>
                      Vị trí được nhận máy <span className="req">*</span>
                    </label>
                    <div className="select">Thu ngân</div>
                    <span className="hint">
                      Chỉ người có lịch ca vị trí này trong ngày mới chọn được tên khi nhận máy.
                    </span>
                  </div>
                  <div className="field c6">
                    <label>Khi đổi người trực</label>
                    <div className="select">Nhập mã PIN cá nhân 4 số</div>
                    <span className="hint">Mỗi thao tác ghi theo người đang trực máy.</span>
                  </div>
                  <div className="field c6">
                    <label>Tự khóa màn hình khi không thao tác</label>
                    <div className="row">
                      <input className="input num" style={{ width: "90px" }} defaultValue="15" />
                      <span className="sm muted">phút</span>
                    </div>
                  </div>
                  <div className="field c6">
                    <label>Mật khẩu của máy</label>
                    <div className="row">
                      <input type="password" className="input grow" placeholder="••••••••" />
                      <button className="btn btn-secondary">
                        <Icon name="key-round" />
                        Đặt lại
                      </button>
                    </div>
                  </div>
                </div>
                <p className="hint mt-3">
                  Trong ca B, người phụ trách bàn và người thanh toán là hai người khác nhau theo lịch ca; quyền xếp bàn
                  đi theo người trực có vai phụ trách bàn.
                </p>
              </div>
              <div className="card-f">
                <button className="btn btn-danger-o">
                  <Icon name="lock" />
                  Khóa máy
                </button>
                <span className="grow" />
                <button className="btn btn-text">Hủy thay đổi</button>
                <button className="btn btn-primary">Lưu</button>
              </div>
            </div>
          </div>
        </section>
        <section className={"pane" + (tab === "ca-nhan" ? " on" : "")} id="p-ca-nhan">
          <div className="split">
            <div className="list">
              <div className="list-h">Tài khoản cá nhân</div>
              <div className="li">
                <div className="t1">
                  Phạm Quốc Hưng <span className="tag s-brand">Chủ quán</span>
                </div>
                <div className="t2">hung.pq</div>
              </div>
              <div className="li">
                <div className="t1">
                  Đỗ Minh Tuấn <span className="tag s-info">Quản lý ca</span>
                </div>
                <div className="t2">tuan.dm</div>
              </div>
              <div className="li">
                <div className="t1">
                  Bùi Thanh Sơn <span className="tag s-info">Quản lý ca</span>
                </div>
                <div className="t2">son.bt</div>
              </div>
              <div className="li on">
                <div className="t1">
                  Trần Văn Nam <span className="tag s-neutral">Nhân viên</span>
                </div>
                <div className="t2">nam.tv · Phục vụ</div>
              </div>
              <div className="li">
                <div className="t1">
                  Lê Thị Hoa <span className="tag s-neutral">Nhân viên</span>
                </div>
                <div className="t2">hoa.lt · Thu ngân</div>
              </div>
              <div className="li">
                <div className="t1">
                  Hoàng Văn Bình <span className="tag s-neutral">Nhân viên</span>
                </div>
                <div className="t2">binh.hv · Bếp trưởng</div>
              </div>
              <div className="li">
                <div className="t1 muted">
                  Phạm Văn Đức <span className="tag s-danger">Đã khóa</span>
                </div>
                <div className="t2">duc.pv · nghỉ việc từ 31/10/2026</div>
              </div>
            </div>
            <div className="card">
              <div className="card-h">
                <div>
                  <h2>Trần Văn Nam</h2>
                  <div className="muted sm">Hồ sơ NV-011 · Phục vụ · vào làm 15/06/2024</div>
                </div>
                <span className="tag s-success">Hoạt động</span>
              </div>
              <div className="card-b">
                <div className="form-grid">
                  <div className="field c4">
                    <label>
                      Tên đăng nhập <span className="req">*</span>
                    </label>
                    <input className="input" defaultValue="nam.tv" />
                  </div>
                  <div className="field c4">
                    <label>
                      Loại tài khoản <span className="req">*</span>
                    </label>
                    <div className="seg">
                      <span className="on">Nhân viên</span>
                      <span>Quản lý ca</span>
                      <span>Chủ quán</span>
                    </div>
                  </div>
                  <div className="field c4">
                    <label>Mã PIN trực máy</label>
                    <input type="password" className="input" placeholder="••••" />
                    <span className="hint">Dùng khi nhận máy của quán</span>
                  </div>
                </div>
                <div className="fs mt-6">
                  <div className="fs-t">Tài khoản nhân viên được xem</div>
                </div>
                <div className="checklist">
                  <div className="ci">
                    <span className="check on" />
                    <span className="grow">Lịch làm đã công bố, xin đổi ca, đăng ký ca tuần sau</span>
                  </div>
                  <div className="ci">
                    <span className="check on" />
                    <span className="grow">Giờ công, lỗi đang ghi nhận (đi muộn, về sớm, quên chấm, hủy món)</span>
                  </div>
                  <div className="ci">
                    <span className="check on" />
                    <span className="grow">Chấm công trên máy chấm công tại quầy</span>
                  </div>
                </div>
                <div className="fs mt-6">
                  <div className="fs-t">Máy của quán được nhận</div>
                </div>
                <div className="row wrap" style={{ gap: "8px" }}>
                  <span className="chip on">Máy phục vụ</span>
                  <span className="chip">Máy thu ngân</span>
                  <span className="chip">Máy bếp</span>
                  <span className="chip">Máy quầy bar</span>
                  <span className="chip">Máy kho</span>
                  <span className="chip">Máy chấm công</span>
                </div>
                <p className="hint mt-2">
                  Lấy theo vị trí trong hồ sơ; điều chuyển trong ca do quản lý ca làm trên lịch ca.
                </p>
              </div>
              <div className="card-f">
                <button className="btn btn-danger-o">
                  <Icon name="lock" />
                  Khóa tài khoản
                </button>
                <button className="btn btn-secondary">
                  <Icon name="key-round" />
                  Đặt lại mật khẩu
                </button>
                <span className="grow" />
                <button className="btn btn-primary">Lưu tài khoản</button>
              </div>
            </div>
          </div>
        </section>
      </div>
    </>
  );
}
