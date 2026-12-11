import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-5.html */
export const meta = { screen: "F1.8.5", frame: "qr", table: "Bàn B05" };

export default function ScreenF1_8_5() {
  return (
    <>
      <div className="qr-wrap">
        <div className="qr-body">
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
        </div>
        <div className="qr-dock">
          <div className="qr-cart">
            <span>Tạm tính 1.104.000 đ</span>
            <span className="sm" style={{ opacity: ".85" }}>
              + 40.000 đ chờ xác nhận
            </span>
          </div>
          <div className="qr-tabs">
            <a className="on">
              <Icon name="book-open" />
              Thực đơn
            </a>{" "}
            <a>
              <Icon name="list-checks" />
              Món đã gọi
            </a>{" "}
            <a>
              <Icon name="receipt" />
              Gọi thanh toán
            </a>
          </div>
        </div>
      </div>
    </>
  );
}
