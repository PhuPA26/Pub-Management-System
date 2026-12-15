import { useState } from "react";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-2-1.html */
export const meta = { screen: "F1.2.1", bell: "5", day: "Thứ Bảy 14/11/2026", time: "19:06" };

export default function ScreenF1_2_1() {
  /* B02 chỉ sang Chờ thanh toán khi phục vụ bấm Báo thu ngân; B07 về Trống khi Dọn xong */
  const [baoTN, setBaoTN] = useState(false);
  const [donXong, setDonXong] = useState(false);
  const soTB = 5 - (baoTN ? 1 : 0) - (donXong ? 1 : 0);
  return (
    <>
      <div className="tab-body">
        <div className="grid pv-grid" style={{ gridTemplateColumns: "1fr 380px", alignItems: "start" }}>
          <div>
            <div className="row between">
              <h1>Bàn trong khu vực</h1>
              <div className="chips">
                <span className="chip on">
                  Tầng 1 <span className="n">16</span>
                </span>
                <span className="chip">
                  Chỉ bàn có việc <span className="n">4</span>
                </span>
              </div>
            </div>
            <p className="sm muted mt-2">Chỉ hiện bàn thuộc khu được giao trong ca theo lịch ca.</p>
            <div className="tables mt-4">
              <div className="tcard t-serving">
                <div className="code">B01</div>
                <div className="seat">3 khách · 1 giờ 11 phút</div>
                <span className="tag s-brand">Đang phục vụ</span>
              </div>
              <div className={"tcard " + (baoTN ? "t-pay" : "t-serving")}>
                <div className="code">B02</div>
                <div className="seat">4 khách</div>
                {baoTN ? <span className="tag s-warning">Chờ thanh toán</span> : <span className="tag s-brand">Đang phục vụ</span>}
                <div className="meta warning-t b">{baoTN ? "Đã báo thu ngân" : "Khách gọi thanh toán"}</div>
              </div>
              <div className="tcard t-serving">
                <div className="code">B03</div>
                <div className="seat">4 khách</div>
                <span className="tag s-brand">Đang phục vụ</span>
              </div>
              <div className="tcard t-serving">
                <div className="code">B04</div>
                <div className="seat">5 khách</div>
                <span className="tag s-brand">Đang phục vụ</span>
              </div>
              <div className="tcard t-serving sel">
                <div className="code">B05</div>
                <div className="seat">4 khách · 24 phút</div>
                <span className="tag s-brand">Đang phục vụ</span>
                <div className="meta success-t b">1 món đã xong</div>
              </div>
              <div className="tcard t-serving">
                <div className="code">B06</div>
                <div className="seat">5 khách</div>
                <span className="tag s-brand">Đang phục vụ</span>
              </div>
              <div className={"tcard " + (donXong ? "t-free" : "t-clean")}>
                <div className="code">B07</div>
                <div className="seat">{donXong ? "4 chỗ" : "—"}</div>
                {donXong ? <span className="tag s-success">Trống</span> : <span className="tag s-neutral">Chờ dọn</span>}
              </div>
              <div className="tcard t-serving">
                <div className="code">B08</div>
                <div className="seat">4 khách</div>
                <span className="tag s-brand">Đang phục vụ</span>
              </div>
              <div className="tcard t-free">
                <div className="code">B09</div>
                <div className="seat">6 chỗ</div>
                <span className="tag s-success">Trống</span>
                <div className="meta info-t b">Có đặt 19:15</div>
              </div>
              <div className="tcard t-serving">
                <div className="code">B10</div>
                <div className="seat">4 khách</div>
                <span className="tag s-brand">Đang phục vụ</span>
              </div>
              <div className="tcard t-serving">
                <div className="code">B11</div>
                <div className="seat">2 khách</div>
                <span className="tag s-brand">Đang phục vụ</span>
                <div className="meta warning-t b">2 dòng QR chờ</div>
              </div>
              <div className="tcard t-serving">
                <div className="code">B12</div>
                <div className="seat">4 khách · mới</div>
                <span className="tag s-brand">Đang phục vụ</span>
                <div className="meta info-t b">Vừa xếp 19:04</div>
              </div>
              <div className="tcard t-booked">
                <div className="code">B13</div>
                <div className="seat">4 chỗ</div>
                <span className="tag s-info">Đã đặt</span>
                <div className="meta muted">Hẹn 20:30</div>
              </div>
              <div className="tcard t-free">
                <div className="code">B14</div>
                <div className="seat">6 chỗ</div>
                <span className="tag s-success">Trống</span>
                <div className="meta info-t b">Giữ cho chị Linh 20:00</div>
              </div>
              <div className="tcard t-serving">
                <div className="code">B15</div>
                <div className="seat">4 khách</div>
                <span className="tag s-brand">Đang phục vụ</span>
              </div>
              <div className="tcard t-free">
                <div className="code">B16</div>
                <div className="seat">4 chỗ</div>
                <span className="tag s-success">Trống</span>
              </div>
            </div>
            <div className="card mt-4">
              <div className="card-b row between">
                <div>
                  <h3>B05 · 4 khách</h3>
                  <div className="sm muted">Vào 18:42</div>
                  <div className="sm muted">Order OD-20261114-031 · 6 dòng · tạm tính 1.054.000 đ</div>
                </div>
                <div className="row">
                  <button className="btn btn-secondary">
                    <Icon name="receipt" />
                    Yêu cầu thanh toán
                  </button>
                  <button className="btn btn-primary btn-lg">
                    <Icon name="clipboard-list" />
                    Mở order B05
                  </button>
                </div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Thông báo</h3>
              <span className="badge">{soTB}</span>
            </div>
            <div className="card-b" style={{ paddingTop: "8px" }}>
              <div className="checklist">
                <div className="ci">
                  <Icon name="chef-hat" className="success-t" />
                  <div className="grow">
                    <b>B05 · Gà rang muối đã xong</b>
                    <div className="cap muted">19:06 · bếp nóng</div>
                  </div>
                  <button className="btn btn-secondary btn-sm">Bưng ra</button>
                </div>
                <div className="ci">
                  <Icon name="user-plus" className="info-t" />
                  <div className="grow">
                    <b>B12 · bàn mới, 4 khách</b>
                    <div className="cap muted">19:04 · Đặng Thu Hằng xếp</div>
                  </div>
                  <button className="btn btn-secondary btn-sm">Mở order</button>
                </div>
                <div className="ci">
                  <Icon name="qr-code" className="warning-t" />
                  <div className="grow">
                    <b>B11 · 2 dòng gọi qua QR chờ xác nhận</b>
                    <div className="cap muted">19:03 · còn 2 phút trước khi báo quản lý ca</div>
                  </div>
                  <button className="btn btn-secondary btn-sm">Xem</button>
                </div>
                {!baoTN && (<div className="ci">
                  <Icon name="hand" className="warning-t" />
                  <div className="grow">
                    <b>B02 · khách bấm gọi thanh toán</b>
                    <div className="cap muted">19:01 · từ QR tại bàn</div>
                  </div>
                  <button className="btn btn-secondary btn-sm" onClick={() => setBaoTN(true)}>Báo thu ngân</button>
                </div>)}
                {!donXong && (<div className="ci">
                  <Icon name="sparkles" className="muted" />
                  <div className="grow">
                    <b>B07 · khách đã về</b>
                    <div className="cap muted">Bàn Chờ dọn</div>
                  </div>
                  <button className="btn btn-secondary btn-sm" onClick={() => setDonXong(true)}>Dọn xong</button>
                </div>)}
              </div>
              <p className="hint mt-2">
                "Yêu cầu thanh toán" chuyển bàn sang Chờ thanh toán. "Dọn xong" đưa bàn về Trống; nếu danh sách chờ còn
                khách, thu ngân phụ trách bàn được báo ngay.
              </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
