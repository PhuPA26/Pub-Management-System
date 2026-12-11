import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-1.html */
export const meta = { screen: "F1.5.1", time: "21:48" };

export default function ScreenF1_5_1() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Hóa đơn › <b>HD-20261114-0047</b>
          </div>
          <h1 className="mt-2">Hóa đơn bàn B05</h1>
          <p className="ctx">Order OD-20261114-031 · 4 khách · vào 18:42 · phục vụ Trần Văn Nam</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Tạm</span>
          <span className="sm muted">F2 tìm bàn · F9 thanh toán</span>
        </div>
      </header>
      <div className="content">
        <div className="split-3">
          <div className="list">
            <div className="list-h">Bàn chờ thanh toán</div>
            <div className="li on">
              <div className="t1">
                B05 <span className="tag s-warning">Chờ thanh toán</span>
              </div>
              <div className="t2">4 khách · 1.050.000 đ</div>
            </div>
            <div className="li">
              <div className="t1">
                S03 <span className="tag s-warning">Chờ thanh toán</span>
              </div>
              <div className="t2">6 khách · 1.420.000 đ</div>
            </div>
            <div className="li">
              <div className="t1">
                B12 <span className="tag s-warning">Chờ thanh toán</span>
              </div>
              <div className="t2">2 khách · 236.000 đ</div>
            </div>
            <div className="li">
              <div className="t1">
                P01 <span className="tag s-warning">Chờ thanh toán</span>
              </div>
              <div className="t2">10 khách · phòng VIP · 3.000.000 đ</div>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <div className="tbl-wrap">
                <table className="tbl compact">
                  <thead>
                    <tr>
                      <th>Món</th>
                      <th className="num">SL</th>
                      <th className="num">Đơn giá</th>
                      <th className="num">Thành tiền</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>Lẩu thái hải sản</td>
                      <td className="num">1</td>
                      <td className="num">280.000</td>
                      <td className="num">280.000</td>
                    </tr>
                    <tr>
                      <td>Gà rang muối (nửa con)</td>
                      <td className="num">1</td>
                      <td className="num">180.000</td>
                      <td className="num">180.000</td>
                    </tr>
                    <tr>
                      <td>Nem chua rán</td>
                      <td className="num">2</td>
                      <td className="num">65.000</td>
                      <td className="num">130.000</td>
                    </tr>
                    <tr>
                      <td>Ngô chiên bơ</td>
                      <td className="num">1</td>
                      <td className="num">50.000</td>
                      <td className="num">50.000</td>
                    </tr>
                    <tr>
                      <td>
                        Bia Hà Nội chai 450 ml
                        <span className="sub">gọi 24, trả lại 3 chai chưa mở</span>
                      </td>
                      <td className="num">21</td>
                      <td className="num">18.000</td>
                      <td className="num">378.000</td>
                    </tr>
                    <tr>
                      <td>Khăn lạnh</td>
                      <td className="num">4</td>
                      <td className="num">3.000</td>
                      <td className="num">12.000</td>
                    </tr>
                    <tr>
                      <td>Đá viên</td>
                      <td className="num">2</td>
                      <td className="num">10.000</td>
                      <td className="num">20.000</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <p className="hint mt-2">
                Dòng lấy từ order, không thêm bớt món ở đây. Không tính: 1 ngô chiên bơ hủy sau chế biến.
              </p>
              <div className="totals mt-4">
                <div className="ln">
                  <span>Tiền món</span>
                  <span>1.050.000 đ</span>
                </div>
                <div className="ln">
                  <span>Giảm giá · KM-11 giảm 5% món ăn (5% × 640.000)</span>
                  <span>−32.000 đ</span>
                </div>
                <div className="ln">
                  <span>Phụ thu (phòng riêng, ngày lễ)</span>
                  <span>0 đ</span>
                </div>
                <div className="ln">
                  <span>Phí decor · trừ cọc</span>
                  <span className="muted">Không có</span>
                </div>
                <div className="ln big">
                  <span>Tổng phải trả</span>
                  <span>1.018.000 đ</span>
                </div>
                <div className="ln muted cap">
                  <span>Làm tròn đến 1.000 đ · giá đã gồm thuế</span>
                  <span />
                </div>
              </div>
            </div>
          </div>
          <div className="stack">
            <div className="card">
              <div className="card-b stack">
                <h3>Tài khoản khách</h3>
                <div className="row">
                  <div className="input grow">
                    <span className="ph-t">Số điện thoại khách</span>
                  </div>
                  <button className="btn btn-icon" aria-label="Quét QR thành viên">
                    <Icon name="scan-line" />
                  </button>
                </div>
                <p className="sm muted">Chưa gắn tài khoản. Gắn để khách tích điểm và dùng voucher.</p>
                <button className="btn btn-text btn-sm" style={{ alignSelf: "flex-start" }}>
                  <Icon name="user-plus" />
                  Tạo nhanh tài khoản bằng số điện thoại
                </button>
              </div>
            </div>
            <div className="card">
              <div className="card-b stack">
                <h3>Ưu đãi · chỉ 1 ưu đãi</h3>
                <div className="checklist">
                  <div className="ci">
                    <span className="radio on" />
                    <span className="grow">
                      <b>KM-11 · −32.000 đ</b>
                      <br />
                      <span className="cap muted">Tự áp · có lợi nhất cho khách</span>
                    </span>
                  </div>
                  <div className="ci" style={{ opacity: ".5" }}>
                    <span className="radio" />
                    <span className="grow">
                      <b>Voucher của khách</b>
                      <br />
                      <span className="cap muted">Cần gắn tài khoản</span>
                    </span>
                  </div>
                </div>
                <button className="btn btn-text btn-sm" style={{ alignSelf: "flex-start" }}>
                  <Icon name="percent" />
                  Đề nghị giảm giá ngoài chương trình
                </button>
              </div>
            </div>
            <div className="card">
              <div className="card-b stack">
                <button className="btn btn-secondary btn-block">
                  <Icon name="printer" />
                  In hóa đơn tạm 80 mm
                </button>{" "}
                <button className="btn btn-secondary btn-block">
                  <Icon name="split" />
                  Tách hóa đơn
                </button>{" "}
                <button className="btn btn-primary btn-block btn-lg">
                  <Icon name="wallet" />
                  Thanh toán 1.018.000 đ
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
