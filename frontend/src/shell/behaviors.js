import { useEffect } from "react";
import { useLocation } from "react-router-dom";

/* Bảng vừa khung: ô mặc định một dòng; bảng rộng hơn khung thì cho các cột chữ dài nhất xuống dòng,
   lần lượt tới khi vừa. Chỉ cột mô tả được xuống dòng; cột tên, mã (cột đầu, chữ đậm) và cột số
   luôn một dòng. Vẫn chưa vừa thì bảng cuộn ngang trong khung của nó. */
export function fitTables() {
  document.querySelectorAll(".tbl-wrap").forEach((tw) => {
    const t = tw.querySelector("table");
    if (!t) return;
    t.querySelectorAll(".autowrap").forEach((c) => c.classList.remove("autowrap"));
    if (tw.scrollWidth <= tw.clientWidth + 1) return;
    const rows = [...t.querySelectorAll("tbody tr")];
    const cols = [];
    const n = t.rows.length ? t.rows[0].cells.length : 0;
    for (let i = 0; i < n; i++) {
      let max = 0, num = false, key = i === 0;
      rows.forEach((r) => {
        const c = r.cells[i];
        if (!c || c.colSpan > 1) return;
        if (c.classList.contains("num")) num = true;
        if (c.classList.contains("b")) key = true;
        max = Math.max(max, c.textContent.replace(/\s+/g, " ").trim().length);
      });
      if (!num && !key && max > 12) cols.push({ i, max });
    }
    cols.sort((a, b) => b.max - a.max);
    for (let k = 0; k < cols.length && tw.scrollWidth > tw.clientWidth + 1; k++) {
      rows.forEach((r) => { const c = r.cells[cols[k].i]; if (c && c.colSpan === 1) c.classList.add("autowrap"); });
    }
  });
}

/* Hành vi chung của mọi trang, thay cho phần cuối shell.js */
export function useGlobalBehaviors() {
  const loc = useLocation();

  // Đổi trang: cuộn lên đầu, hoặc tới phần tử #id nếu đường dẫn có neo
  useEffect(() => {
    const id = decodeURIComponent(loc.hash.slice(1));
    const t = setTimeout(() => {
      const el = id && document.getElementById(id);
      if (el) el.scrollIntoView();
      else window.scrollTo(0, 0);
    }, 0);
    return () => clearTimeout(t);
  }, [loc.pathname, loc.hash]);

  // Vừa bảng sau mỗi lần đổi trang (đợi màn tải xong)
  useEffect(() => {
    const t = setTimeout(fitTables, 60);
    return () => clearTimeout(t);
  }, [loc.pathname]);

  useEffect(() => {
    let timer;
    const onResize = () => { clearTimeout(timer); timer = setTimeout(fitTables, 120); };
    const onClick = (e) => {
      if (e.target.closest && e.target.closest(".tab, .tabs, .seg")) setTimeout(fitTables, 30);
      // Hộp thoại: nút X và nút phụ ở chân hộp thoại đóng hộp thoại
      const x = e.target.closest && e.target.closest(".modal-h [aria-label='Đóng'], .modal-h svg, .modal-f .btn-text");
      if (x) { const ov = x.closest(".overlay"); if (ov) ov.style.display = "none"; }
    };
    window.addEventListener("resize", onResize);
    document.addEventListener("click", onClick);
    (document.fonts ? document.fonts.ready : Promise.resolve()).then(fitTables);
    return () => { window.removeEventListener("resize", onResize); document.removeEventListener("click", onClick); };
  }, []);
}
