import { Link } from "react-router-dom";
import { Icon } from "../shell";
import "./ThucDon.css";

/* Chuyển từ docs/ui/giao-dien/thuc-don.html */
export const meta = { frame: "site" };

export default function ThucDon() {
  return (
    <>
      <section
        className="page-hero"
        style={{
          backgroundImage:
            "url('https://images.unsplash.com/photo-1606787366850-de6330128bfc?w=1800&q=70&auto=format&fit=crop')",
        }}
      >
        <div className="site-in">
          <div className="eyebrow" style={{ color: "var(--accent-500)" }}>
            Thực đơn
          </div>
          <h1>Mồi ngon, bia tươi, giá niêm yết</h1>
          <p>
            Giá đã gồm thuế. Phòng VIP phụ thu 10% trên tiền món sau giảm giá (không tính phí trang trí); ngày lễ có phụ thu theo thông báo của quán. Món hết trong
            ngày hiện "Hết món".
          </p>
          <div className="row mt-6" style={{ gap: "12px", flexWrap: "wrap" }}>
            <Link className="btn btn-primary btn-lg" to="/man-hinh/F1-8-4">
              <Icon name="calendar-check" />
              Đặt bàn
            </Link>
          </div>
          {/* Gọi món tại bàn chỉ mở qua mã QR dán trên từng bàn (QT-KQ-08), không có lối vào chung cho mọi bàn */}
          <p className="row mt-4" style={{ gap: "8px" }}>
            <Icon name="qr-code" />
            Đang ngồi tại quán? Quét mã QR dán trên bàn để gọi món.
          </p>
        </div>
      </section>
      <nav className="menu-tabs">
        <div className="site-in">
          <a className="on" href="#ban-chay">
            Bán chạy
          </a>
          <a href="#moi-nhau">Mồi nhậu</a>
          <a href="#nuong">Nướng</a>
          <a href="#lau">Lẩu</a>
          <a href="#hai-san">Hải sản</a>
          <a href="#rau-com">Rau – cơm</a>
          <a href="#do-uong">Bia và đồ uống</a>
        </div>
      </nav>
      <div className="site-in">
        <section className="menu-sec" id="ban-chay">
          <h2>
            Bán chạy <span>30 ngày qua</span>
          </h2>
          <div className="best">
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1626082927389-6cd097cdc6ec?w=600&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Top 1 món ăn</span>
              </div>
              <div className="fc-b">
                <h3>Nem chua rán</h3>
                <div className="fc-f">
                  <span className="price">65.000 đ</span>
                  <span className="muted sm">/ đĩa</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1562967914-608f82629710?w=600&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Top 2 món ăn</span>
              </div>
              <div className="fc-b">
                <h3>Ngô chiên bơ</h3>
                <div className="fc-f">
                  <span className="price">50.000 đ</span>
                  <span className="muted sm">/ đĩa</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1558030006-450675393462?w=600&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Top 3 món ăn</span>
              </div>
              <div className="fc-b">
                <h3>Ba chỉ nướng</h3>
                <div className="fc-f">
                  <span className="price">120.000 đ</span>
                  <span className="muted sm">/ đĩa</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1559847844-5315695dadae?w=600&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Bán chạy nhất nhóm Lẩu</span>
              </div>
              <div className="fc-b">
                <h3>Lẩu thái hải sản</h3>
                <div className="fc-f">
                  <span className="price">280.000 đ</span>
                  <span className="muted sm">/ nồi</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1569058242253-92a9c755a0ec?w=600&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Cứ 10 bàn có 3 bàn gọi</span>
              </div>
              <div className="fc-b">
                <h3>Gà rang muối (nửa con)</h3>
                <div className="fc-f">
                  <span className="price">180.000 đ</span>
                  <span className="muted sm">/ đĩa</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1544025162-d76694265947?w=600&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Cứ 10 bàn có 2 bàn gọi</span>
              </div>
              <div className="fc-b">
                <h3>Mực nướng sa tế</h3>
                <div className="fc-f">
                  <span className="price">150.000 đ</span>
                  <span className="muted sm">/ đĩa</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1608270586620-248524c67de9?w=600&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Top 1 đồ uống</span>
              </div>
              <div className="fc-b">
                <h3>Bia hơi</h3>
                <div className="fc-f">
                  <span className="price">15.000 đ</span>
                  <span className="muted sm">/ cốc</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1600788886242-5c96aabe3757?w=600&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Top 2 đồ uống</span>
              </div>
              <div className="fc-b">
                <h3>Bia Hà Nội chai 450 ml</h3>
                <div className="fc-f">
                  <span className="price">18.000 đ</span>
                  <span className="muted sm">/ chai</span>
                </div>
              </div>
            </article>
          </div>
        </section>
        <section className="menu-sec" id="moi-nhau">
          <h2>Mồi nhậu</h2>
          <div className="items">
            <div className="item">
              <div>
                <div className="nm">
                  Nem chua rán
                  <span className="tag s-warning nodot">Bán chạy</span>
                </div>
                <div className="ds">Nem chua chiên giòn, tương ớt, dưa chuột</div>
              </div>
              <span className="dots-l" />
              <span className="pr">65.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">
                  Ngô chiên bơ
                  <span className="tag s-warning nodot">Bán chạy</span>
                </div>
                <div className="ds">Ngô ngọt chiên bơ, hành phi</div>
              </div>
              <span className="dots-l" />
              <span className="pr">50.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">
                  Gà rang muối (nửa con)
                  <span className="tag s-warning nodot">Bán chạy</span>
                </div>
                <div className="ds">Gà ta rang muối lá chanh</div>
              </div>
              <span className="dots-l" />
              <span className="pr">180.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">Đậu phụ tẩm hành</div>
                <div className="ds">Đậu phụ rán chấm mắm tôm hoặc tẩm hành</div>
              </div>
              <span className="dots-l" />
              <span className="pr">45.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">Lạc rang tỏi</div>
                <div className="ds">Lạc rang tỏi ớt giòn tan</div>
              </div>
              <span className="dots-l" />
              <span className="pr">30.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">Khoai tây chiên</div>
                <div className="ds">Khoai tây chiên lắc phô mai</div>
              </div>
              <span className="dots-l" />
              <span className="pr">45.000</span>
            </div>
          </div>
        </section>
        <section className="menu-sec" id="nuong">
          <h2>Nướng</h2>
          <div className="items">
            <div className="item">
              <div>
                <div className="nm">
                  Ba chỉ nướng
                  <span className="tag s-warning nodot">Bán chạy</span>
                </div>
                <div className="ds">Ba chỉ ướp mắc khén, rau rừng</div>
              </div>
              <span className="dots-l" />
              <span className="pr">120.000</span>
            </div>
            <div className="item out">
              <div>
                <div className="nm">
                  Mực nướng sa tế
                  <span className="tag s-danger nodot">Hết món</span>
                </div>
                <div className="ds">Mực ống tươi trong ngày</div>
              </div>
              <span className="dots-l" />
              <span className="pr">150.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">Tôm sú nướng muối ớt</div>
                <div className="ds">Tôm sú size lớn nướng muối ớt xanh</div>
              </div>
              <span className="dots-l" />
              <span className="pr">190.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">Sụn gà nướng</div>
                <div className="ds">Sụn gà nướng mật ong</div>
              </div>
              <span className="dots-l" />
              <span className="pr">95.000</span>
            </div>
          </div>
        </section>
        <section className="menu-sec" id="lau">
          <h2>Lẩu</h2>
          <div className="items">
            <div className="item">
              <div>
                <div className="nm">
                  Lẩu thái hải sản
                  <span className="tag s-warning nodot">Bán chạy</span>
                </div>
                <div className="ds">Tôm, mực, nghêu, nấm, rau · nồi 4 người</div>
              </div>
              <span className="dots-l" />
              <span className="pr">280.000</span>
            </div>
            <div className="item out">
              <div>
                <div className="nm">
                  Lẩu riêu cua
                  <span className="tag s-danger nodot">Hết món</span>
                </div>
                <div className="ds">Riêu cua đồng, bắp bò, đậu rán · nồi 4 người</div>
              </div>
              <span className="dots-l" />
              <span className="pr">320.000</span>
            </div>
          </div>
        </section>
        <section className="menu-sec" id="hai-san">
          <h2>Hải sản</h2>
          <div className="items">
            <div className="item">
              <div>
                <div className="nm">Nghêu hấp sả</div>
                <div className="ds">Nghêu hấp sả ớt, lá chanh</div>
              </div>
              <span className="dots-l" />
              <span className="pr">85.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">Ốc hương xào bơ tỏi</div>
                <div className="ds">Ốc hương xào bơ tỏi thơm béo</div>
              </div>
              <span className="dots-l" />
              <span className="pr">160.000</span>
            </div>
          </div>
        </section>
        <section className="menu-sec" id="rau-com">
          <h2>Rau – cơm</h2>
          <div className="items">
            <div className="item out">
              <div>
                <div className="nm">
                  Rau muống xào tỏi
                  <span className="tag s-danger nodot">Hết món</span>
                </div>
              </div>
              <span className="dots-l" />
              <span className="pr">45.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">Cơm rang dưa bò</div>
              </div>
              <span className="dots-l" />
              <span className="pr">85.000</span>
            </div>
          </div>
        </section>
        <section className="menu-sec" id="do-uong">
          <h2>Bia và đồ uống</h2>
          <div className="items">
            <div className="item">
              <div>
                <div className="nm">
                  Bia hơi
                  <span className="tag s-warning nodot">Bán chạy</span>
                </div>
                <div className="ds">Cốc vại 500 ml</div>
              </div>
              <span className="dots-l" />
              <span className="pr">15.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">
                  Bia Hà Nội chai 450 ml
                  <span className="tag s-warning nodot">Bán chạy</span>
                </div>
              </div>
              <span className="dots-l" />
              <span className="pr">18.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">Coca-Cola lon</div>
              </div>
              <span className="dots-l" />
              <span className="pr">20.000</span>
            </div>
            <div className="item">
              <div>
                <div className="nm">Trà đá</div>
              </div>
              <span className="dots-l" />
              <span className="pr">5.000</span>
            </div>
          </div>
        </section>
        <div className="banner note-bar">
          <Icon name="info" />
          <div className="grow">
            Đã uống rượu bia, không lái xe. Quán hỗ trợ gọi taxi và dịch vụ lái hộ đưa khách về tận nhà.
          </div>
        </div>
      </div>
    </>
  );
}
