import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-10.html */
export const meta = { screen: "F1.5.10", time: "11:40" };

export default function ScreenF1_5_10() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Chương trình giảm giá</h1>
          <p className="ctx">
            Tự áp khi hóa đơn đủ điều kiện; mỗi hóa đơn tối đa một ưu đãi, chọn mức có lợi nhất cho khách
          </p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm chương trình
          </button>
        </div>
      </header>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li on">
              <div className="t1">
                KM-11 Giảm 5% món ăn <span className="tag s-success">Đang chạy</span>
              </div>
              <div className="t2">Hóa đơn từ 1.000.000 đ · 01/10–31/12/2026</div>
            </div>
            <div className="li">
              <div className="t1">
                KM-12 Bia hơi giờ vàng <span className="tag s-info">Sắp chạy</span>
              </div>
              <div className="t2">−3.000 đ/cốc 16:00–18:00 · từ 01/12/2026</div>
            </div>
            <div className="li">
              <div className="t1 muted">
                KM-09 Mừng Quốc khánh <span className="tag s-neutral">Đã kết thúc</span>
              </div>
              <div className="t2">Giảm 10% · 01–03/09/2026</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h2>KM-11 · Giảm 5% món ăn cho hóa đơn từ 1.000.000 đ</h2>
              <span className="tag s-success">Đang chạy</span>
            </div>
            <div className="card-b">
              <div className="fs">
                <div className="fs-t">Điều kiện</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Tổng tạm tính tối thiểu <span className="req">*</span>
                  </label>
                  <div className="input num">1.000.000 đ</div>
                  <span className="hint">Xét trên cả order, kể cả khi tách hóa đơn.</span>
                </div>
                <div className="field c6">
                  <label>Khung giờ áp dụng</label>
                  <div className="select">Cả ngày</div>
                </div>
              </div>
              <div className="fs mt-6">
                <div className="fs-t">Mức giảm</div>
              </div>
              <div className="form-grid">
                <div className="field c4">
                  <label>
                    Loại <span className="req">*</span>
                  </label>
                  <div className="seg">
                    <span className="on">Phần trăm</span>
                    <span>Số tiền</span>
                  </div>
                </div>
                <div className="field c4">
                  <label>
                    Mức <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input num">5</div>
                    <span className="sm muted">%</span>
                  </div>
                </div>
                <div className="field c4">
                  <label>Giảm tối đa</label>
                  <div className="input num">
                    <span className="ph-t">Không giới hạn</span>
                  </div>
                </div>
              </div>
              <div className="fs mt-6">
                <div className="fs-t">Phạm vi món</div>
              </div>
              <div className="chips">
                <span className="chip on">Mồi nhậu</span>
                <span className="chip on">Nướng</span>
                <span className="chip on">Lẩu</span>
                <span className="chip on">Hải sản</span>
                <span className="chip on">Rau – cơm</span>
                <span className="chip">Bia &amp; đồ uống</span>
                <span className="chip">Khác</span>
              </div>
              <div className="fs mt-6">
                <div className="fs-t">Thời gian hiệu lực</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Từ <span className="req">*</span>
                  </label>
                  <div className="input">01/10/2026 06:00</div>
                </div>
                <div className="field c6">
                  <label>
                    Đến <span className="req">*</span>
                  </label>
                  <div className="input">31/12/2026 05:59</div>
                </div>
              </div>
              <div className="banner mt-4">
                <Icon name="calculator" />
                <div className="grow">
                  Áp thử hóa đơn B05: món ăn 640.000 đ trên tạm tính 1.050.000 đ → giảm 32.000 đ. Phí decor không áp
                  giảm giá.
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Kết thúc sớm</button>
              <span className="grow" />
              <button className="btn btn-primary">Lưu chương trình</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
