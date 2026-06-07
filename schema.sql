-- ============================================================
--  TOÁN TIỂU HỌC – Cấu trúc cơ sở dữ liệu (Supabase / PostgreSQL)
--  Chạy file này TRƯỚC, sau đó chạy seed_cau_hoi.sql
-- ============================================================

-- 1) HỌC SINH ------------------------------------------------
create table if not exists students (
  id          uuid primary key default gen_random_uuid(),
  name        text not null unique,
  grade       int  not null check (grade between 1 and 5),
  created_at  timestamptz default now()
);

-- 2) NGÂN HÀNG CÂU HỎI --------------------------------------
create table if not exists questions (
  id            bigserial primary key,
  grade         int  not null check (grade between 1 and 5),
  difficulty    text not null check (difficulty in ('basic','medium','advanced')),
  topic         text,
  content       text not null,
  options       jsonb not null,                 -- mảng 4 đáp án: ["...","...","...","..."]
  correct_index int  not null check (correct_index between 0 and 3),
  explanation   text,
  created_at    timestamptz default now()
);
create index if not exists idx_questions_grade_diff on questions (grade, difficulty);

-- 3) BÀI ĐƯỢC GIAO (mỗi dòng = 1 câu trong 1 buổi của 1 học sinh)
create table if not exists assignments (
  id           bigserial primary key,
  student_id   uuid   not null references students(id) on delete cascade,
  study_date   date   not null,
  question_id  bigint not null references questions(id),
  order_in_day int    not null check (order_in_day between 1 and 5),
  created_at   timestamptz default now(),
  unique (student_id, study_date, order_in_day),
  -- RÀNG BUỘC QUAN TRỌNG: 1 học sinh KHÔNG bao giờ gặp lại 1 câu hỏi
  unique (student_id, question_id)
);
create index if not exists idx_assignments_student_date on assignments (student_id, study_date);

-- 4) CÂU TRẢ LỜI CỦA HỌC SINH -------------------------------
create table if not exists student_answers (
  id             bigserial primary key,
  student_id     uuid   not null references students(id) on delete cascade,
  study_date     date   not null,
  question_id    bigint not null references questions(id),
  selected_index int,                            -- đáp án đã chọn (0..3), null nếu bỏ trống
  is_correct     boolean,
  answered_at    timestamptz default now(),
  unique (student_id, study_date, question_id)
);
create index if not exists idx_answers_student_date on student_answers (student_id, study_date);

-- ============================================================
--  ROW LEVEL SECURITY
--  App dùng anon key phía client. Vì là app luyện toán cho trẻ,
--  không có dữ liệu nhạy cảm, ta mở quyền cho anon đọc/ghi.
--  (Nếu sau này cần bảo mật hơn -> chuyển sang Next.js + server.)
-- ============================================================
alter table students        enable row level security;
alter table questions       enable row level security;
alter table assignments     enable row level security;
alter table student_answers enable row level security;

-- Học sinh
drop policy if exists p_students_all on students;
create policy p_students_all on students
  for all to anon, authenticated using (true) with check (true);

-- Câu hỏi: cho đọc (insert chỉ làm khi seed bằng SQL editor nên không cần policy insert cho anon,
-- nhưng để tiện ta vẫn cho phép đọc)
drop policy if exists p_questions_select on questions;
create policy p_questions_select on questions
  for select to anon, authenticated using (true);

-- Assignments
drop policy if exists p_assignments_all on assignments;
create policy p_assignments_all on assignments
  for all to anon, authenticated using (true) with check (true);

-- Câu trả lời
drop policy if exists p_answers_all on student_answers;
create policy p_answers_all on student_answers
  for all to anon, authenticated using (true) with check (true);
