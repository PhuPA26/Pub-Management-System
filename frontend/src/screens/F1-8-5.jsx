import { useState } from "react";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-5.html.
   Ba tab của khách tại bàn: thực đơn, món đã gọi, gọi thanh toán (YC-KQ-07).
   Khi có backend: món đã gọi lấy từ order của bàn; gọi thanh toán gửi thông báo cho phục vụ khu và thu ngân. */
export const meta = { screen: "F1.8.5", frame: "qr", table: "Bàn B05" };

/* Order bàn B05 (khớp F1.2.2): [món, số lượng, trạng thái] */
const DA_GOI = [
  ["Bia Hà Nội chai 450 ml", 24, "Đã phục vụ"],
  ["Khăn lạnh", 4, "Đã phục vụ"],
  ["Đá viên", 2, "Đã phục vụ"],
  ["Lẩu thái hải sản", 1, "Đã phục vụ"],
  ["Gà rang muối (nửa con)", 1, "Đã phục vụ"],
  ["Nem chua rán", 2, "Đã phục vụ"],
  ["Ngô chiên bơ", 1, "Đã phục vụ"],
  ["Ngô chiên bơ", 1, "Đã hủy"],
  ["Coca-Cola lon", 2, "Chờ xác nhận"],
];
const TAG = { "Đã phục vụ": "s-neutral", "Đã hủy": "s-danger", "Chờ xác nhận": "s-warning" };

export default function ScreenF1_8_5() {
  const [tab, setTab] = useState("thuc-don");
  const [goiTT, setGoiTT] = useState(false);
  const tabProps = (k) => ({ href: "#" + k, className: tab === k ? "on" : undefined, onClick: (e) => { e.preventDefault(); setTab(k); } });
  return (
    <>
      <div className="qr-wrap">
        <div className="qr-body">
          {tab === "da-goi" && (
            <>
              <h2>Món đã gọi</h2>
              <div className="sm muted">Bàn B05 · món chờ xác nhận chưa tính vào tạm tính</div>
              <div className="checklist">
                {DA_GOI.map(([n, q, tt], i) => (
                  <div className="ci" key={n + i}>
                    <span className={"grow" + (tt === "Đã hủy" ? " muted strike" : "")}><b>{n}</b> × {q}</span>
                    <span className={"tag " + TAG[tt]}>{tt}</span>
                  </div>
                ))}
              </div>
              <div className="row between">
                <span className="muted">Tạm tính (giá đã gồm thuế)</span>
                <b>1.104.000 đ</b>
              </div>
            </>
          )}
          {tab === "thanh-toan" && (
            <>
              <h2>Gọi thanh toán</h2>
              <div className="row between">
                <span className="muted">Tạm tính</span>
                <b>1.104.000 đ</b>
              </div>
              <p className="sm muted">
                Hóa đơn chính thức do thu ngân lập, đã áp chương trình giảm giá hoặc voucher có lợi nhất cho bạn. Coca-Cola lon × 2
                đang chờ xác nhận sẽ được tính nếu phục vụ xác nhận.
              </p>
              {goiTT ? (
                <div className="banner b-success">
                  <Icon name="check-circle-2" />
                  <div className="grow">
                    Đã báo phục vụ khu Tầng 1 và thu ngân. Nhân viên sẽ mang hóa đơn đến bàn.{" "}
                    <a href="#" onClick={(e) => { e.preventDefault(); setGoiTT(false); }}>Hủy yêu cầu</a>
                  </div>
                </div>
              ) : (
                <button className="btn btn-primary btn-block btn-lg" onClick={() => setGoiTT(true)}>
                  <Icon name="bell-ring" />
                  Gọi nhân viên thanh toán
                </button>
              )}
            </>
          )}
          {tab === "thuc-don" && (<>
          <div className="row between">
            <div>
              <h2>Thực đơn</h2>
              <div className="sm muted">Món gọi sẽ được phục vụ khu Tầng 1 xác nhận rồi chuyển bếp</div>
            </div>
          </div>
          <div className="banner b-warning">
            <Icon name="hourglass" />
            <div className="grow">
              <b>Coca-Cola lon × 2</b> đang chờ phục vụ xác nhận (gửi 20:36). Quán đã giữ hàng cho bạn.{" "}
              <a href="#">Hủy món này</a>
            </div>
          </div>
          <div className="chips scroll">
            <span className="chip on">Bán chạy</span>
            <span className="chip">Bia và đồ uống</span>
            <span className="chip">Mồi nhậu</span>
            <span className="chip">Nướng</span>
            <span className="chip">Lẩu</span>
            <span className="chip">Hải sản</span>
          </div>
          <h3>Bán chạy</h3>
          <p className="sm muted mt-2">Món ăn</p>
          <div className="dish">
            <div
              className="ph img"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1626082927389-6cd097cdc6ec?w=200&q=60&auto=format&fit=crop')",
              }}
            >
              <span className="rank">1</span>
            </div>
            <div className="grow">
              <div className="nm">Nem chua rán</div>
              <div className="pr">65.000 đ / đĩa</div>
              <div className="why">
                <Icon name="trending-up" />
                Top 1 món ăn 30 ngày qua
              </div>
            </div>
            <span className="btn-icon sm add">
              <Icon name="plus" />
            </span>
          </div>
          <div className="dish">
            <div
              className="ph img"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1562967914-608f82629710?w=200&q=60&auto=format&fit=crop')",
              }}
            >
              <span className="rank">2</span>
            </div>
            <div className="grow">
              <div className="nm">Ngô chiên bơ</div>
              <div className="pr">50.000 đ / đĩa</div>
              <div className="why">
                <Icon name="trending-up" />
                Top 2 món ăn 30 ngày qua
              </div>
            </div>
            <span className="btn-icon sm add">
              <Icon name="plus" />
            </span>
          </div>
          <div className="dish">
            <div
              className="ph img"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1558030006-450675393462?w=200&q=60&auto=format&fit=crop')",
              }}
            >
              <span className="rank">3</span>
            </div>
            <div className="grow">
              <div className="nm">Ba chỉ nướng</div>
              <div className="pr">120.000 đ / đĩa</div>
              <div className="why">
                <Icon name="trending-up" />
                Top 3 món ăn 30 ngày qua
              </div>
            </div>
            <span className="btn-icon sm add">
              <Icon name="plus" />
            </span>
          </div>
          <div className="dish">
            <div
              className="ph img"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1559847844-5315695dadae?w=200&q=60&auto=format&fit=crop')",
              }}
            >
              <span className="rank">4</span>
            </div>
            <div className="grow">
              <div className="nm">Lẩu thái hải sản</div>
              <div className="pr">280.000 đ / nồi</div>
              <div className="why">
                <Icon name="award" />
                Bán chạy nhất nhóm Lẩu
              </div>
            </div>
            <span className="btn-icon sm add">
              <Icon name="plus" />
            </span>
          </div>
          <div className="dish">
            <div
              className="ph img"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1569058242253-92a9c755a0ec?w=200&q=60&auto=format&fit=crop')",
              }}
            >
              <span className="rank">5</span>
            </div>
            <div className="grow">
              <div className="nm">Gà rang muối (nửa con)</div>
              <div className="pr">180.000 đ / đĩa</div>
              <div className="why">
                <Icon name="users" />
                Cứ 10 bàn có 3 bàn gọi
              </div>
            </div>
            <span className="btn-icon sm add">
              <Icon name="plus" />
            </span>
          </div>
          <div className="dish off">
            <div
              className="ph img"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1544025162-d76694265947?w=200&q=60&auto=format&fit=crop')",
              }}
            >
              <span className="rank">6</span>
            </div>
            <div className="grow">
              <div className="nm">
                Mực nướng sa tế <span className="tag s-danger nodot">Hết món</span>
              </div>
              <div className="pr">150.000 đ / đĩa</div>
              <div className="why">
                <Icon name="users" />
                Cứ 10 bàn có 2 bàn gọi
              </div>
            </div>
          </div>
          <p className="sm muted mt-4">Bia và đồ uống</p>
          <div className="dish">
            <div
              className="ph img"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1608270586620-248524c67de9?w=200&q=60&auto=format&fit=crop')",
              }}
            >
              <span className="rank">1</span>
            </div>
            <div className="grow">
              <div className="nm">Bia hơi</div>
              <div className="pr">15.000 đ / cốc</div>
              <div className="why">
                <Icon name="trending-up" />
                Top 1 đồ uống 30 ngày qua
              </div>
            </div>
            <span className="btn-icon sm add">
              <Icon name="plus" />
            </span>
          </div>
          <div className="dish">
            <div
              className="ph img"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1600788886242-5c96aabe3757?w=200&q=60&auto=format&fit=crop')",
              }}
            >
              <span className="rank">2</span>
            </div>
            <div className="grow">
              <div className="nm">Bia Hà Nội chai 450 ml</div>
              <div className="pr">18.000 đ / chai</div>
              <div className="why">
                <Icon name="trending-up" />
                Top 2 đồ uống 30 ngày qua
              </div>
            </div>
            <span className="btn-icon sm add">
              <Icon name="plus" />
            </span>
          </div>
          </>)}
        </div>
        <div className="qr-dock">
          <div className="qr-cart">
            <span>Tạm tính 1.104.000 đ</span>
            <span className="sm" style={{ opacity: ".85" }}>
              + 40.000 đ chờ xác nhận
            </span>
          </div>
          <div className="qr-tabs">
            <a {...tabProps("thuc-don")}>
              <Icon name="book-open" />
              Thực đơn
            </a>{" "}
            <a {...tabProps("da-goi")}>
              <Icon name="list-checks" />
              Món đã gọi
            </a>{" "}
            <a {...tabProps("thanh-toan")}>
              <Icon name="receipt" />
              Gọi thanh toán
            </a>
          </div>
        </div>
      </div>
    </>
  );
}
