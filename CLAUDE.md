# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

The coursework project (bài tập lớn HTTTQL, 2-person group) for a **pub management information system** (hệ thống thông tin quản lý quán nhậu). The repo is in the **survey phase**: it holds mostly Vietnamese Markdown documents. Everything is written in Vietnamese, and new content should be too.

The only code is `frontend/`, a React (Vite) port of the static UI mockup in `docs/ui/giao-dien`: one component per BFD leaf in `frontend/src/screens/F1-x-y.jsx`, the page frame in `frontend/src/shell/`, and an API layer in `frontend/src/api/` that serves mock data until a backend exists. Run it with `npm install` then `npm run dev` inside `frontend/`; `npm run build` is the only check (no lint or tests). See `frontend/README.md`.

The document structure deliberately copies the survey of the group's earlier project, https://github.com/CAMEL1204/Kindergarten-Management-System (`docs/survey/`). When you're unsure how a section should look, follow that repo's pattern.

Work happens directly on `main` and is pushed to `origin` (https://github.com/PhuPA26/Pub-Management-System). Commit messages are ASCII without diacritics, in the form `docs(survey): <mo ta>`.

## Document architecture

- `docs/survey/README.md` is the hub, and most edits ripple into it. Its sections:
  - problem statement and system value
  - survey info and the form appendix (§1)
  - list of business processes and their owners (§2)
  - glossary (§3)
  - subsystem split rules (§4)
  - per-subsystem "Có / Không có" tables (§5): Quản lý, Phục vụ, Bếp và bar, Thu ngân, Kho, Khách hàng (§5.6), then đối tượng ngoài hệ thống (§5.7)
  - shared-data ownership tables (§6)
  - process × subsystem matrix with T/D/X (§7)
  - BFD `F1.0`–`F1.8`, use cases `UC-xx`, and cross-member rules (§8)
  - scope (§9)
  - NFRs (§10)
- `docs/survey/bfd-phan-ra-chuc-nang.md` is the detailed BFD. Each leaf `F1.x.y` is exactly one form/screen (not one use case); approvals of a whole document happen on that document's form, line-level approvals get their own queue screen, and automatic processing is listed separately, not as leaves. README §8.1 lists the same leaves; keep both in sync.
- `docs/survey/00-tong-quan-quan-nhau.md` is the business overview: scale, business model, staff structure, positions and duties.
- `docs/survey/01`–`05-*.md` are the business processes ("nghiệp vụ", NV01–NV05). Each follows the same template:
  1. Mục đích
  2. Đối tượng
  3. Quy trình hiện tại (step tables, mermaid diagram, "Câu hỏi xác minh")
  4. Dữ liệu đầu vào
  5. Dữ liệu đầu ra
  6. Biểu mẫu
  7. Quy tắc nghiệp vụ
  8. Hạn chế
  9. Yêu cầu
- NV01 and NV05 are the exceptions: they insert a §4 "Quy trình thiết kế lại *(đề xuất)*" with a table mapping each limitation to its fix, so their later sections shift by one (limitations sit inside §3).
- In the rule tables, the `Loại` column is `Hiện trạng`, `Hiện trạng có bổ sung` or `Đề xuất`. Always keep the current state ("hiện trạng", the paper-based process) separate from the redesigned flow.
- Ownership: TV1 has NV01 (bàn và gọi món) and NV02 (thực đơn và kho). TV2 has NV03 (hóa đơn và thanh toán), NV04 (nhân viên và báo cáo) and NV05 (khách hàng thân thiết, BFD branch F1.8). Each member owns 4 BFD branches.
- The checklist requires:
  - ≥6 level-2 BFD branches, with each member owning ≥3
  - ≥8 use cases, with each member owning ≥4
  - ≥4 complex transactions
  - ≥2 TV1↔TV2 cross flows or rules
- Keep these counts satisfied when you add or remove items.

### ID schemes

- Rules: `QT-<area>-<nn>`. Requirements: `YC-<area>-<nn>`. The areas are `BG` (bàn/gọi món), `TD` (thực đơn), `KH` (kho), `HD` (hóa đơn), `NV` (nhân viên), `BC` (báo cáo), `KQ` (khách quen / khách hàng thân thiết; `KH` is already kho).
- Other IDs: BFD leaves `F1.x.y`, use cases `UC-nn`, NFRs `NFR-nn`, form references such as `BG-01`, `KH-05`, `HD-04`.
- IDs are cited across files. Before adding a new ID, grep for the highest one in use (for example `QT-KH-1`, `UC-1`). Don't renumber existing IDs.

### Simulated scenario and forms

`docs/survey/forms/mau-06` is a separate VIP-party scenario (deposit taken 10/11, party on 15/11/2026), kept off 14/11 so it doesn't change the invariants below. `docs/survey/forms/mau-01`…`mau-05` share one fictional scenario: Quán nhậu Sông Quê, business day **14/11/2026**, table **B05**. Their numbers reconcile with each other, so a change in one form usually needs matching changes in the others and in the overview. Key invariants:

- **B05 bill:** subtotal 1.050.000, discount 32.000, total 1.018.000, paid as 500.000 cash + 518.000 transfer.
- **Daily totals:** net revenue 48.650.000, made up of 19.200.000 cash + 26.950.000 transfer + 2.500.000 card. Shift B is short 20.000 at closing.
- **Beer:** 186 bottles of Bia Hà Nội sold. Opening stock 240, received 120, 2 broken, 172 counted. Squid ran out at 20:31.
- **Staff:** 23 people, including 3 cashiers.

## Design decisions already made with the user

When editing, don't undo these.

- **Table booking (QT-BG-01):**
  - Ordinary tables (tầng 1, sân) are assigned only by the cashier in the "phụ trách bàn" role. VIP rooms P01–P04 are assigned only by the shift manager (quản lý ca).
  - Shift B separates the table cashier from the payment cashier. In shift A, one cashier does both.
  - Concurrency is avoided by giving each table exactly one person with the right to assign it, not by technical locking.
- **Ordering:**
  - Waiters order on an app. Each order line is checked against available stock (tồn khả dụng = book stock − amounts held, QT-KH-06) and holds that stock when sent.
  - Lines go straight to the kitchen/bar screen with a serve-by time (hạn ra món = order time + standard prep time). Lines turn yellow at 80% of the prep time and red when overdue (QT-BG-09). Serving times feed the report QT-BC-05.
- **Stock types:**
  - Fresh same-day goods (hàng tươi trong ngày) have no expiry tracking. Leftovers are written off at end of day, so their opening stock is always 0 (QT-KH-11).
  - Goods kept across days (hàng có hạn sử dụng) are tracked by lot with an expiry date and issued first-expiry-first-out. They raise near-expiry warnings, and expired lots are locked and written off (QT-KH-07…10).
- **VIP decor (QT-BG-10…12, QT-HD-09):**
  - Decor requests attach only to advance bookings of VIP rooms. Packages are Cơ bản, Sinh nhật and Sự kiện, each with a minimum lead time.
  - The deposit is 50% of the decor fee. It is fully refunded if the booking is cancelled 24 hours or more ahead; otherwise the pub keeps it.
  - Decoration must be finished and confirmed by the shift manager 30 minutes before guests arrive.
  - The decor fee appears on the room's bill with no discount and no room surcharge, minus the deposit.
- **Customer accounts and loyalty (NV05, QT-KQ-01…08):**
  - Customers self-register on a mobile web app by phone number and have their own subsystem (Khách hàng), separate from staff accounts. Functions: points, tier, history, voucher wallet, online booking, QR ordering.
  - "Khách quen" means tier Bạc or above, computed from 12-month spend. Loyalty perks go only through vouchers; out-of-programme discounts no longer accept "khách quen" as a reason.
  - A voucher never stacks with a discount programme: each bill gets one offer, whichever is better for the customer (QT-KQ-06, QT-HD-02).
  - Customers only send requests. Online bookings are confirmed and seated by whoever may assign that table type (QT-BG-01). QR-ordered lines are stock-checked and held on send, then wait in `Chờ xác nhận` until the zone waiter confirms them.
- **Stock deduction:** stock is deducted by recipe quantities (định mức) when an invoice is paid (QT-KH-03, QT-HD-06), not when the item is ordered.
