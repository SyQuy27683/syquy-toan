-- ============================================================
--  NÂNG CẤP v1 -> v2  (an toàn chạy trên DB v1 đã có; cũng tự
--  tạo bảng nếu là DB mới). Chạy SAU schema.sql (nếu DB mới),
--  hoặc chạy trực tiếp lên DB v1. Sau đó chạy lại seed_cau_hoi.sql.
-- ============================================================

create extension if not exists pgcrypto;

-- Tạo bảng nếu chưa có (trường hợp DB hoàn toàn mới) ----------
create table if not exists students (
  id uuid primary key default gen_random_uuid(),
  name text not null unique,
  grade int not null check (grade between 1 and 5),
  created_at timestamptz default now()
);
create table if not exists questions (
  id bigserial primary key, grade int not null check (grade between 1 and 5),
  difficulty text not null check (difficulty in ('basic','medium','advanced')),
  topic text, content text not null, options jsonb not null,
  correct_index int not null check (correct_index between 0 and 3),
  explanation text, created_at timestamptz default now()
);
create index if not exists idx_questions_grade_diff on questions (grade, difficulty);
create table if not exists assignments (
  id bigserial primary key,
  student_id uuid not null references students(id) on delete cascade,
  study_date date not null, question_id bigint not null references questions(id),
  order_in_day int not null, created_at timestamptz default now(),
  unique (student_id, study_date, order_in_day),
  unique (student_id, question_id)
);
create index if not exists idx_assignments_student_date on assignments (student_id, study_date);
create table if not exists student_answers (
  id bigserial primary key,
  student_id uuid not null references students(id) on delete cascade,
  study_date date not null, question_id bigint not null references questions(id),
  selected_index int, is_correct boolean, answered_at timestamptz default now(),
  unique (student_id, study_date, question_id)
);
create index if not exists idx_answers_student_date on student_answers (student_id, study_date);

-- 1) MẬT KHẨU + KHÓA ĐĂNG NHẬP (thêm cột cho students) -------
alter table students add column if not exists salt          text;
alter table students add column if not exists passcode_hash text;
alter table students add column if not exists failed_attempts int not null default 0;
alter table students add column if not exists locked_until   timestamptz;

-- Gán MẬT KHẨU MẶC ĐỊNH '000' cho học sinh cũ chưa có mật khẩu
update students set salt = replace(gen_random_uuid()::text,'-','') where salt is null;
update students set passcode_hash = encode(digest(salt || '000','sha256'),'hex') where passcode_hash is null;

-- 2) 10 CÂU/BUỔI: nới ràng buộc order_in_day 1..10 -----------
alter table assignments drop constraint if exists assignments_order_in_day_check;
alter table assignments add  constraint assignments_order_in_day_check check (order_in_day between 1 and 10);

-- 3) BẢO MẬT: anon chỉ được ĐỌC 3 cột công khai của students.
--    Việc đăng ký / đăng nhập đi qua HÀM RPC (SECURITY DEFINER),
--    nên anon KHÔNG đọc được hash, KHÔNG sửa được số lần sai / khóa.
alter table students        enable row level security;
alter table questions       enable row level security;
alter table assignments     enable row level security;
alter table student_answers enable row level security;

revoke all on students from anon, authenticated;
grant select (id, name, grade) on students to anon, authenticated;

drop policy if exists p_students_all    on students;
drop policy if exists p_students_select on students;
create policy p_students_select on students for select to anon, authenticated using (true);

-- questions: chỉ đọc
drop policy if exists p_questions_select on questions;
create policy p_questions_select on questions for select to anon, authenticated using (true);

-- assignments + answers: đọc/ghi (không chứa bí mật)
drop policy if exists p_assignments_all on assignments;
create policy p_assignments_all on assignments for all to anon, authenticated using (true) with check (true);
drop policy if exists p_answers_all on student_answers;
create policy p_answers_all on student_answers for all to anon, authenticated using (true) with check (true);

-- ============================================================
-- 4) HÀM RPC: ĐĂNG KÝ (hash mật khẩu phía server)
-- ============================================================
create or replace function register_student(p_name text, p_grade int, p_passcode text)
returns json language plpgsql security definer
set search_path = public, extensions, pg_temp as $$
declare v_salt text; v_hash text; v_id uuid; v_name text := trim(p_name);
begin
  if v_name is null or length(v_name) = 0 then
    return json_build_object('status','error','message','Vui lòng nhập tên'); end if;
  if p_grade < 1 or p_grade > 5 then
    return json_build_object('status','error','message','Lớp không hợp lệ'); end if;
  if p_passcode !~ '^[0-9]{3}$' then
    return json_build_object('status','error','message','Mật khẩu phải gồm đúng 3 chữ số'); end if;
  if exists (select 1 from students where name = v_name) then
    return json_build_object('status','exists','message','Tên đã tồn tại, hãy chọn tên khác'); end if;
  v_salt := replace(gen_random_uuid()::text,'-','');
  v_hash := encode(digest(v_salt || p_passcode,'sha256'),'hex');
  insert into students(name, grade, salt, passcode_hash)
    values (v_name, p_grade, v_salt, v_hash) returning id into v_id;
  return json_build_object('status','ok','id',v_id,'name',v_name,'grade',p_grade);
end; $$;

-- ============================================================
-- 5) HÀM RPC: ĐĂNG NHẬP (đếm sai + khóa 5 phút, server-side)
-- ============================================================
create or replace function login_student(p_name text, p_passcode text)
returns json language plpgsql security definer
set search_path = public, extensions, pg_temp as $$
declare r students%rowtype; v_hash text; v_left int;
begin
  select * into r from students where name = trim(p_name);
  if not found then
    return json_build_object('status','notfound','message','Không tìm thấy học sinh'); end if;

  -- đang trong thời gian khóa?
  if r.locked_until is not null and r.locked_until > now() then
    v_left := ceil(extract(epoch from (r.locked_until - now())))::int;
    return json_build_object('status','locked','seconds_left', v_left);
  end if;

  v_hash := encode(digest(coalesce(r.salt,'') || p_passcode,'sha256'),'hex');

  if v_hash = r.passcode_hash then
    update students set failed_attempts = 0, locked_until = null where id = r.id;
    return json_build_object('status','ok','id',r.id,'name',r.name,'grade',r.grade);
  else
    if coalesce(r.failed_attempts,0) + 1 >= 3 then
      update students set failed_attempts = 0, locked_until = now() + interval '5 minutes' where id = r.id;
      return json_build_object('status','locked','seconds_left', 300);
    else
      update students set failed_attempts = coalesce(failed_attempts,0) + 1 where id = r.id;
      return json_build_object('status','wrong','attempts_left', 3 - (coalesce(r.failed_attempts,0) + 1));
    end if;
  end if;
end; $$;

grant execute on function register_student(text, int, text) to anon, authenticated;
grant execute on function login_student(text, text)         to anon, authenticated;
