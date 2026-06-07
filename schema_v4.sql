-- ============================================================
--  NÂNG CẤP v3 -> v4  (chạy SAU schema_v3.sql)
--  Mở rộng lớp 1..7. Sau đó CHẠY LẠI seed_cau_hoi.sql (bản 7 lớp).
-- ============================================================

-- Nới ràng buộc lớp 1..5  ->  1..7
alter table students  drop constraint if exists students_grade_check;
alter table students  add  constraint students_grade_check  check (grade between 1 and 7);
alter table questions drop constraint if exists questions_grade_check;
alter table questions add  constraint questions_grade_check check (grade between 1 and 7);

-- Cập nhật RPC đăng ký: cho phép lớp tới 7 (giữ nguyên phần hash/validate khác)
create or replace function register_student(p_name text, p_grade int, p_passcode text)
returns json language plpgsql security definer
set search_path = public, extensions, pg_temp as $$
declare v_salt text; v_hash text; v_id uuid; v_name text := trim(p_name);
begin
  if v_name is null or length(v_name) = 0 then
    return json_build_object('status','error','message','Vui lòng nhập tên'); end if;
  if p_grade < 1 or p_grade > 7 then
    return json_build_object('status','error','message','Lớp không hợp lệ (1-7)'); end if;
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
grant execute on function register_student(text, int, text) to anon, authenticated;
