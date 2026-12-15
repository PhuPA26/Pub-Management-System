import { useState } from "react";
import { Link } from "react-router-dom";
import { Icon } from "../shell";
import { screenPath } from "../data/bfd";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-2-2.html */
export const meta = { screen: "F1.2.2", bell: "2", day: "Thứ Bảy 14/11/2026", time: "20:38" };

export default function ScreenF1_2_2() {
  /* Dòng Lạc rang tỏi: nhap → cho-lam (đã gửi, bếp chưa nhận) → huy (Hủy món khi còn Chờ làm) */
  const [lac, setLac] = useState("nhap");
  return (
    <>
      <div
        className="grid pv-grid"
        style={{ gridTemplateColumns: "minmax(0,1fr) clamp(380px, 33vw, 460px)", gap: "0", alignItems: "stretch" }}
      >
        <div className="tab-body" style={{ borderRight: "1px solid var(--border)" }}>
          <div className="row">
            <Link className="btn btn-text" to={screenPath("F1.2.1")}>
              <Icon name="arrow-left" />
              Bàn
            </Link>
            <h2 className="grow">Thực đơn</h2>
            <div className="search" style={{ width: "260px" }}>
              <Icon name="search" />
              <input className="input" placeholder="Tìm món" />
            </div>
          </div>
          <div className="chips scroll mt-3">
            <span className="chip">Tất cả</span>
            <span className="chip on">Bán chạy</span>
            <span className="chip">Bia và đồ uống</span>
            <span className="chip">Mồi nhậu</span>
            <span className="chip">Nướng</span>
            <span className="chip">Lẩu</span>
            <span className="chip">Hải sản</span>
            <span className="chip">Rau – cơm</span>
          </div>
          <div
            className="grid mt-4"
            style={{ gap: "12px", gridTemplateColumns: "repeat(auto-fill,minmax(340px,1fr))" }}
          >
            <div className="dish">
              <div className="ph">
                <Icon name="utensils" />
              </div>
              <div>
                <div className="nm">Nem chua rán</div>
                <div className="pr">65.000 đ / đĩa</div>
                <div className="left">Còn 18 phần</div>
              </div>
              <span className="btn-icon add">+</span>
            </div>
            <div className="dish">
              <div className="ph">
                <Icon name="utensils" />
              </div>
              <div>
                <div className="nm">Ngô chiên bơ</div>
                <div className="pr">50.000 đ / đĩa</div>
                <div className="left">Còn 14 phần</div>
              </div>
              <span className="btn-icon add">+</span>
            </div>
            <div className="dish">
              <div className="ph">
                <Icon name="flame" />
              </div>
              <div>
                <div className="nm">Ba chỉ nướng</div>
                <div className="pr">120.000 đ / đĩa</div>
                <div className="left">Còn 6 phần</div>
              </div>
              <span className="btn-icon add">+</span>
            </div>
            <div className="dish">
              <div className="ph">
                <Icon name="soup" />
              </div>
              <div>
                <div className="nm">Lẩu thái hải sản</div>
                <div className="pr">280.000 đ / nồi</div>
                <div className="left">Còn 4 phần</div>
              </div>
              <span className="btn-icon add">+</span>
            </div>
            <div className="dish">
              <div className="ph">
                <Icon name="drumstick" />
              </div>
              <div>
                <div className="nm">Gà rang muối (nửa con)</div>
                <div className="pr">180.000 đ / đĩa</div>
                <div className="left">Còn 3 phần</div>
              </div>
              <span className="btn-icon add">+</span>
            </div>
            <div className="dish off">
              <div className="ph">
                <Icon name="fish" />
              </div>
              <div>
                <div className="nm">
                  Mực nướng sa tế <span className="tag s-danger nodot">Hết món</span>
                </div>
                <div className="pr">150.000 đ / đĩa</div>
                <div className="left">Còn 0 phần · từ 20:31</div>
              </div>
              <span className="btn-icon add" style={{ opacity: ".4" }}>
                +
              </span>
            </div>
            <div className="dish">
              <div className="ph">
                <Icon name="beer" />
              </div>
              <div>
                <div className="nm">Bia hơi</div>
                <div className="pr">15.000 đ / cốc</div>
                <div className="left">Còn 96 phần</div>
              </div>
              <span className="btn-icon add">+</span>
            </div>
            <div className="dish">
              <div className="ph">
                <Icon name="beer" />
              </div>
              <div>
                <div className="nm">Bia Hà Nội chai 450 ml</div>
                <div className="pr">18.000 đ / chai</div>
                <div className="left">Còn 120 phần</div>
              </div>
              <span className="btn-icon add">+</span>
            </div>
          </div>
          <p className="hint mt-3">
            Số phần còn bán = tồn khả dụng ÷ định mức; tồn khả dụng = tồn sổ sách − lượng đang giữ. Không hiện giá vốn.
          </p>
        </div>
        <div style={{ display: "flex", flexDirection: "column", background: "var(--surface)" }}>
          <div style={{ padding: "16px 20px", borderBottom: "1px solid var(--border)" }}>
            <div className="row between">
              <h2>B05 · 4 khách</h2>
              <span className="tag s-brand">Đang phục vụ</span>
            </div>
            <div className="sm muted">Order OD-20261114-031 · vào 18:42</div>
          </div>
          <div style={{ padding: "8px 20px", flex: "1" }}>
            <div className="list-h" style={{ margin: "0 -20px" }}>
              Khách gọi qua QR · 20:36
            </div>
            <div
              className="ci row"
              style={{ background: "var(--warning-bg)", margin: "0 -20px", padding: "12px 20px" }}
            >
              <div className="grow">
                <b>Coca-Cola lon × 2</b>
                <div className="cap">
                  <span className="tag s-warning">Chờ xác nhận</span> đã giữ tồn
                </div>
              </div>
              <button className="btn btn-danger-o btn-sm">Từ chối</button>
              <button className="btn btn-secondary btn-sm">Xác nhận</button>
            </div>
            <div className="list-h" style={{ margin: "0 -20px" }}>
              Món đã gửi
            </div>
            <div className="checklist">
              <div className="ci">
                <div className="grow">
                  <b>Bia Hà Nội chai × 24</b>
                  <div className="cap muted">18:44 · bar</div>
                </div>
                <span className="tag s-neutral">Đã phục vụ</span>
                <button className="btn btn-text btn-sm">Trả lại</button>
              </div>
              <div className="ci">
                <div className="grow">
                  <b>Khăn lạnh × 4</b>
                  <div className="cap muted">18:44 · bar</div>
                </div>
                <span className="tag s-neutral">Đã phục vụ</span>
              </div>
              <div className="ci">
                <div className="grow">
                  <b>Đá viên × 2</b>
                  <div className="cap muted">18:44 · bar</div>
                </div>
                <span className="tag s-neutral">Đã phục vụ</span>
              </div>
              <div className="ci">
                <div className="grow">
                  <b>Lẩu thái hải sản × 1</b>
                  <div className="cap muted">18:45 · ít cay</div>
                </div>
                <span className="tag s-neutral">Đã phục vụ</span>
              </div>
              <div className="ci">
                <div className="grow">
                  <b>Gà rang muối (nửa con) × 1</b>
                  <div className="cap muted">18:45 · bếp nóng</div>
                </div>
                <span className="tag s-neutral">Đã phục vụ</span>
              </div>
              <div className="ci">
                <div className="grow">
                  <b>Nem chua rán × 2</b>
                  <div className="cap muted">18:45 · bếp nóng</div>
                </div>
                <span className="tag s-neutral">Đã phục vụ</span>
              </div>
              <div className="ci">
                <div className="grow">
                  <b>Ngô chiên bơ × 1</b>
                  <div className="cap muted">19:55</div>
                </div>
                <span className="tag s-neutral">Đã phục vụ</span>
              </div>
              <div className="ci">
                <div className="grow muted">
                  <b className="strike">Ngô chiên bơ × 1</b>
                  <div className="cap">20:10 · khách gọi trùng · Đỗ Minh Tuấn duyệt 20:22</div>
                </div>
                <span className="tag s-danger">Hủy sau chế biến</span>
              </div>
              {lac === "cho-lam" && (
                <div className="ci">
                  <div className="grow">
                    <b>Lạc rang tỏi × 1</b>
                    <div className="cap muted">20:38 · bếp · hạn ra món 20:43</div>
                  </div>
                  <span className="tag s-info">Chờ làm</span>
                  <button className="btn btn-danger-o btn-sm" onClick={() => setLac("huy")}>Hủy món</button>
                </div>
              )}
              {lac === "huy" && (
                <div className="ci">
                  <div className="grow muted">
                    <b className="strike">Lạc rang tỏi × 1</b>
                    <div className="cap">20:38 · hủy khi bếp chưa nhận, không cần duyệt, trả lượng giữ tồn</div>
                  </div>
                  <span className="tag s-neutral">Đã hủy</span>
                </div>
              )}
            </div>
            <p className="hint">
              Dòng Chờ làm: Hủy món. Dòng Đang làm, Đã xong: Đề nghị hủy kèm lý do. Dòng Đã xong: Đã phục vụ khi bưng
              ra.
            </p>
            <div className="list-h" style={{ margin: "0 -20px" }}>
              Chưa gửi
            </div>
            {lac === "nhap" && (
              <div
                className="ci row"
                style={{ background: "var(--accent-100)", margin: "0 -20px", padding: "12px 20px" }}
              >
                <div className="grow">
                  <b>Lạc rang tỏi</b>
                  <input className="input sm mt-2" placeholder="Thêm ghi chú" aria-label="Ghi chú món Lạc rang tỏi" />
                </div>
                <span className="stepper sm">
                  <span>−</span>
                  <b>1</b>
                  <span>+</span>
                </span>
              </div>
            )}
            <div className="ci row" style={{ background: "var(--danger-bg)", margin: "0 -20px", padding: "12px 20px" }}>
              <div className="grow">
                <b>Mực nướng sa tế</b>
                <div className="errmsg">
                  <Icon name="alert-circle" />
                  Đã hết, còn 0 phần – bỏ dòng hoặc chọn món khác.
                </div>
              </div>
              <button className="btn btn-text btn-sm">Bỏ dòng</button>
            </div>
          </div>
          <div style={{ padding: "16px 20px", borderTop: "1px solid var(--border)" }}>
            <div className="row between sm">
              <span className="muted">Tạm tính (giá đã gồm thuế)</span>
              <b>1.104.000 đ</b>
            </div>
            <button className="btn btn-primary btn-block btn-lg mt-3" disabled={lac !== "nhap"} onClick={() => setLac("cho-lam")}>
              <Icon name="send" />
              {lac === "nhap" ? "Gửi bếp/bar (1 món)" : "Không còn món chưa gửi"}
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
