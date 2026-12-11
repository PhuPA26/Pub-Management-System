import { Icon, CtxLine } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-2.html */
export const meta = { screen: "F1.1.2", time: "18:20" };

export default function ScreenF1_1_2() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Đặt bàn và danh sách chờ</h1>
          <p className="ctx">
            <CtxLine extra="Bàn thường tầng 1 và sân" />
          </p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Lập phiếu đặt bàn
          </button>
          <button className="btn btn-secondary">
            <Icon name="user-round-plus" />
            Thêm vào danh sách chờ
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="tabs" style={{ border: "0" }}>
          <span className="tab on">
            Đặt bàn hôm nay <span className="n">6</span>
          </span>
          <span className="tab">
            Yêu cầu online <span className="badge">1</span>
          </span>
          <span className="tab">
            Danh sách chờ <span className="n">2</span>
          </span>
          <span className="tab">Ngày khác</span>
        </div>
        <span className="grow" />
        <div className="select">14/11/2026</div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="list-h">Theo giờ hẹn</div>
            <div className="li on">
              <div className="t1">
                20:00 · Chị Linh <span className="tag s-warning">Chờ xác nhận</span>
              </div>
              <div className="t2">6 khách · Tầng 1 · đặt online lúc 18:12</div>
            </div>
            <div className="li">
              <div className="t1">
                19:15 · Anh Quang <span className="tag s-info">Chờ đến</span>
              </div>
              <div className="t2">6 khách · giữ B09 · gọi điện</div>
            </div>
            <div className="li">
              <div className="t1">
                19:30 · Chị Thảo <span className="tag s-info">Chờ đến</span>
              </div>
              <div className="t2">8 khách · giữ S04 + S05 (ghép) · Zalo</div>
            </div>
            <div className="li">
              <div className="t1">
                20:30 · Anh Bình <span className="tag s-info">Chờ đến</span>
              </div>
              <div className="t2">4 khách · giữ B13 · tại quầy</div>
            </div>
            <div className="li">
              <div className="t1">
                18:00 · Anh Tú <span className="tag s-success">Đã nhận bàn</span>
              </div>
              <div className="t2">4 khách · B06</div>
            </div>
            <div className="li">
              <div className="t1 muted">
                17:30 · Chị Hà <span className="tag s-neutral red-t">Không đến</span>
              </div>
              <div className="t2">2 khách · nhả B03 lúc 17:45 (quá 15 phút)</div>
            </div>
            <div className="list-h">Danh sách chờ (hết bàn hợp số khách)</div>
            <div className="li">
              <div className="t1">
                1 · Anh Khoa <span className="muted sm">chờ 12 phút</span>
              </div>
              <div className="t2">8 khách · sân · 09xx xxx 233</div>
            </div>
            <div className="li">
              <div className="t1">
                2 · Nhóm chị Vy <span className="muted sm">chờ 4 phút</span>
              </div>
              <div className="t2">5 khách · tầng 1 · 09xx xxx 871</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div>
                <div className="breadcrumb">
                  Đặt bàn › <b>DB-20261114-018</b>
                </div>
                <h2 className="mt-2">Yêu cầu đặt bàn online của chị Linh</h2>
              </div>
              <span className="tag s-warning">Chờ xác nhận</span>
            </div>
            <div className="card-b">
              <div className="banner b-info">
                <Icon name="smartphone" />
                <div className="grow">
                  Khách gửi từ app lúc 18:12. Xác nhận hoặc từ chối thì khách nhận thông báo ngay trên app.
                </div>
              </div>
              <div className="form-grid mt-4">
                <div className="field c4">
                  <label>
                    Tên khách <span className="req">*</span>
                  </label>
                  <div className="input">Nguyễn Thùy Linh</div>
                </div>
                <div className="field c4">
                  <label>
                    Số điện thoại <span className="req">*</span>
                  </label>
                  <div className="input">09xx xxx 406</div>
                  <span className="hint">Hiện che một phần để bảo vệ thông tin khách.</span>
                </div>
                <div className="field c4">
                  <label>Nguồn</label>
                  <div className="select">Đặt online trên web</div>
                </div>
                <div className="field c4">
                  <label>
                    Ngày hẹn <span className="req">*</span>
                  </label>
                  <div className="input">14/11/2026</div>
                </div>
                <div className="field c4">
                  <label>
                    Giờ hẹn <span className="req">*</span>
                  </label>
                  <div className="select">20:00</div>
                </div>
                <div className="field c4">
                  <label>
                    Số khách <span className="req">*</span>
                  </label>
                  <span className="stepper">
                    <span>−</span>
                    <b>6</b>
                    <span>+</span>
                  </span>
                </div>
                <div className="field c12">
                  <label>Ghi chú của khách</label>
                  <div className="textarea">Sinh nhật bạn, xin bàn gần điều hòa.</div>
                </div>
              </div>
              <div className="fs mt-6">
                <div className="fs-t">Chọn bàn giữ cho khách</div>
              </div>
              <div className="tables">
                <div className="tcard t-free sel">
                  <div className="code">B14</div>
                  <div className="seat">6 chỗ</div>
                  <span className="tag s-success">Trống 19:00–22:00</span>
                </div>
                <div className="tcard t-free">
                  <div className="code">B05</div>
                  <div className="seat">6 chỗ</div>
                  <span className="tag s-success">Trống</span>
                  <div className="meta muted">Gần cửa ra vào</div>
                </div>
                <div className="tcard t-booked dim">
                  <div className="code">B09</div>
                  <div className="seat">6 chỗ</div>
                  <span className="tag s-info">Đã đặt 19:15</span>
                  <div className="meta danger-t">Trùng khung 2 giờ</div>
                </div>
              </div>
              <p className="errmsg mt-2">
                <Icon name="ban" />
                B09 đã có đặt 19:15, trùng khung 2 giờ nên không chọn được.
              </p>
              <div className="field mt-4">
                <label>
                  Lý do từ chối <span className="opt">(bắt buộc khi từ chối)</span>
                </label>
                <div className="textarea">
                  <span className="ph-t">Ví dụ: tầng 1 kín bàn 20:00, mời khách chọn sân</span>
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-danger-o">Từ chối yêu cầu</button>
              <span className="grow" />
              <button className="btn btn-text">Hủy đặt bàn</button>
              <button className="btn btn-primary">
                <Icon name="check" />
                Xác nhận và giữ bàn B14
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
