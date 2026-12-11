import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-5.html */
export const meta = { screen: "F1.6.5", day: "Thứ Năm 12/11/2026", time: "16:20" };

export default function ScreenF1_6_5() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu đổi ca › <b>DOICA-20261114-01</b>
          </div>
          <h1 className="mt-2">Phiếu đổi ca</h1>
          <p className="ctx">Nhân viên đề nghị · quản lý ca duyệt</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Chờ duyệt</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="card-b">
              <div className="grid" style={{ gridTemplateColumns: "1fr 60px 1fr", alignItems: "center" }}>
                <div className="card">
                  <div className="card-b">
                    <div className="cap muted b">NGƯỜI XIN ĐỔI</div>
                    <h3 className="mt-2">Hoàng Đức Long</h3>
                    <p className="sm muted">Phục vụ</p>
                    <div className="mt-3">
                      <span
                        className="cell-pill"
                        style={{
                          display: "inline-block",
                          borderRadius: "6px",
                          padding: "4px 10px",
                          background: "var(--brand-100)",
                          color: "var(--brand-700)",
                          fontWeight: "600",
                        }}
                      >
                        Bỏ: ca B · T7 14/11
                      </span>
                    </div>
                    <div className="mt-2">
                      <span
                        style={{
                          display: "inline-block",
                          borderRadius: "6px",
                          padding: "4px 10px",
                          background: "var(--info-bg)",
                          color: "var(--info)",
                          fontWeight: "600",
                        }}
                      >
                        Nhận: ca A · T7 14/11 · Tầng 1
                      </span>
                    </div>
                  </div>
                </div>
                <div className="center">
                  <Icon name="arrow-left-right" />
                </div>
                <div className="card">
                  <div className="card-b">
                    <div className="cap muted b">NGƯỜI NHẬN</div>
                    <h3 className="mt-2">Phạm Thu Trang</h3>
                    <p className="sm muted">Phục vụ</p>
                    <div className="mt-3">
                      <span
                        style={{
                          display: "inline-block",
                          borderRadius: "6px",
                          padding: "4px 10px",
                          background: "var(--info-bg)",
                          color: "var(--info)",
                          fontWeight: "600",
                        }}
                      >
                        Bỏ: ca A · T7 14/11 · Tầng 1
                      </span>
                    </div>
                    <div className="mt-2">
                      <span
                        style={{
                          display: "inline-block",
                          borderRadius: "6px",
                          padding: "4px 10px",
                          background: "var(--brand-100)",
                          color: "var(--brand-700)",
                          fontWeight: "600",
                        }}
                      >
                        Nhận: ca B · T7 14/11
                      </span>
                    </div>
                  </div>
                </div>
              </div>
              <div className="field mt-4">
                <label>
                  Lý do <span className="req">*</span>
                </label>
                <div className="input">Long có việc gia đình buổi tối</div>
              </div>
              <h4 className="mt-4">Kiểm tra tự động</h4>
              <div className="checklist sm">
                <div className="ci">
                  <Icon name="check-circle-2" className="success-t" />
                  <span className="grow">Cùng vị trí Phục vụ</span>
                </div>
                <div className="ci">
                  <Icon name="check-circle-2" className="success-t" />
                  <span className="grow">Không trùng ca: Trang chưa có ca B 14/11, Long chưa có ca A 14/11</span>
                </div>
                <div className="ci">
                  <Icon name="check-circle-2" className="success-t" />
                  <span className="grow">Định biên giữ nguyên: ca A 3, ca B 7</span>
                </div>
                <div className="ci">
                  <Icon name="check-circle-2" className="success-t" />
                  <span className="grow">Người nhận đã đồng ý trên app 12/11 15:40</span>
                </div>
              </div>
              <div className="field mt-4">
                <label>
                  Lý do từ chối <span className="opt">(bắt buộc khi từ chối)</span>
                </label>
                <div className="textarea">
                  <span className="ph-t" />
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-danger-o">Từ chối</button>
              <span className="grow" />
              <button className="btn btn-primary">
                <Icon name="check" />
                Duyệt đổi ca
              </button>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <h3>Khi duyệt</h3>
              <p className="sm mt-2">
                Lịch ca tuần 09/11–15/11 tự cập nhật: ca, vai trong ca và khu vực của người xin chuyển sang người nhận.
                Quản lý ca có thể đổi khu vực của Trang bằng chức năng Điều chuyển vai và khu vực.
              </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
