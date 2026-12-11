import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-8.html */
export const meta = { screen: "F1.1.8", persona: "mai", area: "Sân", bell: "1", day: "CN 15/11/2026", time: "18:05" };

export default function ScreenF1_1_8() {
  return (
    <>
      <div className="tab-body">
        <div className="row between">
          <h1>Việc decor của tôi</h1>
          <div className="chips">
            <span className="chip on">
              Hôm nay <span className="n">1</span>
            </span>
            <span className="chip">Đã xong</span>
          </div>
        </div>
        <div className="grid mt-4" style={{ gridTemplateColumns: "1fr 1.25fr", alignItems: "start" }}>
          <div className="card sel">
            <div className="card-b">
              <div className="row between">
                <span style={{ fontSize: "32px", fontWeight: "800", color: "var(--brand-700)" }}>P02</span>
                <span className="tag s-info">Đang làm</span>
              </div>
              <p className="b mt-2">Gói Sinh nhật · 12 khách</p>
              <dl className="kv mt-3">
                <dt>Khách đến</dt>
                <dd>19:00</dd>
                <dt>Phải xong</dt>
                <dd className="warning-t">18:30 · còn 25 phút</dd>
                <dt>Màu chủ đạo</dt>
                <dd>Xanh dương và trắng</dd>
                <dt>Chữ</dt>
                <dd>HAPPY BIRTHDAY MINH ANH</dd>
                <dt>Làm cùng</dt>
                <dd>Phạm Thu Trang</dd>
                <dt>Bắt đầu</dt>
                <dd>17:30 · Nguyễn Thị Mai</dd>
              </dl>
              <div className="banner mt-4">
                <Icon name="cake" />
                <div className="grow">Khách mang bánh kem tới 18:45: cất tủ mát, mang ra 20:00 kèm nến.</div>
              </div>
              <p className="hint mt-3">
                Đã bấm Bắt đầu lúc 17:30, hệ thống lập phiếu xuất vật tư XD-20261115-01 chờ quản lý ca xác nhận.
              </p>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <div className="row between">
                <h3>Hạng mục</h3>
                <span className="sm muted">3 / 5 xong</span>
              </div>
              <div className="progress mt-2">
                <i style={{ width: "60%" }} />
              </div>
              <div className="checklist mt-2">
                <div className="ci">
                  <span className="check on" />
                  <span className="grow b">Khăn trải bàn trắng, nến bàn</span>
                  <span className="tag s-success">17:45</span>
                </div>
                <div className="ci">
                  <span className="check on" />
                  <span className="grow b">Bóng bay xanh dương và trắng theo bàn</span>
                  <span className="tag s-success">17:55</span>
                </div>
                <div className="ci">
                  <span className="check on" />
                  <span className="grow b">Cổng bóng ở cửa phòng</span>
                  <span className="tag s-success">18:04</span>
                </div>
                <div className="ci">
                  <span className="check" />
                  <span className="grow b">Bộ chữ dán HAPPY BIRTHDAY MINH ANH</span>
                  <button className="btn btn-secondary btn-sm">Đánh dấu xong</button>
                </div>
                <div className="ci">
                  <span className="check" />
                  <span className="grow b">Bóng số "30"</span>
                  <button className="btn btn-secondary btn-sm">Đánh dấu xong</button>
                </div>
              </div>
              <h3 className="mt-4">Ảnh phòng</h3>
              <div className="row mt-2">
                <span className="thumb">
                  <Icon name="image" />
                </span>
                <div className="upload grow" style={{ height: "72px", display: "grid", placeItems: "center" }}>
                  <span className="row">
                    <Icon name="camera" />
                    Chụp ảnh phòng
                  </span>
                </div>
              </div>
              <button className="btn btn-primary btn-block btn-lg mt-4 is-disabled">
                <Icon name="send" />
                Báo quản lý ca kiểm tra
              </button>
              <p className="hint center mt-2">Bật khi đủ 5 hạng mục và có ít nhất 1 ảnh.</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
