import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-3-2.html */
export const meta = { screen: "F1.3.2", time: "11:30" };

export default function ScreenF1_3_2() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Món</h1>
          <p className="ctx">58 món · 55 đang kinh doanh · giá bán sửa qua phiếu ban hành giá</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm món
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <div className="input">
            <span className="ph-t">Tìm tên hoặc mã món</span>
          </div>
        </div>
        <div className="chips">
          <span className="chip on">Tất cả</span>
          <span className="chip">Bia &amp; đồ uống</span>
          <span className="chip">Mồi nhậu</span>
          <span className="chip">Nướng</span>
          <span className="chip">Lẩu</span>
          <span className="chip">Hải sản</span>
          <span className="chip">Rau – cơm</span>
          <span className="chip">
            Ngừng kinh doanh <span className="n">3</span>
          </span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li">
              <div className="t1">
                M012 Nem chua rán <span className="sm">65.000 đ</span>
              </div>
              <div className="t2">Mồi nhậu · bếp · 10 phút</div>
            </div>
            <div className="li">
              <div className="t1">
                M015 Ngô chiên bơ <span className="sm">50.000 đ</span>
              </div>
              <div className="t2">Mồi nhậu · bếp · 8 phút</div>
            </div>
            <div className="li on">
              <div className="t1">
                M021 Gà rang muối (nửa con) <span className="sm">180.000 đ</span>
              </div>
              <div className="t2">Mồi nhậu · bếp · 20 phút</div>
            </div>
            <div className="li">
              <div className="t1">
                M030 Ba chỉ nướng <span className="sm">120.000 đ</span>
              </div>
              <div className="t2">Nướng · bếp nướng · 14 phút</div>
            </div>
            <div className="li">
              <div className="t1">
                M034 Mực nướng sa tế <span className="sm">150.000 đ</span>
              </div>
              <div className="t2">Nướng · bếp nướng · 8 phút</div>
            </div>
            <div className="li">
              <div className="t1">
                M041 Lẩu thái hải sản <span className="sm">280.000 đ</span>
              </div>
              <div className="t2">Lẩu · bếp · 12 phút</div>
            </div>
            <div className="li">
              <div className="t1">
                D001 Bia Hà Nội chai 450 ml <span className="sm">18.000 đ</span>
              </div>
              <div className="t2">Bia &amp; đồ uống · bar · 3 phút</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div>
                <h2>Gà rang muối (nửa con)</h2>
                <div className="muted sm">M021 · tạo 05/01/2025</div>
              </div>
              <span className="tag s-success nodot">Đang kinh doanh</span>
            </div>
            <div className="card-b">
              <div className="banner b-info">
                <Icon name="chef-hat" />
                <div className="grow">
                  <b>Bếp trưởng đề xuất</b> thời gian chuẩn 22 phút (hiện 20 phút): giờ cao điểm trễ 6 lần ngày 14/11.
                </div>
                <button className="btn btn-secondary btn-sm">Áp dụng 22 phút</button>
                <button className="btn btn-text btn-sm">Bỏ qua</button>
              </div>
              <div className="form-grid mt-4">
                <div className="field c6">
                  <label>
                    Tên món <span className="req">*</span>
                  </label>
                  <div className="input">Gà rang muối (nửa con)</div>
                </div>
                <div className="field c3">
                  <label>
                    Mã món <span className="req">*</span>
                  </label>
                  <div className="input">M021</div>
                </div>
                <div className="field c3">
                  <label>
                    Nhóm món <span className="req">*</span>
                  </label>
                  <div className="select">Mồi nhậu</div>
                </div>
                <div className="field c3">
                  <label>
                    Đơn vị bán <span className="req">*</span>
                  </label>
                  <div className="select">Đĩa</div>
                </div>
                <div className="field c3">
                  <label>
                    Trạm chế biến <span className="req">*</span>
                  </label>
                  <div className="select">Bếp</div>
                </div>
                <div className="field c3">
                  <label>
                    Thời gian chuẩn <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input num">20</div>
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Hạn ra món = giờ gọi + thời gian chuẩn.</span>
                </div>
                <div className="field c3">
                  <label>Giá bán hiện hành</label>
                  <div className="input num" style={{ background: "var(--bg)" }}>
                    180.000 đ
                  </div>
                  <Link className="cap" to="/man-hinh/F1-3-3">
                    Đổi giá qua phiếu ban hành giá →
                  </Link>
                </div>
                <div className="field c12">
                  <label>
                    Mô tả cho khách <span className="opt">(không bắt buộc)</span>
                  </label>
                  <div className="textarea">
                    Gà ta chặt miếng, rang muối hạt và lá chanh, giòn da, chấm muối tiêu chanh.
                  </div>
                </div>
                <div className="field c4">
                  <label>Ảnh món</label>
                  <div className="row">
                    <span className="thumb">
                      <Icon name="image" />
                    </span>
                    <button className="btn btn-text btn-sm">Đổi ảnh</button>
                  </div>
                </div>
                <div className="field c4">
                  <label>Ngừng kinh doanh</label>
                  <div className="row">
                    <span className="toggle" />
                    <span className="sm muted">Ẩn khỏi thực đơn, không xóa</span>
                  </div>
                </div>
                <div className="field c4">
                  <label>Ẩn khỏi Bán chạy</label>
                  <div className="row">
                    <span className="toggle" />
                    <span className="sm muted">Chỉ chủ quán</span>
                  </div>
                </div>
              </div>
              <p className="hint mt-3">
                Định mức nguyên liệu của món sửa ở màn <Link to="/man-hinh/F1-3-4">Định mức món</Link> (bếp trưởng lập,
                chủ quán duyệt).
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Hủy thay đổi</button>
              <button className="btn btn-primary">Lưu món</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
