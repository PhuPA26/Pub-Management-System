/* =========================================================
   Khung trang dùng chung – Sông Quê
   Mỗi file màn hình chỉ chứa nội dung riêng trong <div id="screen">.
   <body data-frame="..."> chọn khung:
     app   (mặc định) hệ thống nội bộ: thanh trên cùng + nút ☰ mở menu
     site  trang ngoài cho khách: đầu trang, chân trang của quán
     qr    gọi món tại bàn bằng mã QR
     kiosk máy chấm công tại quầy
     bare  không khung (trang đăng nhập)
   ========================================================= */
(function () {
  var body = document.body;
  var frame = body.dataset.frame || "app";
  var root = body.dataset.root != null ? body.dataset.root : "../";   /* đường về thư mục giao-dien */
  var scr = root + "man-hinh/";
  var list = window.BFD || [];
  var code = body.dataset.screen;
  var s = list.find(function (x) { return x.c === code; });
  var time = body.dataset.time || "20:31";
  var day = body.dataset.day || "Thứ Bảy 14/11/2026";
  var esc = function (t) { return String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;"); };
  var file = function (c) { return scr + window.bfdFile(c); };
  var initials = function (n) { var p = n.trim().split(/\s+/); return (p.length > 1 ? p[p.length - 2][0] + p[p.length - 1][0] : p[0].slice(0, 2)).toUpperCase(); };
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
    del: function (k) { try { localStorage.removeItem(k); } catch (e) {} }
  };
  var screen = document.getElementById("screen");
  var slot = document.createElement("div");
  while (screen && screen.firstChild) slot.appendChild(screen.firstChild);
  if (screen) screen.remove();

  if (s && frame !== "bare") document.title = s.n + " – Sông Quê";

  var logo = '<span class="logo-mark"><i data-lucide="beer"></i></span><span class="logo-word">Sông Quê</span>';

  /* =========================================================
     Khung hệ thống nội bộ
     ========================================================= */
  if (frame === "app") {
    var pageRole = window.P2R[body.dataset.persona || s.p];
    var role = store.get("sq-role");
    var R = window.ROLES;
    if (!role || !R[role] || R[role].leaves.indexOf(code) < 0) { role = pageRole; store.set("sq-role", role); }
    var r = R[role];
    var persona = window.PERSONAS[body.dataset.persona || s.p];
    var isStation = r.kind === "station";
    var who, dutyTitle = "";
    if (isStation) {
      /* Máy dùng chung: hiện người đang trực máy, đổi được khi giao ca */
      var duty = store.get("sq-duty-" + role) || (role === pageRole && persona ? persona.name : r.who.name);
      (r.crew || []).forEach(function (c) { var p = c.split("|"); if (p[0] === duty) dutyTitle = p[1]; });
      who = { name: duty, shift: role === pageRole && persona ? persona.shift : r.who.shift };
    } else {
      who = role === pageRole ? (persona || r.who) : r.who;
    }
    if (r.dark || s.d === "kds") body.classList.add("theme-dark");
    body.classList.add("is-app");

    /* Menu theo nhóm nghiệp vụ */
    var groups = {};
    r.leaves.forEach(function (c) {
      var g = c.split(".").slice(0, 2).join(".");
      (groups[g] = groups[g] || []).push(c);
    });
    var menu = "";
    Object.keys(window.GROUPS).forEach(function (g) {
      if (!groups[g]) return;
      var G = window.GROUPS[g];
      var items = groups[g].slice().sort(function (a, b) {
        return list.findIndex(function (x) { return x.c === a; }) - list.findIndex(function (x) { return x.c === b; });
      });
      menu += '<div class="dw-g"><div class="dw-gh"><i data-lucide="' + G.ic + '"></i>' + G.n + '</div>' +
        items.map(function (c) {
          var L = list.find(function (x) { return x.c === c; });
          return '<a class="dw-i' + (c === code ? ' on' : '') + '" href="' + file(c) + '">' + esc(L.n) + '</a>';
        }).join("") + '</div>';
    });

    var ctx = (who.shift || "") + (body.dataset.area ? " · Khu " + body.dataset.area : "");
    /* Nút quay lại: mọi màn trừ màn làm việc chính của tài khoản */
    var backTo = null;
    if (code !== r.home) {
      var par = (window.PARENT || {})[code];
      backTo = file(par && r.leaves.indexOf(par) >= 0 && par !== code ? par : r.home);
    }
    var bar = document.createElement("header");
    bar.className = "topbar";
    bar.innerHTML =
      '<button class="tb-btn" id="open-menu" aria-label="Mở menu"><i data-lucide="menu"></i></button>' +
      '<a class="tb-logo" href="' + file(r.home) + '">' + logo + '</a>' +
      '<span class="tb-sep"></span>' +
      (backTo ? '<a class="tb-btn tb-back" href="' + backTo + '" data-back title="Quay lại" aria-label="Quay lại"><i data-lucide="arrow-left"></i></a>' : '') +
      '<span class="tb-page">' + esc(s.n) + '</span>' +
      '<span class="grow"></span>' +
      (ctx ? '<span class="tb-ctx"><i data-lucide="clock-3"></i>' + esc(ctx) + '</span>' : '') +
      '<span class="tb-time">' + esc(day) + ' · <b>' + esc(time) + '</b></span>' +
      '<div class="tb-pop-wrap"><button class="tb-btn" data-pop="noti" aria-label="Thông báo"><i data-lucide="bell"></i>' +
        (r.notes && r.notes.length ? '<span class="badge">' + r.notes.length + '</span>' : '') + '</button>' +
        '<div class="tb-pop" id="pop-noti"><div class="pop-h">Thông báo</div>' +
        (r.notes || []).map(function (n) { return '<div class="pop-i"><i data-lucide="dot"></i>' + esc(n) + '</div>'; }).join("") + '</div></div>' +
      '<div class="tb-pop-wrap"><button class="tb-user" data-pop="user"><span class="avatar">' + initials(who.name) + '</span>' +
        '<span class="tb-who"><b>' + esc(who.name) + '</b><small>' + (isStation ? '<i data-lucide="' + r.icon + '" class="ic-xs"></i>' : '') + esc(r.label) + '</small></span><i data-lucide="chevron-down"></i></button>' +
        '<div class="tb-pop" id="pop-user">' +
          (isStation
            ? '<div class="pop-h">' + esc(r.label) + ' · người trực máy</div>' +
              (r.crew || []).map(function (c) {
                var p = c.split("|");
                return '<a class="pop-i' + (p[0] === who.name ? ' on' : '') + '" href="#" data-duty="' + esc(p[0]) + '"><span class="avatar">' + initials(p[0]) + '</span><span class="grow">' + esc(p[0]) + '<small>' + esc(p[1]) + '</small></span>' + (p[0] === who.name ? '<i data-lucide="check"></i>' : '') + '</a>';
              }).join("") +
              '<div class="pop-sep"></div><a class="pop-i" href="' + file("F1.0.1") + '" data-logout><i data-lucide="lock"></i>Khóa máy và đăng xuất</a>'
            : (r.leaves.indexOf("F1.6.8") >= 0 ? '<a class="pop-i" href="' + file("F1.6.8") + '"><i data-lucide="id-card"></i>Trang cá nhân: lịch ca, công, lỗi</a>' : '') +
              '<a class="pop-i" href="' + file("F1.0.1") + '#doi-mat-khau"><i data-lucide="key-round"></i>Đổi mật khẩu</a>' +
              '<a class="pop-i" href="' + file("F1.0.1") + '" data-logout><i data-lucide="log-out"></i>Đăng xuất</a>') +
        '</div></div>';

    var drawer = document.createElement("aside");
    drawer.className = "drawer-nav";
    drawer.innerHTML =
      '<div class="dw-top"><a class="tb-logo" href="' + file(r.home) + '">' + logo + '</a><button class="tb-btn" id="close-menu" aria-label="Đóng menu"><i data-lucide="x"></i></button></div>' +
      (isStation
        ? '<div class="dw-me"><span class="avatar lg"><i data-lucide="' + r.icon + '"></i></span><div><b>' + esc(r.label) + '</b><small>Người trực: ' + esc(who.name) + (dutyTitle ? ' · ' + esc(dutyTitle) : '') + '</small></div></div>'
        : '<div class="dw-me"><span class="avatar lg">' + initials(who.name) + '</span><div><b>' + esc(who.name) + '</b><small>' + esc(r.label) + (who.shift ? ' · ' + esc(who.shift) : '') + '</small></div></div>') +
      '<div class="dw-search"><i data-lucide="search"></i><input id="dw-q" placeholder="Tìm chức năng"></div>' +
      '<nav class="dw-nav">' + menu + '</nav>' +
      '<div class="dw-foot"><a href="' + file("F1.0.1") + '" data-logout><i data-lucide="' + (isStation ? 'lock' : 'log-out') + '"></i>' + (isStation ? 'Khóa máy và đăng xuất' : 'Đăng xuất') + '</a></div>';
    var scrim = document.createElement("div");
    scrim.className = "scrim";

    slot.className = "app-main" + (r.tablet || s.d === "tablet" ? " tab-app" : "");
    body.prepend(slot); body.prepend(scrim); body.prepend(drawer); body.prepend(bar);

    var open = function () { body.classList.add("menu-open"); setTimeout(function () { var q = document.getElementById("dw-q"); q && q.focus(); }, 150); };
    var close = function () { body.classList.remove("menu-open"); };
    document.getElementById("open-menu").addEventListener("click", open);
    document.getElementById("close-menu").addEventListener("click", close);
    scrim.addEventListener("click", close);
    document.getElementById("dw-q").addEventListener("input", function (e) {
      var q = e.target.value.trim().toLowerCase();
      drawer.querySelectorAll(".dw-g").forEach(function (g) {
        var any = false;
        g.querySelectorAll(".dw-i").forEach(function (a) { var hit = a.textContent.toLowerCase().indexOf(q) >= 0; a.style.display = hit ? "" : "none"; any = any || hit; });
        g.style.display = any ? "" : "none";
      });
    });
    bar.querySelectorAll("[data-pop]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        e.stopPropagation();
        var p = document.getElementById("pop-" + b.dataset.pop), was = p.classList.contains("show");
        document.querySelectorAll(".tb-pop.show").forEach(function (x) { x.classList.remove("show"); });
        if (!was) p.classList.add("show");
      });
    });
    document.addEventListener("click", function () { document.querySelectorAll(".tb-pop.show").forEach(function (x) { x.classList.remove("show"); }); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
    document.querySelectorAll(".tb-pop").forEach(function (p) { p.addEventListener("click", function (e) { e.stopPropagation(); }); });
    bar.querySelectorAll("[data-duty]").forEach(function (a) {
      a.addEventListener("click", function (e) { e.preventDefault(); store.set("sq-duty-" + role, a.dataset.duty); location.reload(); });
    });

    slot.querySelectorAll("[data-ctx]").forEach(function (el) {
      el.textContent = day + " · " + (who.shift || "") + " · " + time + (el.dataset.ctx ? " · " + el.dataset.ctx : "");
    });
  }

  /* =========================================================
     Trang ngoài cho khách
     ========================================================= */
  if (frame === "site" || frame === "qr") {
    body.classList.add("is-site");
    if (body.dataset.member && !store.get("sq-member")) store.set("sq-member", body.dataset.member);
    var member = store.get("sq-member");
    var nav = [
      ["Trang chủ", root + "index.html"],
      ["Thực đơn", root + "thuc-don.html"],
      ["Không gian", root + "index.html#khong-gian"],
      ["Ưu đãi", root + "index.html#thanh-vien"],
      ["Liên hệ", root + "index.html#lien-he"]
    ];
    var here = location.pathname.split("/").pop() || "index.html";
    var head = document.createElement("header");
    head.className = "site-h" + (frame === "qr" ? " is-qr" : "");
    if (frame === "qr") {
      head.innerHTML = '<div class="site-in"><a class="tb-btn" href="' + root + 'index.html" data-back title="Quay lại" aria-label="Quay lại"><i data-lucide="arrow-left"></i></a><a class="site-logo" href="' + root + 'index.html">' + logo + '</a><span class="grow"></span>' +
        '<span class="qr-table"><i data-lucide="armchair"></i>' + esc(body.dataset.table || "Bàn") + '</span></div>';
    } else {
      head.innerHTML =
        '<div class="site-in">' +
          '<button class="tb-btn site-burger" id="site-burger" aria-label="Mở menu"><i data-lucide="menu"></i></button>' +
          '<a class="site-logo" href="' + root + 'index.html">' + logo + '</a>' +
          '<nav class="site-nav">' + nav.map(function (n) { return '<a href="' + n[1] + '"' + (n[1].split("/").pop() === here ? ' class="on"' : '') + '>' + n[0] + '</a>'; }).join("") + '</nav>' +
          '<span class="grow"></span>' +
          '<a class="site-hot" href="tel:0123456789"><i data-lucide="phone-call"></i><span><small>Hotline đặt bàn</small><b>0123 456 789</b></span></a>' +
          '<div class="tb-pop-wrap"><button class="site-login" data-pop="login"><i data-lucide="user-round"></i>' + (member ? esc(member) : "Đăng nhập") + '<i data-lucide="chevron-down"></i></button>' +
            '<div class="tb-pop" id="pop-login">' +
              (member
                ? '<a class="pop-i" href="' + scr + 'F1-8-2.html"><i data-lucide="id-card"></i>Tài khoản của tôi</a><a class="pop-i" href="' + scr + 'F1-8-3.html"><i data-lucide="ticket"></i>Ví voucher</a><a class="pop-i" href="#" data-member-out><i data-lucide="log-out"></i>Đăng xuất</a>'
                : '<a class="pop-i" href="' + scr + 'F1-8-1.html"><i data-lucide="heart-handshake"></i><span>Khách hàng thành viên<small>Tích điểm, nhận voucher</small></span></a>') +
              '<a class="pop-i" href="' + scr + 'F1-0-1.html"><i data-lucide="briefcase"></i><span>Nhân viên quán<small>Đăng nhập hệ thống quản lý</small></span></a>' +
            '</div></div>' +
          '<a class="btn btn-primary site-cta" href="' + scr + 'F1-8-4.html"><i data-lucide="calendar-check"></i>Đặt bàn</a>' +
        '</div>' +
        '<nav class="site-mnav">' + nav.map(function (n) { return '<a href="' + n[1] + '">' + n[0] + '</a>'; }).join("") +
          '<a href="' + scr + 'F1-8-1.html">Thành viên</a><a href="' + scr + 'F1-0-1.html">Nhân viên đăng nhập</a></nav>';
    }
    slot.className = "site-main";
    body.prepend(slot);
    /* Dải quay lại và vị trí trang, trừ trang chủ */
    if (frame === "site" && here !== "index.html") {
      var crumbs = {
        "thuc-don.html": [["Thực đơn"]],
        "F1-8-1.html": [["Thành viên"]],
        "F1-8-2.html": [["Tài khoản của tôi"]],
        "F1-8-3.html": [["Tài khoản của tôi", scr + "F1-8-2.html"], ["Ví voucher"]],
        "F1-8-4.html": [["Đặt bàn"]]
      }[here] || [[s ? s.n : document.title]];
      var backFall = crumbs.length > 1 ? crumbs[crumbs.length - 2][1] : root + "index.html";
      var bb = document.createElement("div");
      bb.className = "site-back";
      bb.innerHTML = '<div class="site-in"><a class="sb-back" href="' + backFall + '" data-back><i data-lucide="arrow-left"></i>Quay lại</a><span class="sb-sep"></span>' +
        '<nav class="breadcrumb"><a href="' + root + 'index.html">Trang chủ</a>' +
        crumbs.map(function (c, i) { return ' › ' + (c[1] && i < crumbs.length - 1 ? '<a href="' + c[1] + '">' + esc(c[0]) + '</a>' : '<b>' + esc(c[0]) + '</b>'); }).join("") + '</nav></div>';
      body.prepend(bb);
    }
    body.prepend(head);
    if (frame === "site" && !body.dataset.nofoot) {
      var foot = document.createElement("footer");
      foot.className = "site-f";
      foot.id = "lien-he";
      foot.innerHTML =
        '<div class="site-in site-f-grid">' +
          '<div><a class="site-logo" href="' + root + 'index.html">' + logo + '</a><p class="mt-3">Bia tươi mát lạnh, mồi ngon đậm vị quê. Nơi anh em tan ca ghé lại, cụng ly và kể chuyện.</p></div>' +
          '<div><h4>Địa chỉ</h4><p>Số 18 đường Ven Sông, phường Bến Quê<br>Mở cửa 10:00 – 24:00 hằng ngày</p></div>' +
          '<div><h4>Đặt bàn</h4><p>Hotline <b>0123 456 789</b><br><a href="' + scr + 'F1-8-4.html">Đặt bàn trực tuyến</a></p></div>' +
          '<div><h4>Khám phá</h4><p><a href="' + root + 'thuc-don.html">Thực đơn</a><br><a href="' + scr + 'F1-8-1.html">Sông Quê Club</a><br><a href="' + scr + 'F1-0-1.html">Nhân viên đăng nhập</a></p></div>' +
        '</div>' +
        '<div class="site-in site-f-bot"><span>© 2026 Quán nhậu Sông Quê</span><span>Đã uống rượu bia, không lái xe. Quán hỗ trợ gọi xe và lái hộ.</span></div>';
      body.appendChild(foot);
    }
    var bg = document.getElementById("site-burger");
    if (bg) bg.addEventListener("click", function () { head.classList.toggle("m-open"); });
    head.querySelectorAll("[data-pop]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        e.stopPropagation();
        var p = document.getElementById("pop-" + b.dataset.pop), was = p.classList.contains("show");
        document.querySelectorAll(".tb-pop.show").forEach(function (x) { x.classList.remove("show"); });
        if (!was) p.classList.add("show");
      });
    });
    document.addEventListener("click", function () { document.querySelectorAll(".tb-pop.show").forEach(function (x) { x.classList.remove("show"); }); });
    head.querySelectorAll("[data-member-out]").forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); store.del("sq-member"); location.href = root + "index.html"; }); });
  }

  /* =========================================================
     Máy chấm công tại quầy
     ========================================================= */
  if (frame === "kiosk") {
    var kb = document.createElement("header");
    kb.className = "topbar";
    kb.innerHTML = '<span class="tb-logo">' + logo + '</span><span class="tb-sep"></span><span class="tb-page">Máy chấm công · Quầy thu ngân</span><span class="grow"></span><span class="tb-time">' + esc(day) + ' · <b>' + esc(time) + '</b></span>' +
      '<a class="tb-btn" href="' + scr + 'F1-0-1.html" title="Thoát máy chấm công" aria-label="Thoát máy chấm công"><i data-lucide="log-out"></i></a>';
    slot.className = "app-main tab-app";
    body.prepend(slot); body.prepend(kb);
    body.classList.add("is-app");
  }

  if (frame === "bare") { body.prepend(slot); }

  /* Quay lại: về trang trước nếu vừa đi từ một trang trong cùng hệ thống, nếu không thì về màn cha trong href */
  document.querySelectorAll("[data-back]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      var ref = "";
      try { ref = document.referrer && new URL(document.referrer).origin === location.origin ? document.referrer : ""; } catch (err) {}
      if (ref && ref.split("#")[0] !== location.href.split("#")[0] && history.length > 1) { e.preventDefault(); history.back(); }
    });
  });

  /* Hộp thoại: nút X và nút phụ ở chân hộp thoại đóng hộp thoại */
  document.addEventListener("click", function (e) {
    var t = e.target.closest && e.target.closest(".modal-h [aria-label='Đóng'], .modal-h svg, .modal-f .btn-text");
    if (!t) return;
    var ov = t.closest(".overlay"); if (ov) ov.style.display = "none";
  });

  /* Đăng xuất: xóa vai đang dùng */
  document.querySelectorAll("[data-logout]").forEach(function (a) { a.addEventListener("click", function () { store.del("sq-role"); }); });

  /* Bảng vừa khung: ô mặc định một dòng; bảng rộng hơn khung thì cho các cột chữ dài nhất xuống dòng, lần lượt tới khi vừa */
  function fitTables() {
    document.querySelectorAll(".tbl-wrap").forEach(function (tw) {
      var t = tw.querySelector("table"); if (!t) return;
      t.querySelectorAll(".autowrap").forEach(function (c) { c.classList.remove("autowrap"); });
      if (tw.scrollWidth <= tw.clientWidth + 1) return;
      var rows = [].slice.call(t.querySelectorAll("tbody tr")), cols = [];
      var n = t.rows.length ? t.rows[0].cells.length : 0;
      for (var i = 0; i < n; i++) {
        var max = 0, num = false, key = i === 0;
        rows.forEach(function (r) { var c = r.cells[i]; if (!c || c.colSpan > 1) return; if (c.classList.contains("num")) num = true; if (c.classList.contains("b")) key = true; max = Math.max(max, c.textContent.replace(/\s+/g, " ").trim().length); });
        if (!num && !key && max > 12) cols.push({ i: i, max: max });
      }
      /* Chỉ cột mô tả được xuống dòng; cột tên, mã (cột đầu, chữ đậm) và cột số luôn một dòng.
         Vẫn chưa vừa thì bảng cuộn ngang trong khung của nó. */
      cols.sort(function (a, b) { return b.max - a.max; });
      for (var k = 0; k < cols.length && tw.scrollWidth > tw.clientWidth + 1; k++) {
        rows.forEach(function (r) { var c = r.cells[cols[k].i]; if (c && c.colSpan === 1) c.classList.add("autowrap"); });
      }
    });
  }
  var fitTimer;
  window.addEventListener("resize", function () { clearTimeout(fitTimer); fitTimer = setTimeout(fitTables, 120); });
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(fitTables);
  window.addEventListener("load", fitTables);
  document.addEventListener("click", function (e) { if (e.target.closest && e.target.closest(".tab, .tabs, .seg")) setTimeout(fitTables, 30); });

  /* Icon Lucide */
  var sc = document.createElement("script");
  sc.src = "https://unpkg.com/lucide@0.460.0/dist/umd/lucide.min.js";
  sc.onload = function () { window.lucide && window.lucide.createIcons(); };
  document.head.appendChild(sc);
})();
