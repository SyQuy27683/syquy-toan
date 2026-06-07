# Hướng dẫn cài đặt — Bé Học Toán (phiên bản 4)

App = **1 file `index.html`** + **Supabase**. Bản v4 thêm:
- **Lớp 1 → 7** (mỗi lớp **700 câu**: 350 cơ bản, 250 trung bình, 100 nâng cao).
- **Sửa lỗi lệch múi giờ** (lịch không còn hiện "undefined", các ngày Thứ 2–6 đúng chuẩn).
- **Ẩn hoàn toàn mã 903** trên giao diện; thay bằng dòng *"Quên mật khẩu? Báo Tí để lấy mật khẩu"* (903 vẫn hoạt động ngầm).
- **Nút 🏠 Home** ở header (mọi trang) có hộp xác nhận trước khi rời đi.

---

## A. Nếu bạn ĐÃ chạy v3 (nâng cấp v4)
1. **SQL Editor** → chạy **`schema_v4.sql`** (nới lớp 1→7).
2. Chạy lại **`seed_cau_hoi.sql`** (bản 7 lớp, ~4.900 câu).
   - ⚠️ Seed sẽ làm mới bảng câu hỏi và **xoá lịch sử làm bài cũ** (assignments/answers/sessions) để khớp bộ câu mới — **tài khoản học sinh được giữ nguyên**.
   - File ~0,8 MB; nếu SQL Editor báo lớn quá, dùng `psql` hoặc chia 2 phần.

## B. Cài MỚI hoàn toàn — chạy lần lượt
`schema.sql` → `schema_v2.sql` → `schema_v3.sql` → `schema_v4.sql` → `seed_cau_hoi.sql`

## C. Kết nối ứng dụng
**Project Settings → API**: copy **Project URL** + **anon key**, dán vào 2 dòng đầu phần `<script>` của `index.html`:
```js
const SUPABASE_URL      = "https://YOUR-PROJECT.supabase.co";
const SUPABASE_ANON_KEY = "YOUR-ANON-KEY";
```
Lưu → mở bằng trình duyệt, hoặc đưa lên Netlify Drop / GitHub Pages / Vercel (static).

---

## Cách dùng
- **Đăng ký**: tên + chọn **lớp 1–7** + mật khẩu 3 số.
- **Đăng nhập**: chọn tên + mật khẩu. Quên? hỗ trợ viên dùng **903** (không hiển thị trên UI).
- **Nút 🏠 Home** (góc phải header): nếu đang làm bài dở sẽ hỏi xác nhận "tiến trình sẽ không được lưu"; nơi khác hỏi nhẹ. Về trang chính sẽ xoá học sinh đang chọn.
- **Lịch theo tuần** có tô màu (xanh > 70%, đỏ ≤ 70%, theo lần làm gần nhất); bấm ngày để *Làm bài* / *Làm lại (bộ câu mới)* / *Xem đáp án*.
- Mỗi buổi 10 câu (4/4/2). Mã phụ huynh xem đáp án: **7890**.

## Nội dung theo lớp (chương trình chuẩn, dạng tính toán)
1: cộng/trừ ≤100, so sánh, xem giờ · 2: cộng/trừ có nhớ, bảng nhân, đổi đơn vị · 3: nhân/chia, chu vi–diện tích, phân số đơn giản · 4: phân số, tổng–hiệu/tổng–tỉ, trung bình cộng · 5: số thập phân, %, diện tích, chuyển động · **6: số nguyên, ƯCLN/BCNN, lũy thừa, số nguyên tố, tỉ lệ xích** · **7: số hữu tỉ, căn bậc hai, tỉ lệ thức, hàm số, góc & tam giác**.
> Lớp 6–7 tập trung phần **tính toán/định lượng** để đảm bảo đáp án đúng 100% (đã kiểm thử). Phần lý thuyết/hình học mang tính chứng minh không được sinh tự động.

## Quản trị (SQL Editor)
**Đổi/đặt lại mật khẩu** (thay `TÊN`, `XYZ`):
```sql
update students set salt=replace(gen_random_uuid()::text,'-',''), failed_attempts=0, locked_until=null where name='TÊN';
update students set passcode_hash=encode(digest(salt||'XYZ','sha256'),'hex') where name='TÊN';
```
**Mở khóa:** `update students set failed_attempts=0, locked_until=null where name='TÊN';`
**Đổi mã dự phòng 903:** sửa hằng `c_default` trong `schema_v3.sql` rồi chạy lại file đó.

## Bảo mật (thành thật)
- Mật khẩu 3 số → lớp bảo vệ chính là **khóa 3 lần/5 phút** (RPC server-side, đã kiểm thử PostgreSQL 16).
- **903 mở mọi tài khoản & bỏ qua khóa** — coi như mã hỗ trợ nội bộ, đừng để lộ. Nay đã **ẩn khỏi giao diện**.
