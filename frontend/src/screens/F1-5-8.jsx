import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-8.html */
export const meta = { screen: "F1.5.8", persona: "qlA", day: "Thứ Sáu 13/11/2026", time: "10:05" };

export default function ScreenF1_5_8() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu hoàn cọc › <b>HC-CK-20261113-01</b>
          </div>
          <h1 className="mt-2">Phiếu hoàn cọc decor</h1>
          <p className="ctx">Khách hủy tiệc P02 lúc 10:00 ngày 13/11</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Chờ duyệt</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="card-b">
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Phiếu thu cọc <span className="req">*</span>
                  </label>
                  <div className="select">TC-20261110-01 · 450.000 đ · chuyển khoản</div>
                </div>
                <div className="field c6">
                  <label>Đặt phòng</label>
                  <div className="input" style={{ background: "var(--bg)" }}>
                    DP-20261110-07 · P02 · 15/11/2026 19:00
                  </div>
                </div>
                <div className="field c6">
                  <label>
                    Giờ khách hủy <span className="req">*</span>
                  </label>
                  <div className="input">13/11/2026 10:00</div>
                  <span className="hint">Lấy từ lần ghi nhận khách hủy trên phiếu đặt phòng VIP.</span>
                </div>
                <div className="field c6">
                  <label>Phương thức hoàn</label>
                  <div className="input" style={{ background: "var(--bg)" }}>
                    Chuyển khoản về tài khoản khách đã chuyển
                  </div>
                  <span className="hint">Hoàn đúng phương thức đã cọc, trong 3 ngày kể từ khi hủy.</span>
                </div>
              </div>
              <div
                className="card mt-4"
                style={{ background: "var(--success-bg)", borderColor: "var(--success-line)" }}
              >
                <div className="card-b">
                  <div className="row">
                    <Icon name="check-circle-2" className="success-t" />
                    <h3 className="success-t">Đủ điều kiện hoàn đủ cọc</h3>
                  </div>
                  <dl className="kv mt-2">
                    <dt>Giờ khách đến</dt>
                    <dd>19:00 15/11/2026</dd>
                    <dt>Mốc hoàn cọc (trước 24 giờ)</dt>
                    <dd>19:00 14/11/2026</dd>
                    <dt>Khách hủy trước giờ đến</dt>
                    <dd>57 giờ</dd>
                    <dt>Số tiền hoàn</dt>
                    <dd>450.000 đ</dd>
                  </dl>
                </div>
              </div>
              <p className="hint mt-3">
                Hủy sau mốc 24 giờ hoặc khách không đến: không lập được phiếu hoàn; cọc chuyển doanh thu decor của ngày
                hủy.
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-danger-o">Từ chối</button>
              <span className="grow" />
              <span className="sm muted">Quản lý ca duyệt</span>
              <button className="btn btn-primary">
                <Icon name="check" />
                Duyệt hoàn 450.000 đ
              </button>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <h3>Sau khi duyệt</h3>
              <div className="checklist mt-2 sm">
                <div className="ci">
                  <span className="tag s-success">Đã hoàn</span>
                  <span className="grow">Phiếu cọc TC-20261110-01</span>
                </div>
                <div className="ci">
                  <span className="tag s-success">Trống</span>
                  <span className="grow">Phòng P02 tối 15/11</span>
                </div>
                <div className="ci">
                  <span className="tag s-neutral">Đã hủy</span>
                  <span className="grow">Yêu cầu decor</span>
                </div>
              </div>
              <p className="hint mt-3">Hoàn cọc không phải hoàn tiền hóa đơn nên không giảm doanh thu.</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
