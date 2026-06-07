-- ============================================================
--  NÂNG CẤP v2 -> v3  (chạy SAU schema_v2.sql; KHÔNG cần seed lại)
--  Thêm: lịch sử nhiều lần làm/ngày, mật khẩu mặc định "903".
-- ============================================================

-- 1) BẢNG LỊCH SỬ LÀM BÀI -----------------------------------
create table if not exists study_sessions (
  id          bigserial primary key,
  student_id  uuid not null references students(id) on delete cascade,
  study_date  date not null,
  attempt_no  int  not null default 1,
  score       int  not null default 0,
  total       int  not null default 10,
  created_at  timestamptz default now()
);
create index if not exists idx_sessions_student_date on study_sessions(student_id, study_date);

create table if not exists session_answers (
  id            bigserial primary key,
  session_id    bigint not null references study_sessions(id) on delete cascade,
  order_in_day  int    not null check (order_in_day between 1 and 10),
  question_id   bigint not null references questions(id),
  selected_index int,
  is_correct    boolean
);
create index if not exists idx_sessans_session on session_answers(session_id);

-- RLS + quyền (không chứa bí mật -> cho anon đọc/ghi)
alter table study_sessions  enable row level security;
alter table session_answers enable row level security;
drop policy if exists p_sessions_all on study_sessions;
create policy p_sessions_all on study_sessions for all to anon, authenticated using (true) with check (true);
drop policy if exists p_sessans_all on session_answers;
create policy p_sessans_all on session_answers for all to anon, authenticated using (true) with check (true);

grant select, insert, update, delete on study_sessions, session_answers to anon, authenticated;
grant usage, select on sequence study_sessions_id_seq  to anon, authenticated;
grant usage, select on sequence session_answers_id_seq to anon, authenticated;

-- 2) ĐĂNG NHẬP v3: thêm MẬT KHẨU MẶC ĐỊNH "903" -------------
--    "903" mở được MỌI tài khoản đã tồn tại (đường cứu hộ khi quên),
--    bỏ qua khóa 5 phút, và trả về cờ default_used = true.
create or replace function login_student(p_name text, p_passcode text)
returns json language plpgsql security definer
set search_path = public, extensions, pg_temp as $$
declare r students%rowtype; v_hash text; v_left int;
        c_default constant text := '903';
begin
  select * into r from students where name = trim(p_name);
  if not found then
    return json_build_object('status','notfound','message','Không tìm thấy học sinh'); end if;

  -- Mật khẩu mặc định: vào được ngay, mở khóa, đánh dấu default_used
  if p_passcode = c_default then
    update students set failed_attempts = 0, locked_until = null where id = r.id;
    return json_build_object('status','ok','default_used',true,'id',r.id,'name',r.name,'grade',r.grade);
  end if;

  -- Đang bị khóa?
  if r.locked_until is not null and r.locked_until > now() then
    v_left := ceil(extract(epoch from (r.locked_until - now())))::int;
    return json_build_object('status','locked','seconds_left', v_left);
  end if;

  v_hash := encode(digest(coalesce(r.salt,'') || p_passcode,'sha256'),'hex');
  if v_hash = r.passcode_hash then
    update students set failed_attempts = 0, locked_until = null where id = r.id;
    return json_build_object('status','ok','default_used',false,'id',r.id,'name',r.name,'grade',r.grade);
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

grant execute on function login_student(text, text) to anon, authenticated;
