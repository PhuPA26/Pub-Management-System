import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-2-4.html */
export const meta = { screen: "F1.2.4", time: "19:05" };

export default function ScreenF1_2_4() {
  return (
    <>
      <div className="kds">
        <div className="kds-top">
          <span className="st">BẾP NÓNG</span>
          <span>19:05</span>
          <span className="muted">·</span>
          <span>9 phiếu</span>
          <span className="tag s-danger">1 quá hạn</span>
          <span className="tag s-warning">1 sắp trễ</span> <span className="grow" />
          <div className="chips">
            <span className="chip on">Bếp nóng</span>
            <span className="chip">Bếp nướng</span>
            <span className="chip">Bar</span>
          </div>
        </div>
        <div className="grid" style={{ gridTemplateColumns: "minmax(0,1fr) 280px", gap: "0" }}>
          <div className="kds-cols">
            <div className="kds-col">
              <h4>
                <span>Quá hạn</span>
                <span>1</span>
              </h4>
              <div className="ticket k-late">
                <div className="tk-h">
                  <span className="tk-table">B05</span>
                  <span className="tag s-danger">Trễ 0:30</span>
                </div>
                <div className="tk-time">Gọi 18:45 · Hạn 19:05</div>
                <ul className="tk-items">
                  <li>
                    <span className="q">1×</span>
                    <span>Gà rang muối (nửa con)</span>
                  </li>
                </ul>
                <div className="timer t-late">
                  <div className="bar">
                    <i />
                  </div>
                </div>
                <button className="btn btn-primary btn-block">
                  <Icon name="check" />
                  Đã xong
                </button>
              </div>
            </div>
            <div className="kds-col">
              <h4>
                <span>Sắp trễ</span>
                <span>1</span>
              </h4>
              <div className="ticket k-warn">
                <div className="tk-h">
                  <span className="tk-table">B06</span>
                  <span className="tag s-warning">Còn 2 phút</span>
                </div>
                <div className="tk-time">Gọi 18:55 · Hạn 19:07</div>
                <ul className="tk-items">
                  <li>
                    <span className="q">1×</span>
                    <span>Lẩu thái hải sản</span>
                  </li>
                </ul>
                <div className="tk-note">
                  <Icon name="alert-triangle" />
                  Không hành
                </div>
                <div className="timer t-warn">
                  <div className="bar">
                    <i style={{ width: "84%" }} />
                  </div>
                </div>
                <button className="btn btn-primary btn-block">
                  <Icon name="check" />
                  Đã xong
                </button>
              </div>
            </div>
            <div className="kds-col">
              <h4>
                <span>Đang làm</span>
                <span>3</span>
              </h4>
              <div className="ticket k-doing">
                <div className="tk-h">
                  <span className="tk-table">S03</span>
                  <span className="tag s-info">Còn 3 phút</span>
                </div>
                <div className="tk-time">Gọi 18:58 · Hạn 19:08</div>
                <ul className="tk-items">
                  <li>
                    <span className="q">2×</span>
                    <span>Nem chua rán</span>
                  </li>
                </ul>
                <div className="timer">
                  <div className="bar">
                    <i style={{ width: "70%" }} />
                  </div>
                </div>
                <button className="btn btn-primary btn-block">
                  <Icon name="check" />
                  Đã xong
                </button>
              </div>
              <div className="ticket k-doing">
                <div className="tk-h">
                  <span className="tk-table">B01</span>
                  <span className="tag s-info">Còn 3 phút</span>
                </div>
                <div className="tk-time">Gọi 19:00 · Hạn 19:08</div>
                <ul className="tk-items">
                  <li>
                    <span className="q">1×</span>
                    <span>Ngô chiên bơ</span>
                  </li>
                </ul>
                <div className="timer">
                  <div className="bar">
                    <i style={{ width: "62%" }} />
                  </div>
                </div>
                <button className="btn btn-primary btn-block">
                  <Icon name="check" />
                  Đã xong
                </button>
              </div>
              <div className="ticket k-doing">
                <div className="tk-h">
                  <span className="tk-table">P01</span>
                  <span className="tag s-info">Còn 7 phút</span>
                </div>
                <div className="tk-time">Gọi 18:52 · Hạn 19:12</div>
                <ul className="tk-items">
                  <li>
                    <span className="q">2×</span>
                    <span>Gà rang muối (nửa con)</span>
                  </li>
                </ul>
                <div className="timer">
                  <div className="bar">
                    <i style={{ width: "65%" }} />
                  </div>
                </div>
                <button className="btn btn-primary btn-block">
                  <Icon name="check" />
                  Đã xong
                </button>
              </div>
            </div>
            <div className="kds-col">
              <h4>
                <span>Chờ làm</span>
                <span>4</span>
              </h4>
              <div className="ticket">
                <div className="tk-h">
                  <span className="tk-table">B14</span>
                  <span className="tag s-neutral">Còn 11 phút</span>
                </div>
                <div className="tk-time">Gọi 19:04 · Hạn 19:16</div>
                <ul className="tk-items">
                  <li>
                    <span className="q">1×</span>
                    <span>Lẩu thái hải sản</span>
                  </li>
                </ul>
                <div className="tk-note">
                  <Icon name="alert-triangle" />
                  Ít cay
                </div>
                <button className="btn btn-secondary btn-block">
                  <Icon name="play" />
                  Bắt đầu làm
                </button>
              </div>
              <div className="ticket">
                <div className="tk-h">
                  <span className="tk-table">B14</span>
                  <span className="tag s-neutral">Còn 9 phút</span>
                </div>
                <div className="tk-time">Gọi 19:04 · Hạn 19:14</div>
                <ul className="tk-items">
                  <li>
                    <span className="q">3×</span>
                    <span>Nem chua rán</span>
                  </li>
                </ul>
                <button className="btn btn-secondary btn-block">
                  <Icon name="play" />
                  Bắt đầu làm
                </button>
              </div>
              <div className="ticket">
                <div className="tk-h">
                  <span className="tk-table">B10</span>
                  <span className="tag s-neutral">Còn 8 phút</span>
                </div>
                <div className="tk-time">Gọi 19:05 · Hạn 19:13</div>
                <ul className="tk-items">
                  <li>
                    <span className="q">1×</span>
                    <span>Ngô chiên bơ</span>
                  </li>
                </ul>
                <button className="btn btn-secondary btn-block">
                  <Icon name="play" />
                  Bắt đầu làm
                </button>
              </div>
              <div className="ticket">
                <div className="tk-h">
                  <span className="tk-table">S07</span>
                  <span className="tag s-neutral">Còn 20 phút</span>
                </div>
                <div className="tk-time">Gọi 19:05 · Hạn 19:25</div>
                <ul className="tk-items">
                  <li>
                    <span className="q">1×</span>
                    <span>Gà rang muối (nửa con)</span>
                  </li>
                </ul>
                <button className="btn btn-secondary btn-block">
                  <Icon name="play" />
                  Bắt đầu làm
                </button>
              </div>
            </div>
          </div>
          <div className="kds-side">
            <h3>Báo hết món</h3>
            <p className="sm muted mt-2">Chạm một lần để báo hết hoặc mở bán lại món do bếp nóng đã báo hết.</p>
            <div className="checklist mt-3">
              <div className="ci">
                <span className="grow b">Nem chua rán</span>
                <span className="tag s-success nodot">Đang bán</span>
              </div>
              <div className="ci">
                <span className="grow b">Ngô chiên bơ</span>
                <span className="tag s-success nodot">Đang bán</span>
              </div>
              <div className="ci">
                <span className="grow b">Gà rang muối</span>
                <span className="tag s-success nodot">Đang bán</span>
              </div>
              <div className="ci">
                <span className="grow b">Lẩu thái hải sản</span>
                <span className="tag s-success nodot">Đang bán</span>
              </div>
              <div className="ci">
                <span className="grow b">Rau muống xào tỏi</span>
                <span className="tag s-danger nodot">Bếp báo hết</span>
              </div>
            </div>
            <button className="btn btn-secondary btn-block mt-3">Mở bán lại Rau muống</button>
            <h3 className="mt-6">Đã xong 5 phút qua</h3>
            <div className="checklist mt-2 sm">
              <div className="ci">
                <span className="grow">B04 · Ngô chiên bơ × 1</span>
                <span className="muted">19:03</span>
              </div>
              <div className="ci">
                <span className="grow">B08 · Nem chua rán × 2</span>
                <span className="muted">19:01</span>
              </div>
            </div>
            <p className="hint mt-3">
              Màn bếp không hiện giá bán. Bấm Đã xong thì phục vụ khu vực được báo mang món ra.
            </p>
          </div>
        </div>
      </div>
    </>
  );
}
