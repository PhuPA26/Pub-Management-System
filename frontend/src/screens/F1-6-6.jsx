import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-6.html */
export const meta = { screen: "F1.6.6", frame: "kiosk", day: "Thứ Bảy 14/11/2026", time: "16:12" };

export default function ScreenF1_6_6() {
  return (
    <>
      <div className="tab-body">
        <div
          className="grid"
          style={{ gridTemplateColumns: "1fr 1fr", gap: "24px", alignItems: "stretch", minHeight: "640px" }}
        >
          <div className="card">
            <div
              className="card-b"
              style={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                height: "100%",
                textAlign: "center",
              }}
            >
              <div style={{ fontSize: "88px", lineHeight: "1", fontWeight: "800", color: "var(--brand-700)" }}>
                16:12
              </div>
              <div className="muted mt-2">Giờ hệ thống · Thứ Bảy 14/11/2026</div>
              <div className="seg mt-6">
                <span className="on">Chấm vào</span>
                <span>Chấm ra</span>
              </div>
              <div className="stack mt-6" style={{ width: "100%", maxWidth: "360px", textAlign: "left" }}>
                <div className="field">
                  <label>
                    Tên đăng nhập <span className="req">*</span>
                  </label>
                  <div className="input">nam.tv</div>
                </div>
                <div className="field">
                  <label>
                    Mật khẩu <span className="req">*</span>
                  </label>
                  <div className="input focus">••••••</div>
                </div>
                <button className="btn btn-primary btn-block btn-lg">
                  <Icon name="fingerprint" />
                  Chấm vào
                </button>
              </div>
              <p className="hint mt-4">Chấm bằng tài khoản riêng, theo giờ hệ thống; không sửa được giờ tại máy.</p>
            </div>
          </div>
          <div className="stack-lg">
            <div className="card" style={{ border: "2px solid var(--warning-line)" }}>
              <div className="card-b">
                <div className="row between">
                  <h2>Trần Văn Nam</h2>
                  <span className="tag s-warning">Đi muộn 12 phút</span>
                </div>
                <dl className="kv mt-3">
                  <dt>Ca</dt>
                  <dd>Ca B · 16:00–24:00 · Tầng 1</dd>
                  <dt>Chấm vào</dt>
                  <dd>16:12</dd>
                  <dt>Giờ công tính từ</dt>
                  <dd>16:12</dd>
                </dl>
                <p className="sm mt-3">Đã chấm vào. App phục vụ của bạn mở quyền khu Tầng 1 từ bây giờ.</p>
              </div>
            </div>
            <div className="card">
              <div className="card-h">
                <h3>Vừa chấm</h3>
              </div>
              <div className="card-b">
                <div className="checklist sm">
                  <div className="ci">
                    <span className="avatar">PT</span>
                    <span className="grow">
                      <b>Phạm Thu Trang</b> · vào 15:55
                    </span>
                    <span className="tag s-success">Đúng giờ</span>
                  </div>
                  <div className="ci">
                    <span className="avatar">LH</span>
                    <span className="grow">
                      <b>Lê Thị Hoa</b> · vào 15:50
                    </span>
                    <span className="tag s-success">Đúng giờ</span>
                  </div>
                  <div className="ci">
                    <span className="avatar">HL</span>
                    <span className="grow">
                      <b>Hoàng Đức Long</b> · ra 16:03
                    </span>
                    <span className="tag s-neutral">Ca A</span>
                  </div>
                </div>
              </div>
            </div>
            <div className="banner b-info">
              <Icon name="info" />
              <div className="grow">Quên chấm thì báo quản lý ca bổ sung có lý do. Màn này tự quay về sau 10 giây.</div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
