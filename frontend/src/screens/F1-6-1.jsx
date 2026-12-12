import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-1.html */
export const meta = { screen: "F1.6.1", time: "10:10" };

export default function ScreenF1_6_1() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Hồ sơ nhân viên</h1>
          <p className="ctx">23 nhân viên đang làm · số CCCD chỉ chủ quán xem</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="user-plus" />
            Thêm nhân viên
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Tìm tên, số điện thoại" />
        </div>
        <div className="chips">
          <span className="chip on">
            Đang làm <span className="n">23</span>
          </span>
          <span className="chip">
            Quản lý ca <span className="n">2</span>
          </span>
          <span className="chip">
            Thu ngân <span className="n">3</span>
          </span>
          <span className="chip">
            Phục vụ <span className="n">8</span>
          </span>
          <span className="chip">
            Bếp <span className="n">4</span>
          </span>
          <span className="chip">Pha chế</span>
          <span className="chip">
            Đã nghỉ <span className="n">1</span>
          </span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li">
              <div className="t1">Đỗ Minh Tuấn</div>
              <div className="t2">NV-002 · Quản lý ca</div>
            </div>
            <div className="li">
              <div className="t1">Lê Thị Hoa</div>
              <div className="t2">NV-007 · Thu ngân</div>
            </div>
            <div className="li on">
              <div className="t1">Trần Văn Nam</div>
              <div className="t2">NV-011 · Phục vụ</div>
            </div>
            <div className="li">
              <div className="t1">Phạm Thu Trang</div>
              <div className="t2">NV-012 · Phục vụ</div>
            </div>
            <div className="li">
              <div className="t1">Hoàng Đức Long</div>
              <div className="t2">NV-013 · Phục vụ</div>
            </div>
            <div className="li">
              <div className="t1">Nguyễn Thị Mai</div>
              <div className="t2">NV-014 · Phục vụ</div>
            </div>
            <div className="li">
              <div className="t1">Vũ Văn Hải</div>
              <div className="t2">NV-020 · Thủ kho</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div className="row">
                <span className="avatar" style={{ width: "48px", height: "48px", fontSize: "16px" }}>
                  TN
                </span>
                <div>
                  <h2>Trần Văn Nam</h2>
                  <div className="muted sm">NV-011 · tài khoản nam.tv</div>
                </div>
              </div>
              <span className="tag s-success">Đang làm</span>
            </div>
            <div className="card-b">
              <div className="fs">
                <div className="fs-t">Công việc</div>
              </div>
              <div className="form-grid">
                <div className="field c4">
                  <label>
                    Vị trí <span className="req">*</span>
                  </label>
                  <div className="select">Phục vụ</div>
                </div>
                <div className="field c4">
                  <label>
                    Ngày vào làm <span className="req">*</span>
                  </label>
                  <input className="input" defaultValue="15/06/2024" />
                </div>
                <div className="field c4">
                  <label>Ngày nghỉ việc</label>
                  <input className="input" type="date" />
                  <span className="hint">Khóa tài khoản từ ngày này</span>
                </div>
                <div className="field c4">
                  <label>Hình thức</label>
                  <div className="seg">
                    <span className="on">Chính thức</span>
                    <span>Bán thời gian</span>
                  </div>
                </div>
              </div>
              <div className="fs mt-6">
                <div className="fs-t">Liên hệ</div>
              </div>
              <div className="form-grid">
                <div className="field c4">
                  <label>
                    Họ tên <span className="req">*</span>
                  </label>
                  <input className="input" defaultValue="Trần Văn Nam" />
                </div>
                <div className="field c4">
                  <label>
                    Số điện thoại <span className="req">*</span>
                  </label>
                  <input className="input" defaultValue="09xx xxx 245" />
                </div>
                <div className="field c4">
                  <label>Số CCCD</label>
                  <div className="row">
                    <input className="input grow" defaultValue="0012•• ••• •48" />
                    <button className="btn btn-icon sm" aria-label="Hiện số CCCD">
                      <Icon name="eye" />
                    </button>
                  </div>
                  <span className="hint">Chỉ chủ quán xem.</span>
                </div>
                <div className="field c12">
                  <label>Địa chỉ</label>
                  <input className="input" defaultValue="Long Biên, Hà Nội" />
                </div>
              </div>
            </div>
            <div className="card-f">
              <Link className="btn btn-text" to="/man-hinh/F1-0-2">
                Mở tài khoản và phân quyền
              </Link>
              <span className="grow" />
              <button className="btn btn-text">Hủy thay đổi</button>
              <button className="btn btn-primary">Lưu hồ sơ</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
