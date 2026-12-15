import { Icon, CtxLine } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-7.html */
export const meta = { screen: "F1.1.7", day: "Chủ nhật 15/11/2026", time: "18:22" };

export default function ScreenF1_1_7() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Lịch decor và giao việc decor</h1>
          <p className="ctx">
            <CtxLine extra="2 việc decor trong ngày" />
          </p>
        </div>
        <div className="acts">
          <div className="seg">
            <span>‹</span>
            <span className="on">15/11/2026</span>
            <span>›</span>
          </div>
        </div>
      </header>
      <div className="content">
        <div className="banner b-danger">
          <Icon name="alarm-clock" />
          <div className="grow">
            <b>P03 chưa Hoàn tất</b> dù đã qua mốc 18:00 (30 phút trước giờ khách đến 18:30). Điều thêm người hoặc báo
            khách.
          </div>
          <button className="btn btn-secondary btn-sm">Mở việc P03</button>
        </div>
        <div className="split-r mt-4">
          <div className="card">
            <div className="card-b">
              <div className="timeline">
                <div className="h">17:00</div>
                <div className="lane" />
                <div className="h">17:30</div>
                <div className="lane" style={{ position: "relative" }}>
                  <div
                    style={{
                      position: "absolute",
                      left: "0",
                      width: "48%",
                      top: "6px",
                      height: "156px",
                      background: "var(--success-bg)",
                      borderLeft: "4px solid var(--success-line)",
                      borderRadius: "8px",
                      padding: "8px 12px",
                    }}
                    className="sm"
                  >
                    <b>P02 · Sinh nhật · anh Huy</b>
                    <br />
                    17:30 → xong 18:30 · khách 19:00
                    <br />
                    Mai, Trang · 5/5 hạng mục · 2 ảnh
                    <div className="mt-2">
                      <span className="tag s-info">Đang làm</span>{" "}
                      <span className="tag s-success nodot">Chờ xác nhận</span>
                    </div>
                  </div>
                  <div
                    style={{
                      position: "absolute",
                      left: "51%",
                      width: "48%",
                      top: "-50px",
                      height: "140px",
                      background: "var(--danger-bg)",
                      borderLeft: "4px solid var(--danger-line)",
                      borderRadius: "8px",
                      padding: "8px 12px",
                    }}
                    className="sm"
                  >
                    <b>P03 · Cơ bản · lớp 12A</b>
                    <br />
                    17:30 → xong 18:00 · khách 18:30
                    <br />
                    Long · 2/3 hạng mục
                    <div className="mt-2">
                      <span className="tag s-danger">Quá hạn</span>
                    </div>
                  </div>
                </div>
                <div className="h">18:00</div>
                <div className="lane" />
                <div className="h">18:30</div>
                <div className="lane" style={{ borderTop: "2px solid var(--danger-line)" }}>
                  <span className="cap danger-t b">18:22 bây giờ</span>
                </div>
                <div className="h">19:00</div>
                <div className="lane" />
                <div className="h">19:30</div>
                <div className="lane" />
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div>
                <h3>Việc decor P02</h3>
                <div className="muted sm">YCD-20261110-07 · phải xong 18:30</div>
              </div>
              <span className="tag s-info">Đang làm</span>
            </div>
            <div className="card-b">
              <div className="field">
                <label>
                  Giao cho <span className="req">*</span>
                </label>
                <div className="chips">
                  <span className="chip on">Nguyễn Thị Mai ✕</span>
                  <span className="chip on">Phạm Thu Trang ✕</span>
                  <span className="chip">+ Phục vụ ca B</span>
                </div>
              </div>
              <h4 className="mt-4">Đối chiếu hạng mục</h4>
              <div className="checklist">
                <div className="ci">
                  <span className="check on" />
                  <span className="grow">Khăn trải bàn trắng, nến bàn</span>
                  <span className="muted cap">17:45</span>
                </div>
                <div className="ci">
                  <span className="check on" />
                  <span className="grow">Bóng bay xanh dương và trắng theo bàn</span>
                  <span className="muted cap">17:55</span>
                </div>
                <div className="ci">
                  <span className="check on" />
                  <span className="grow">Cổng bóng ở cửa phòng</span>
                  <span className="muted cap">18:10</span>
                </div>
                <div className="ci">
                  <span className="check on" />
                  <span className="grow">Bộ chữ dán HAPPY BIRTHDAY MINH ANH</span>
                  <span className="muted cap">18:15</span>
                </div>
                <div className="ci">
                  <span className="check on" />
                  <span className="grow">Bóng số "30"</span>
                  <span className="muted cap">18:18</span>
                </div>
              </div>
              <h4 className="mt-4">Ảnh phòng</h4>
              <div className="row mt-2">
                <span className="thumb">
                  <Icon name="image" />
                </span>
                <span className="thumb">
                  <Icon name="image" />
                </span>
                <span className="upload" style={{ width: "96px", height: "72px", padding: "8px" }}>
                  + Ảnh
                </span>
              </div>
              <p className="hint mt-2">Phiếu xuất vật tư XD-20261115-01 đang chờ quản lý ca xác nhận.</p>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Trả lại</button>
              <button className="btn btn-primary">
                <Icon name="badge-check" />
                Xác nhận Hoàn tất
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
