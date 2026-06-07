# -*- coding: utf-8 -*-
"""
Sinh ngân hàng câu hỏi Toán tiểu học (lớp 1-5), chương trình chuẩn,
trộn ôn tập + làm quen lớp kế tiếp. Mỗi câu 4 đáp án, 1 đúng.
Xuất ra seed_cau_hoi.sql để chạy trong Supabase SQL editor.
"""
import random, json

random.seed(20260606)

# ---------- tiện ích ----------
def fmt(x):
    """Định dạng số kiểu Việt: số nguyên -> '12'; thập phân -> '3,5'."""
    if isinstance(x, int):
        return str(x)
    r = round(float(x) + 1e-9, 2)
    if abs(r - round(r)) < 1e-9:
        return str(int(round(r)))
    s = ("%.2f" % r).rstrip("0").rstrip(".")
    return s.replace(".", ",")

class Bank:
    def __init__(self):
        self.items = []           # list of dict
        self.seen = set()         # content đã có -> tránh trùng

    def add(self, grade, diff, topic, content, correct, distractors, explanation):
        if content in self.seen:
            return False
        # gom đáp án, đảm bảo duy nhất
        opts = [correct]
        for d in distractors:
            if d not in opts:
                opts.append(d)
        if len(opts) < 4:
            return False
        opts = opts[:4]
        order = opts[:]
        random.shuffle(order)
        ci = order.index(correct)
        self.seen.add(content)
        self.items.append(dict(grade=grade, difficulty=diff, topic=topic,
                               content=content, options=order, correct_index=ci,
                               explanation=explanation))
        return True

    def count(self, grade, diff):
        return sum(1 for it in self.items if it["grade"] == grade and it["difficulty"] == diff)

def num_distractors(ans, spreads, allow_neg=False, as_int=True):
    """Tạo các đáp án nhiễu là số, khác đáp án đúng."""
    out = []
    cands = []
    for s in spreads:
        cands += [ans + s, ans - s]
    random.shuffle(cands)
    for c in cands:
        if as_int:
            c = int(round(c))
        if not allow_neg and c < 0:
            continue
        if fmt(c) == fmt(ans):
            continue
        if fmt(c) in [fmt(o) for o in out]:
            continue
        out.append(c)
        if len(out) == 3:
            break
    i = 1
    while len(out) < 3:
        c = ans + i if i % 2 else ans - i
        if (allow_neg or c >= 0) and fmt(c) != fmt(ans) and fmt(c) not in [fmt(o) for o in out]:
            out.append(int(round(c)) if as_int else c)
        i += 1
    return out

bank = Bank()

# ============================================================
#  LỚP 1
# ============================================================
def gen_g1():
    g = 1
    # basic: cộng/trừ trong 10..100 không nhớ
    for _ in range(400):
        a = random.randint(1, 9); b = random.randint(1, 9)
        if a + b <= 10:
            ans = a + b
            bank.add(g, "basic", "Phép cộng", f"{a} + {b} = ?", fmt(ans),
                     [fmt(x) for x in num_distractors(ans, [1, 2, 3])],
                     f"Gộp {a} và {b} lại ta được {ans}. Con có thể dùng ngón tay để đếm thêm.")
    for _ in range(400):
        a = random.randint(2, 10); b = random.randint(1, a - 1)
        ans = a - b
        bank.add(g, "basic", "Phép trừ", f"{a} - {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 2, 3])],
                 f"Bớt {b} từ {a} còn lại {ans}.")
    # basic: số liền trước / liền sau
    for _ in range(200):
        n = random.randint(1, 98)
        if random.random() < .5:
            bank.add(g, "basic", "Số liền sau", f"Số liền sau của {n} là số nào?", fmt(n + 1),
                     [fmt(x) for x in [n - 1, n + 2, n + 10]],
                     f"Số liền sau là số lớn hơn 1 đơn vị: {n} + 1 = {n+1}.")
        else:
            bank.add(g, "basic", "Số liền trước", f"Số liền trước của {n+1} là số nào?", fmt(n),
                     [fmt(x) for x in [n + 1, n + 2, n - 1]],
                     f"Số liền trước nhỏ hơn 1 đơn vị: {n+1} - 1 = {n}.")
    # basic: so sánh
    for _ in range(200):
        a = random.randint(1, 100); b = random.randint(1, 100)
        if a == b: continue
        correct = ">" if a > b else "<"
        bank.add(g, "basic", "So sánh số", f"Điền dấu thích hợp: {a} ... {b}", correct,
                 ["<", ">", "=", "≥"] if correct == ">" else [">", "<", "=", "≤"],
                 f"{a} {correct} {b} vì so sánh hai số ta nhìn số nào lớn hơn.")
    # medium: cộng/trừ có nhớ trong 20..100
    for _ in range(500):
        a = random.randint(5, 9); b = random.randint(5, 9)
        ans = a + b  # có nhớ qua 10
        if ans <= 10: continue
        bank.add(g, "medium", "Cộng có nhớ", f"{a} + {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 2, 10])],
                 f"{a} + {b} = {ans}. Mẹo: tách để đủ chục, ví dụ {a} + {10-a} = 10 rồi cộng tiếp.")
    for _ in range(400):
        a = random.randint(11, 20); b = random.randint(2, 9)
        ans = a - b
        bank.add(g, "medium", "Trừ có nhớ", f"{a} - {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 2, 10])],
                 f"{a} - {b} = {ans}.")
    # medium: toán lời văn đơn giản
    objs = [("quả táo", "có"), ("viên kẹo", "có"), ("bông hoa", "có"), ("con cá", "có"), ("cái bút", "có")]
    for _ in range(400):
        o, _v = random.choice(objs)
        a = random.randint(3, 12); b = random.randint(2, 8)
        if random.random() < .5:
            ans = a + b
            bank.add(g, "medium", "Toán lời văn", f"Lan có {a} {o}, mẹ cho thêm {b} {o}. Hỏi Lan có tất cả bao nhiêu {o}?", fmt(ans),
                     [fmt(x) for x in num_distractors(ans, [1, 2, 3])],
                     f"Thêm là phép cộng: {a} + {b} = {ans} {o}.")
        else:
            if b >= a: continue
            ans = a - b
            bank.add(g, "medium", "Toán lời văn", f"Nam có {a} {o}, cho bạn {b} {o}. Hỏi Nam còn lại bao nhiêu {o}?", fmt(ans),
                     [fmt(x) for x in num_distractors(ans, [1, 2, 3])],
                     f"Cho đi là phép trừ: {a} - {b} = {ans} {o}.")
    # advanced (chớm lớp 2): cộng 3 số, tìm số còn thiếu, dãy số
    for _ in range(300):
        a = random.randint(1, 6); b = random.randint(1, 6); c = random.randint(1, 6)
        ans = a + b + c
        bank.add(g, "advanced", "Tính nhanh", f"{a} + {b} + {c} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 2, 3])],
                 f"Cộng lần lượt: {a} + {b} = {a+b}, rồi {a+b} + {c} = {ans}.")
    for _ in range(300):
        a = random.randint(1, 9); ans = random.randint(a + 1, a + 9); miss = ans - a
        bank.add(g, "advanced", "Tìm số còn thiếu", f"Số nào điền vào chỗ trống: {a} + ... = {ans}", fmt(miss),
                 [fmt(x) for x in num_distractors(miss, [1, 2, 3])],
                 f"Lấy {ans} - {a} = {miss}.")
    for _ in range(200):
        start = random.randint(0, 8); step = random.choice([1, 2, 5, 10])
        seq = [start + step * i for i in range(4)]
        ans = seq[3]
        bank.add(g, "advanced", "Dãy số", f"Tìm số tiếp theo: {seq[0]}, {seq[1]}, {seq[2]}, ...", fmt(ans),
                 [fmt(x) for x in [ans + 1, ans - step, ans + step]],
                 f"Dãy số cách đều {step} đơn vị, số tiếp theo là {seq[2]} + {step} = {ans}.")

# ============================================================
#  LỚP 2
# ============================================================
def gen_g2():
    g = 2
    # basic: cộng trừ có nhớ trong 100; bảng nhân chia 2-5
    for _ in range(500):
        a = random.randint(10, 89); b = random.randint(10, 89)
        if a + b > 100: continue
        ans = a + b
        bank.add(g, "basic", "Cộng trong 100", f"{a} + {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 10, 9])],
                 f"Đặt tính rồi tính: {a} + {b} = {ans}.")
    for _ in range(500):
        a = random.randint(20, 99); b = random.randint(10, a - 1)
        ans = a - b
        bank.add(g, "basic", "Trừ trong 100", f"{a} - {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 10, 9])],
                 f"Đặt tính rồi tính: {a} - {b} = {ans}.")
    for t in range(2, 6):
        for k in range(2, 10):
            ans = t * k
            bank.add(g, "basic", "Bảng nhân", f"{t} x {k} = ?", fmt(ans),
                     [fmt(x) for x in [ans + t, ans - t, ans + 1]],
                     f"{t} nhân {k} bằng {ans} (lấy {t} cộng {k} lần).")
            bank.add(g, "basic", "Bảng chia", f"{ans} : {t} = ?", fmt(k),
                     [fmt(x) for x in [k + 1, k - 1, k + 2]],
                     f"{ans} chia {t} bằng {k} vì {t} x {k} = {ans}.")
    # medium: cộng trừ trong 1000; tìm x; đổi đơn vị; xem giờ
    for _ in range(500):
        a = random.randint(100, 800); b = random.randint(100, 199)
        ans = a + b
        bank.add(g, "medium", "Cộng trong 1000", f"{a} + {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 10, 100])],
                 f"{a} + {b} = {ans}.")
    for _ in range(400):
        b = random.randint(10, 40); ans = random.randint(10, 50); a = ans + b
        bank.add(g, "medium", "Tìm x", f"Tìm x: x + {b} = {a}", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 10, b])],
                 f"x = {a} - {b} = {ans}.")
    for _ in range(200):
        m = random.randint(1, 9)
        bank.add(g, "medium", "Đổi đơn vị", f"{m} dm = ... cm ?", fmt(m * 10),
                 [fmt(x) for x in [m, m * 100, m * 10 + 1]],
                 f"1 dm = 10 cm nên {m} dm = {m*10} cm.")
    for h in range(1, 12):
        bank.add(g, "medium", "Xem giờ", f"Kim giờ chỉ số {h}, kim phút chỉ số 12. Lúc đó là mấy giờ?", f"{h} giờ",
                 [f"{h+1} giờ", f"{h} giờ 30 phút", f"{(h%12)+1} giờ rưỡi"],
                 f"Kim phút chỉ số 12 nghĩa là đúng giờ: {h} giờ.")
    # advanced: lời văn 2 bước; biểu thức có ngoặc; nhân chia kết hợp
    for _ in range(400):
        a = random.randint(2, 9); b = random.randint(2, 9); c = random.randint(1, 20)
        ans = a * b + c
        bank.add(g, "advanced", "Biểu thức", f"{a} x {b} + {c} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, c, a])],
                 f"Nhân trước, cộng sau: {a} x {b} = {a*b}, rồi {a*b} + {c} = {ans}.")
    for _ in range(300):
        each = random.randint(2, 9); groups = random.randint(2, 9); give = random.randint(1, 5)
        total = each * groups
        if give >= total: continue
        ans = total - give
        bank.add(g, "advanced", "Toán lời văn", f"Có {groups} hộp, mỗi hộp {each} cái bánh. Lấy ra {give} cái. Hỏi còn lại bao nhiêu cái bánh?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [give, each, 1])],
                 f"Tổng số bánh: {groups} x {each} = {total}. Còn lại: {total} - {give} = {ans}.")

# ============================================================
#  LỚP 3
# ============================================================
def gen_g3():
    g = 3
    # basic: nhân/chia trong bảng & với số tròn chục; gấp/giảm
    for t in range(2, 10):
        for k in range(2, 10):
            ans = t * k
            bank.add(g, "basic", "Nhân trong bảng", f"{t} x {k} = ?", fmt(ans),
                     [fmt(x) for x in [ans + t, ans - k, ans + 2]],
                     f"{t} x {k} = {ans}.")
    for _ in range(300):
        t = random.randint(2, 9); k = random.randint(2, 9); ans = t * k * 10
        bank.add(g, "basic", "Nhân số tròn chục", f"{t*10} x {k} = ?", fmt(ans),
                 [fmt(x) for x in [ans + 10, ans - 10, ans + 100]],
                 f"{t*10} x {k} = {ans}.")
    for _ in range(300):
        n = random.randint(2, 50); k = random.choice([2, 3, 4, 5])
        ans = n * k
        bank.add(g, "basic", "Gấp số lần", f"Gấp {n} lên {k} lần được bao nhiêu?", fmt(ans),
                 [fmt(x) for x in [n + k, ans + k, ans - n]],
                 f"Gấp lên {k} lần là nhân với {k}: {n} x {k} = {ans}.")
    # medium: nhân số 2-3 chữ số với 1 chữ số; chia có dư; chu vi/diện tích; tìm x
    for _ in range(500):
        a = random.randint(12, 199); b = random.randint(2, 6)
        ans = a * b
        bank.add(g, "medium", "Nhân nhiều chữ số", f"{a} x {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [b, 10, a])],
                 f"Đặt tính: {a} x {b} = {ans}.")
    for _ in range(400):
        b = random.randint(2, 9); q = random.randint(2, 12); r = random.randint(1, b - 1)
        a = b * q + r
        bank.add(g, "medium", "Chia có dư", f"{a} : {b} = ? (dư bao nhiêu?)", f"{q} dư {r}",
                 [f"{q+1} dư {r}", f"{q} dư {max(0,r-1)}", f"{q-1} dư {r}"],
                 f"{a} = {b} x {q} + {r}, nên {a} : {b} = {q} dư {r}.")
    for _ in range(300):
        L = random.randint(3, 30); W = random.randint(2, L)
        ans = 2 * (L + W)
        bank.add(g, "medium", "Chu vi HCN", f"Hình chữ nhật dài {L} cm, rộng {W} cm. Chu vi là bao nhiêu cm?", fmt(ans),
                 [fmt(x) for x in [L * W, L + W, ans + 2]],
                 f"Chu vi = (dài + rộng) x 2 = ({L} + {W}) x 2 = {ans} cm.")
    for _ in range(300):
        L = random.randint(3, 20); W = random.randint(2, L)
        ans = L * W
        bank.add(g, "medium", "Diện tích HCN", f"Hình chữ nhật dài {L} cm, rộng {W} cm. Diện tích là bao nhiêu cm²?", fmt(ans),
                 [fmt(x) for x in [2 * (L + W), L + W, ans + L]],
                 f"Diện tích = dài x rộng = {L} x {W} = {ans} cm².")
    # advanced: biểu thức có ngoặc; rút về đơn vị; lời văn nhiều bước
    for _ in range(400):
        a = random.randint(2, 9); b = random.randint(2, 9); c = random.randint(2, 9)
        ans = (a + b) * c
        bank.add(g, "advanced", "Biểu thức có ngoặc", f"({a} + {b}) x {c} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [c, a * c, b])],
                 f"Tính trong ngoặc trước: {a} + {b} = {a+b}, rồi x {c} = {ans}.")
    for _ in range(300):
        per = random.randint(2, 9); n1 = random.randint(2, 8); n2 = random.randint(2, 9)
        total = per * n1
        ans = total // per * n2 if total % per == 0 else None
        ans = per * n2
        bank.add(g, "advanced", "Rút về đơn vị", f"{n1} hộp bút có {total} cái. Hỏi {n2} hộp như thế có bao nhiêu cái bút?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [per, n2, total])],
                 f"1 hộp có {total} : {n1} = {per} cái. {n2} hộp có {per} x {n2} = {ans} cái.")

# ============================================================
#  LỚP 4
# ============================================================
def gen_g4():
    g = 4
    # basic: 4 phép tính số lớn; phân số cùng mẫu; đổi đơn vị; trung bình cộng
    for _ in range(400):
        a = random.randint(1000, 9000); b = random.randint(1000, 9000)
        ans = a + b
        bank.add(g, "basic", "Cộng số lớn", f"{a} + {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [10, 100, 1000])],
                 f"{a} + {b} = {ans}.")
    for _ in range(300):
        a = random.randint(100, 900); b = random.randint(2, 9)
        ans = a * b
        bank.add(g, "basic", "Nhân với số 1 chữ số", f"{a} x {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [b, 10, a])],
                 f"{a} x {b} = {ans}.")
    for _ in range(300):
        d = random.choice([3, 4, 5, 6, 7, 8, 9, 10, 12])
        x1 = random.randint(1, d - 1); x2 = random.randint(1, d - x1) if d - x1 >= 1 else 1
        if x1 + x2 > d: continue
        ans = f"{x1+x2}/{d}"
        bank.add(g, "basic", "Cộng phân số cùng mẫu", f"{x1}/{d} + {x2}/{d} = ?", ans,
                 [f"{x1+x2}/{2*d}", f"{x1*x2}/{d}", f"{x1+x2+1}/{d}"],
                 f"Cộng phân số cùng mẫu: cộng tử, giữ nguyên mẫu = {x1+x2}/{d}.")
    for _ in range(200):
        kg = random.randint(1, 9)
        bank.add(g, "basic", "Đổi đơn vị", f"{kg} kg = ... g ?", fmt(kg * 1000),
                 [fmt(x) for x in [kg * 100, kg * 10, kg]],
                 f"1 kg = 1000 g nên {kg} kg = {kg*1000} g.")
    for _ in range(300):
        nums = [random.randint(2, 40) for _ in range(random.choice([2, 3]))]
        s = sum(nums)
        if s % len(nums) != 0: continue
        ans = s // len(nums)
        bank.add(g, "basic", "Trung bình cộng", f"Trung bình cộng của các số {', '.join(map(str, nums))} là bao nhiêu?", fmt(ans),
                 [fmt(x) for x in [s, ans + 1, ans - 1]],
                 f"Lấy tổng chia số lượng: ({' + '.join(map(str,nums))}) : {len(nums)} = {s} : {len(nums)} = {ans}.")
    # medium: tổng-hiệu; dấu hiệu chia hết; diện tích; phân số
    for _ in range(400):
        big = random.randint(20, 90); small = random.randint(5, big - 2)
        tong = big + small; hieu = big - small
        ans = big
        bank.add(g, "medium", "Tổng - Hiệu", f"Hai số có tổng {tong} và hiệu {hieu}. Tìm số lớn.", fmt(ans),
                 [fmt(x) for x in [small, tong // 2, ans + 1]],
                 f"Số lớn = (tổng + hiệu) : 2 = ({tong} + {hieu}) : 2 = {ans}.")
    for _ in range(200):
        n = random.randint(10, 200)
        div = random.choice([2, 5, 9, 3])
        chia = (n % div == 0)
        ans = "Có" if chia else "Không"
        bank.add(g, "medium", "Dấu hiệu chia hết", f"Số {n} có chia hết cho {div} không?", ans,
                 ["Có", "Không", "Chỉ khi là số chẵn", "Không xác định"],
                 f"Áp dụng dấu hiệu chia hết cho {div}: {n} {'chia hết' if chia else 'không chia hết'} cho {div}.")
    for _ in range(300):
        L = random.randint(5, 40); W = random.randint(3, L)
        ans = L * W
        bank.add(g, "medium", "Diện tích HCN", f"Hình chữ nhật dài {L} m, rộng {W} m. Diện tích bằng bao nhiêu m²?", fmt(ans),
                 [fmt(x) for x in [2 * (L + W), L + W, ans + L]],
                 f"Diện tích = dài x rộng = {L} x {W} = {ans} m².")
    # advanced: tổng-tỉ; nhiều bước
    for _ in range(400):
        ratio = random.randint(2, 5); part = random.randint(3, 20)
        small = part; big = part * ratio; tong = small + big
        ans = big
        bank.add(g, "advanced", "Tổng - Tỉ", f"Hai số có tổng {tong}, số lớn gấp {ratio} lần số bé. Tìm số lớn.", fmt(ans),
                 [fmt(x) for x in [small, tong // 2, ans + ratio]],
                 f"Tổng số phần: 1 + {ratio} = {ratio+1}. Số bé = {tong} : {ratio+1} = {small}. Số lớn = {small} x {ratio} = {ans}.")
    for _ in range(300):
        a = random.randint(2, 12); b = random.randint(2, 12); c = random.randint(2, 9)
        ans = a * b * c
        bank.add(g, "advanced", "Tính giá trị biểu thức", f"{a} x {b} x {c} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [c, a, b])],
                 f"Nhân lần lượt: {a} x {b} = {a*b}, rồi x {c} = {ans}.")

# ============================================================
#  LỚP 5
# ============================================================
def gen_g5():
    g = 5
    # basic: số thập phân cộng trừ; phân số cùng mẫu; %; đổi đơn vị
    for _ in range(400):
        a = round(random.uniform(1, 50), 1); b = round(random.uniform(1, 50), 1)
        ans = round(a + b, 1)
        bank.add(g, "basic", "Cộng số thập phân", f"{fmt(a)} + {fmt(b)} = ?", fmt(ans),
                 [fmt(x) for x in [round(ans + 0.1, 1), round(ans - 1, 1), round(ans + 1, 1)]],
                 f"Đặt tính thẳng dấu phẩy rồi cộng: {fmt(a)} + {fmt(b)} = {fmt(ans)}.")
    for _ in range(300):
        whole = random.randint(10, 200); pct = random.choice([10, 25, 50])
        ans = whole * pct // 100
        if whole * pct % 100 != 0: continue
        bank.add(g, "basic", "Tỉ số phần trăm", f"{pct}% của {whole} là bao nhiêu?", fmt(ans),
                 [fmt(x) for x in [whole, ans * 2, ans + pct]],
                 f"{pct}% của {whole} = {whole} x {pct} : 100 = {ans}.")
    for _ in range(200):
        m = random.randint(1, 9)
        bank.add(g, "basic", "Đổi đơn vị", f"{m} m = ... cm ?", fmt(m * 100),
                 [fmt(x) for x in [m * 10, m * 1000, m]],
                 f"1 m = 100 cm nên {m} m = {m*100} cm.")
    for _ in range(300):
        d = random.choice([4, 5, 6, 8, 10, 12]); x1 = random.randint(1, d - 1); x2 = random.randint(1, d - 1)
        from math import gcd
        num = x1 + x2
        gg = gcd(num, d); ans = f"{num//gg}/{d//gg}" if d // gg != 1 else f"{num//gg}"
        bank.add(g, "basic", "Cộng phân số cùng mẫu", f"{x1}/{d} + {x2}/{d} = ? (rút gọn)", ans,
                 [f"{num}/{d}" if f"{num}/{d}" != ans else f"{num}/{2*d}", f"{x1*x2}/{d}", f"{num+1}/{d}"],
                 f"Cộng tử số: {x1}+{x2}={num}, được {num}/{d}, rút gọn còn {ans}.")
    # medium: nhân chia thập phân; %; diện tích tam giác/hình thang; vận tốc
    for _ in range(400):
        a = round(random.uniform(1, 20), 1); b = random.randint(2, 9)
        ans = round(a * b, 1)
        bank.add(g, "medium", "Nhân số thập phân", f"{fmt(a)} x {b} = ?", fmt(ans),
                 [fmt(x) for x in [round(ans + b, 1), round(ans - 1, 1), round(ans + 1, 1)]],
                 f"{fmt(a)} x {b} = {fmt(ans)} (nhân như số tự nhiên rồi đặt dấu phẩy).")
    for _ in range(300):
        base = random.randint(4, 30); h = random.randint(2, 20)
        if (base * h) % 2 != 0: continue
        ans = base * h // 2
        bank.add(g, "medium", "Diện tích tam giác", f"Tam giác có đáy {base} cm, chiều cao {h} cm. Diện tích bằng bao nhiêu cm²?", fmt(ans),
                 [fmt(x) for x in [base * h, base + h, ans + base]],
                 f"Diện tích tam giác = đáy x cao : 2 = {base} x {h} : 2 = {ans} cm².")
    for _ in range(300):
        a = random.randint(4, 20); b = random.randint(4, 20); h = random.randint(2, 16)
        if ((a + b) * h) % 2 != 0: continue
        ans = (a + b) * h // 2
        bank.add(g, "medium", "Diện tích hình thang", f"Hình thang có hai đáy {a} cm và {b} cm, chiều cao {h} cm. Diện tích bằng bao nhiêu cm²?", fmt(ans),
                 [fmt(x) for x in [(a + b) * h, a + b + h, ans + h]],
                 f"Diện tích hình thang = (đáy lớn + đáy bé) x cao : 2 = ({a} + {b}) x {h} : 2 = {ans} cm².")
    for _ in range(300):
        v = random.randint(20, 60); t = random.randint(2, 6)
        ans = v * t
        bank.add(g, "medium", "Vận tốc - Quãng đường", f"Một xe đi với vận tốc {v} km/giờ trong {t} giờ. Quãng đường đi được là bao nhiêu km?", fmt(ans),
                 [fmt(x) for x in [v + t, ans + v, v]],
                 f"Quãng đường = vận tốc x thời gian = {v} x {t} = {ans} km.")
    # advanced: chuyển động (tìm t), thể tích, % nhiều bước
    for _ in range(300):
        v = random.randint(10, 60); t = random.randint(2, 6); s = v * t
        ans = t
        bank.add(g, "advanced", "Tính thời gian", f"Quãng đường {s} km, vận tốc {v} km/giờ. Thời gian đi hết là bao nhiêu giờ?", fmt(ans),
                 [fmt(x) for x in [s, v, t + 1]],
                 f"Thời gian = quãng đường : vận tốc = {s} : {v} = {ans} giờ.")
    for _ in range(300):
        a = random.randint(2, 12); b = random.randint(2, 10); c = random.randint(2, 8)
        ans = a * b * c
        bank.add(g, "advanced", "Thể tích HHCN", f"Hình hộp chữ nhật dài {a} cm, rộng {b} cm, cao {c} cm. Thể tích bằng bao nhiêu cm³?", fmt(ans),
                 [fmt(x) for x in [a + b + c, a * b, ans + a]],
                 f"Thể tích = dài x rộng x cao = {a} x {b} x {c} = {ans} cm³.")
    for _ in range(300):
        whole = random.randint(20, 400); pct = random.choice([20, 30, 40, 60, 75])
        if whole * pct % 100 != 0: continue
        ans = whole * pct // 100
        bank.add(g, "advanced", "Bài toán phần trăm", f"Một lớp có {whole} học sinh, trong đó {pct}% là học sinh nữ. Hỏi lớp có bao nhiêu học sinh nữ?", fmt(ans),
                 [fmt(x) for x in [whole - ans, ans + pct, whole]],
                 f"Số nữ = {whole} x {pct} : 100 = {ans} học sinh.")

from math import gcd, isqrt
def lcm(a, b): return a * b // gcd(a, b)
def is_prime(n):
    if n < 2: return False
    for k in range(2, isqrt(n) + 1):
        if n % k == 0: return False
    return True
def frac(n, d):
    if d < 0: n, d = -n, -d
    g = gcd(abs(n), d) or 1
    n //= g; d //= g
    return f"{n}" if d == 1 else f"{n}/{d}"

# ---- LỚP 3: bổ sung câu Cơ bản ----
def gen_g3b():
    g = 3
    for _ in range(300):
        a = random.randint(100, 9999); b = random.randint(100, 9999)
        if a == b: continue
        c = ">" if a > b else "<"
        bank.add(g, "basic", "So sánh số", f"Điền dấu thích hợp: {a} ... {b}", c,
                 ["<", ">", "=", "≥"] if c == ">" else [">", "<", "=", "≤"],
                 f"{a} {c} {b}.")
    for _ in range(300):
        a = random.randint(1000, 8000); b = random.randint(100, 1500); ans = a + b
        bank.add(g, "basic", "Cộng trong 10000", f"{a} + {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [10, 100, 1000])], f"{a} + {b} = {ans}.")
    for _ in range(200):
        k = random.choice([2, 3]); ans = random.randint(2, 30); n = ans * k
        bank.add(g, "basic", "Một phần mấy của số", f"{frac(1,k)} của {n} là bao nhiêu?", fmt(ans),
                 [fmt(x) for x in [n, ans + 1, ans * k]], f"{frac(1,k)} của {n} = {n} : {k} = {ans}.")
    for _ in range(150):
        m = random.randint(1, 9)
        bank.add(g, "basic", "Đổi đơn vị", f"{m} m = ... cm ?", fmt(m * 100),
                 [fmt(x) for x in [m * 10, m * 1000, m]], f"1 m = 100 cm nên {m} m = {m*100} cm.")
    for h in range(1, 12):
        bank.add(g, "basic", "Xem giờ", f"Kim giờ chỉ {h}, kim phút chỉ 12. Lúc đó là mấy giờ?", f"{h} giờ",
                 [f"{h+1} giờ", f"{h} giờ 30 phút", "12 giờ"], "Kim phút chỉ 12 nghĩa là đúng giờ.")

# ============================================================
#  LỚP 6 (số nguyên, ƯC/BC, lũy thừa, tỉ lệ xích...)
# ============================================================
def gen_g6():
    g = 6
    for _ in range(500):
        a = random.randint(-30, 30); b = random.randint(-30, 30); ans = a + b
        bank.add(g, "basic", "Cộng số nguyên", f"({a}) + ({b}) = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 2, abs(b) or 1], allow_neg=True)],
                 f"({a}) + ({b}) = {ans}.")
    for _ in range(400):
        a = random.randint(-30, 30); b = random.randint(-30, 30); ans = a - b
        bank.add(g, "basic", "Trừ số nguyên", f"({a}) - ({b}) = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, 2, abs(b) or 1], allow_neg=True)],
                 f"({a}) - ({b}) = {ans}.")
    for _ in range(300):
        a = random.randint(4, 40); b = random.randint(4, 40); ans = gcd(a, b)
        bank.add(g, "basic", "Ước chung lớn nhất", f"ƯCLN({a}, {b}) = ?", fmt(ans),
                 [fmt(x) for x in [lcm(a, b), ans + 1, max(1, ans - 1)]], f"ƯCLN({a}, {b}) = {ans}.")
    for _ in range(150):
        base = random.choice([2, 3, 5]); exp = random.randint(2, 4); ans = base ** exp
        bank.add(g, "basic", "Lũy thừa", f"{base}^{exp} = ?", fmt(ans),
                 [fmt(x) for x in [base * exp, ans + base, ans - base]],
                 f"{base}^{exp} = {base} nhân {exp} lần = {ans}.")
    for _ in range(500):
        a = random.randint(-15, 15); b = random.randint(-15, 15); ans = a * b
        bank.add(g, "medium", "Nhân số nguyên", f"({a}) x ({b}) = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [1, abs(a) or 1, abs(b) or 1], allow_neg=True)],
                 f"Khác dấu cho tích âm, cùng dấu cho tích dương: ({a}) x ({b}) = {ans}.")
    for _ in range(300):
        a = random.randint(4, 24); b = random.randint(4, 24); ans = lcm(a, b)
        bank.add(g, "medium", "Bội chung nhỏ nhất", f"BCNN({a}, {b}) = ?", fmt(ans),
                 [fmt(x) for x in [a * b, gcd(a, b), ans + a]], f"BCNN({a}, {b}) = {ans}.")
    for _ in range(250):
        n = random.randint(2, 60); ans = "Có" if is_prime(n) else "Không"
        bank.add(g, "medium", "Số nguyên tố", f"{n} có phải là số nguyên tố không?", ans,
                 ["Có", "Không", "Vừa nguyên tố vừa hợp số", "Không xác định"],
                 f"{n} {'chỉ có ước 1 và chính nó' if ans=='Có' else 'có ước khác 1 và chính nó'} nên {'là' if ans=='Có' else 'không là'} số nguyên tố.")
    for _ in range(200):
        scale = random.choice([100, 1000, 10000]); onmap = random.randint(2, 9); ans = onmap * scale
        bank.add(g, "medium", "Tỉ lệ xích", f"Bản đồ tỉ lệ 1:{scale}. Trên bản đồ đo {onmap} cm thì thực tế dài bao nhiêu cm?", fmt(ans),
                 [fmt(x) for x in [onmap + scale, onmap, ans * 10]],
                 f"Thực tế = bản đồ x mẫu số tỉ lệ = {onmap} x {scale} = {ans} cm.")
    for _ in range(300):
        a = random.randint(-12, 12); b = random.randint(-12, 12); c = random.randint(2, 9); ans = (a + b) * c
        bank.add(g, "advanced", "Biểu thức số nguyên", f"({a} + {b}) x {c} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [c, abs(a) or 1, 2], allow_neg=True)],
                 f"Trong ngoặc trước: {a} + {b} = {a+b}, rồi x {c} = {ans}.")
    for _ in range(200):
        a = random.randint(-20, -1); ans = abs(a)
        bank.add(g, "advanced", "Giá trị tuyệt đối", f"|{a}| + |{ans}| = ?", fmt(2 * ans),
                 [fmt(x) for x in [0, ans, 2 * ans + 1]], f"|{a}| = {ans}; tổng = {2*ans}.")
    for _ in range(150):
        a = random.randint(2, 12); b = random.randint(2, 12); ans = a * a - b
        bank.add(g, "advanced", "Lũy thừa & phép tính", f"{a}^2 - {b} = ?", fmt(ans),
                 [fmt(x) for x in num_distractors(ans, [b, a, 2], allow_neg=True)],
                 f"{a}^2 = {a*a}, rồi - {b} = {ans}.")

# ============================================================
#  LỚP 7 (số hữu tỉ, tỉ lệ thức, hàm số, hình học góc...)
# ============================================================
def gen_g7():
    g = 7
    for _ in range(700):
        d = random.choice([2, 3, 4, 5, 6, 7, 8, 9]); a = random.randint(-9, 9); b = random.randint(-9, 9)
        if a == 0 or b == 0: continue
        ans = frac(a + b, d)
        bank.add(g, "basic", "Cộng số hữu tỉ", f"{frac(a,d)} + {frac(b,d)} = ?", ans,
                 [frac(a + b, 2 * d) if frac(a + b, 2 * d) != ans else f"{a+b}/{d+1}", frac(a * b, d), frac(a + b + 1, d)],
                 f"Cùng mẫu: cộng tử rồi rút gọn = {ans}.")
    for _ in range(500):
        d = random.choice([2, 3, 4, 5, 6, 9]); a = random.randint(-9, 9); b = random.randint(-9, 9)
        if a == 0 or b == 0: continue
        ans = frac(a - b, d)
        bank.add(g, "basic", "Trừ số hữu tỉ", f"{frac(a,d)} - {frac(b,d)} = ?", ans,
                 [frac(a - b, 2 * d) if frac(a - b, 2 * d) != ans else f"{a-b}/{d+1}", frac(a + b, d), frac(b - a, d)],
                 f"Cùng mẫu: trừ tử rồi rút gọn = {ans}.")
    for _ in range(300):
        k = random.randint(2, 40); ans = k
        bank.add(g, "basic", "Căn bậc hai", f"Căn bậc hai số học của {k*k} là bao nhiêu?", fmt(ans),
                 [fmt(x) for x in [k * k, k + 1, 2 * k]], f"√{k*k} = {k} vì {k} x {k} = {k*k}.")
    for _ in range(250):
        a = random.randint(-40, 40)
        if a == 0: continue
        ans = -a
        bank.add(g, "basic", "Số đối", f"Số đối của {a} là số nào?", fmt(ans),
                 [fmt(x) for x in [a, abs(a) + 1, 0]], f"Số đối của {a} là {ans} (đổi dấu).")
    for _ in range(250):
        a = random.randint(-30, -1); ans = abs(a)
        bank.add(g, "basic", "Giá trị tuyệt đối", f"|{a}| = ?", fmt(ans),
                 [fmt(x) for x in [a, 0, ans + 1]], f"|{a}| = {ans} (khoảng cách đến 0).")
    for _ in range(400):
        d1 = random.choice([2, 3, 4, 6]); d2 = random.choice([2, 3, 4, 6])
        a = random.randint(1, 5); b = random.randint(1, 5)
        num = a * d2 + b * d1; den = d1 * d2; ans = frac(num, den)
        bank.add(g, "medium", "Cộng phân số khác mẫu", f"{frac(a,d1)} + {frac(b,d2)} = ?", ans,
                 [frac(a + b, d1 + d2), frac(num + 1, den), frac(a * b, den)],
                 f"Quy đồng rồi cộng: {frac(a,d1)} + {frac(b,d2)} = {ans}.")
    for _ in range(300):
        a = random.randint(2, 9); b = random.randint(2, 9); t = random.randint(2, 6)
        c = a * t; x = b * t
        bank.add(g, "medium", "Tỉ lệ thức", f"Tìm x biết {a}/{b} = {c}/x", fmt(x),
                 [fmt(y) for y in num_distractors(x, [1, b, t])],
                 f"{a}/{b} = {c}/x ⇒ x = {b} x {c} : {a} = {x}.")
    for _ in range(250):
        a = random.randint(2, 9); x = random.randint(2, 12); ans = a * x
        bank.add(g, "medium", "Hàm số", f"Cho hàm số y = {a}x. Tính y khi x = {x}.", fmt(ans),
                 [fmt(y) for y in num_distractors(ans, [a, x, 1])], f"y = {a} x {x} = {ans}.")
    for _ in range(300):
        a = random.randint(30, 100); b = random.randint(20, 100)
        if a + b >= 175: continue
        ans = 180 - a - b
        bank.add(g, "medium", "Tổng ba góc tam giác", f"Tam giác có hai góc {a}° và {b}°. Góc còn lại bằng bao nhiêu độ?", fmt(ans),
                 [fmt(y) for y in [a + b, 180 - a, ans + 10]],
                 f"Tổng ba góc = 180° ⇒ góc còn lại = 180° - {a}° - {b}° = {ans}°.")
    for _ in range(250):
        a = random.randint(2, 9); b = random.randint(1, 12); x = random.randint(2, 12); ans = a * x + b
        bank.add(g, "advanced", "Hàm số bậc nhất", f"Cho hàm số y = {a}x + {b}. Tính y khi x = {x}.", fmt(ans),
                 [fmt(y) for y in num_distractors(ans, [b, a, x])], f"y = {a} x {x} + {b} = {ans}.")
    for _ in range(250):
        ang = random.randint(30, 150)
        bank.add(g, "advanced", "Góc so le trong", f"Hai đường thẳng song song bị cắt bởi một đường thẳng, một góc so le trong bằng {ang}°. Góc so le trong còn lại bằng bao nhiêu?", fmt(ang),
                 [fmt(y) for y in [180 - ang, ang + 10, 90]],
                 f"Hai góc so le trong với hai đường thẳng song song thì bằng nhau ⇒ {ang}°.")
    for _ in range(200):
        ang = random.randint(20, 160); ans = 180 - ang
        bank.add(g, "advanced", "Hai góc kề bù", f"Hai góc kề bù, một góc bằng {ang}°. Góc kia bằng bao nhiêu độ?", fmt(ans),
                 [fmt(y) for y in [ang, 90, ans + 10]],
                 f"Hai góc kề bù có tổng 180° ⇒ góc kia = 180° - {ang}° = {ans}°.")

for fn in (gen_g1, gen_g2, gen_g3, gen_g3b, gen_g4, gen_g5, gen_g6, gen_g7):
    fn()

# ---------- cân bằng số lượng theo mục tiêu ----------
TARGET = {"basic": 350, "medium": 250, "advanced": 100}
final = []
report = {}
ok = True
for grade in range(1, 8):
    report[grade] = {}
    for diff, tgt in TARGET.items():
        pool = [it for it in bank.items if it["grade"] == grade and it["difficulty"] == diff]
        random.shuffle(pool)
        chosen = pool[:tgt]
        report[grade][diff] = (len(pool), len(chosen))
        if len(chosen) < tgt:
            ok = False
        final.extend(chosen)

print("=== BÁO CÁO SỐ LƯỢNG (có sẵn / lấy dùng) ===")
for grade in range(1, 8):
    line = " | ".join(f"{d}: {report[grade][d][0]}/{report[grade][d][1]}" for d in TARGET)
    print(f"Lớp {grade}: {line}")
print("Tổng câu dùng:", len(final), "| Đủ mục tiêu:" , ok)

# ---------- xuất SQL ----------
def esc(s):
    return s.replace("'", "''")

with open("seed_cau_hoi.sql", "w", encoding="utf-8") as f:
    f.write("-- Ngân hàng câu hỏi Toán tiểu học (sinh tự động). Chạy SAU các schema.\n")
    f.write("do $$ begin\n"
            "  if to_regclass('public.session_answers') is not null then delete from session_answers; end if;\n"
            "  if to_regclass('public.study_sessions')  is not null then delete from study_sessions;  end if;\n"
            "  if to_regclass('public.assignments')      is not null then delete from assignments;      end if;\n"
            "  if to_regclass('public.student_answers')  is not null then delete from student_answers;  end if;\n"
            "  if to_regclass('public.questions')        is not null then delete from questions;        end if;\n"
            "end $$;\n")
    f.write("insert into questions (grade, difficulty, topic, content, options, correct_index, explanation) values\n")
    rows = []
    for it in final:
        opts = json.dumps(it["options"], ensure_ascii=False)
        rows.append("({g},'{d}','{t}','{c}','{o}'::jsonb,{ci},'{e}')".format(
            g=it["grade"], d=it["difficulty"], t=esc(it["topic"]),
            c=esc(it["content"]), o=esc(opts), ci=it["correct_index"], e=esc(it["explanation"])))
    f.write(",\n".join(rows) + ";\n")

print("Đã ghi seed_cau_hoi.sql")
