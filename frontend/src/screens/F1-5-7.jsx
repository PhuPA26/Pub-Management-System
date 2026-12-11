import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-7.html */
export const meta = { screen: "F1.5.7", persona: "tnA", day: "Thứ Ba 10/11/2026", time: "15:05" };

export default function ScreenF1_5_7() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu thu cọc › <b>TC-20261110-01</b>
          </div>
          <h1 className="mt-2">Phiếu thu cọc decor</h1>
          <p className="ctx">Tiền cọc chưa tính doanh thu cho tới khi tiệc thanh toán</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Nháp</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="card-b">
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Đặt phòng VIP <span className="req">*</span>
                  </label>
                  <div className="select">DP-20261110-07 · P02 · 15/11 19:00 · anh Huy</div>
                </div>
                <div className="field c6">
                  <label>Yêu cầu decor</label>
                  <div className="input" style={{ background: "var(--bg)" }}>
                    YCD-20261110-07 · Sinh nhật ·{" "}
                    <span className="tag s-warning" style={{ marginLeft: "6px" }}>
                      Chờ cọc
                    </span>
                  </div>
                </div>
                <div className="field c4">
                  <label>Phí decor</label>
                  <div className="input num" style={{ background: "var(--bg)" }}>
                    900.000 đ
                  </div>
                </div>
                <div className="field c4">
                  <label>
                    Tiền cọc 50% <span className="req">*</span>
                  </label>
                  <div className="input num" style={{ background: "var(--bg)" }}>
                    450.000 đ
                  </div>
                  <span className="hint">Tự tính, không sửa tay.</span>
                </div>
                <div className="field c4">
                  <label>Hạn cọc</label>
                  <div className="input" style={{ background: "var(--bg)" }}>
                    14:20 11/11/2026
                  </div>
                  <span className="hint success-t">Còn 23 giờ 15 phút</span>
                </div>
                <div className="field c6">
                  <label>
                    Phương thức <span className="req">*</span>
                  </label>
                  <div className="seg">
                    <span>Tiền mặt</span>
                    <span className="on">Chuyển khoản</span>
                    <span>Thẻ</span>
                  </div>
                </div>
                <div className="field c6">
                  <label>
                    Mã giao dịch <span className="req">*</span>
                  </label>
                  <div className="input focus">FT26314-7781</div>
                  <span className="hint">Nội dung chuyển khoản: DP20261110-07</span>
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Hủy</button>
              <button className="btn btn-primary">
                <Icon name="check" />
                Thu cọc 450.000 đ
              </button>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <h3>Sau khi thu cọc</h3>
              <div className="checklist mt-2 sm">
                <div className="ci">
                  <span className="tag s-info">Đang giữ</span>
                  <span className="grow">Phiếu cọc, chưa là doanh thu</span>
                </div>
                <div className="ci">
                  <span className="tag s-info">Đã xác nhận</span>
                  <span className="grow">Yêu cầu decor YCD-20261110-07</span>
                </div>
                <div className="ci">
                  <span className="tag s-info">Đã đặt</span>
                  <span className="grow">Phòng P02 tối 15/11</span>
                </div>
                <div className="ci">
                  <Icon name="package-search" />
                  <span className="grow">Hệ thống kiểm tra tồn vật tư cho ngày tiệc, báo thủ kho nếu thiếu</span>
                </div>
              </div>
              <p className="hint mt-3">Cọc thu bằng chuyển khoản cộng vào dòng chuyển khoản khi chốt ca.</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
