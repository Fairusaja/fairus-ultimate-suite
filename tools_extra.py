"""Tool tambahan FAIRUS SUITE: matematika lengkap + alat bantu harian."""
import ast
import math
import operator as op
import random
import re
import secrets
import string
from collections import Counter
from functools import reduce

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from fx import page_title


# ============ fungsi murni (bisa dites tanpa Streamlit) ============
def num(v, d=6):
    """Format angka: pemisah ribuan, desimal dipangkas, bilangan raksasa jadi notasi ilmiah."""
    if isinstance(v, complex):
        sign = "+" if v.imag >= 0 else "−"
        return f"{num(v.real, d)} {sign} {num(abs(v.imag), d)}i"
    if isinstance(v, (int, np.integer)):
        s = str(abs(int(v)))
        if len(s) > 24:
            return f"{'-' if v < 0 else ''}{s[0]}.{s[1:6]}e+{len(s) - 1}"
        return f"{int(v):,}"
    v = float(v)
    if math.isnan(v) or math.isinf(v):
        return str(v)
    if abs(v) >= 1e15 or (v != 0 and abs(v) < 1e-9):
        return f"{v:.6e}"
    s = f"{v:,.{d}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


_BIN = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv,
        ast.Pow: op.pow, ast.Mod: op.mod, ast.FloorDiv: op.floordiv}
_UN = {ast.USub: op.neg, ast.UAdd: op.pos}


def _fact(v):
    n = int(v)
    if n != v or n < 0 or n > 3000:
        raise ValueError("Faktorial hanya untuk bilangan bulat 0 sampai 3000.")
    return math.factorial(n)


def _env(deg=False, x=None):
    r = math.radians if deg else (lambda v: v)
    g = math.degrees if deg else (lambda v: v)

    def tan(v):
        a = r(v)
        if abs(math.cos(a)) < 1e-12:
            raise ValueError("tan tidak terdefinisi pada sudut ini.")
        return math.tan(a)

    env = {
        "sin": lambda v: math.sin(r(v)), "cos": lambda v: math.cos(r(v)), "tan": tan,
        "asin": lambda v: g(math.asin(v)), "acos": lambda v: g(math.acos(v)),
        "atan": lambda v: g(math.atan(v)),
        "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
        "sqrt": math.sqrt, "cbrt": lambda v: math.copysign(abs(v) ** (1 / 3), v),
        "ln": math.log, "log": math.log10, "log2": math.log2, "exp": math.exp,
        "abs": abs, "floor": math.floor, "ceil": math.ceil, "round": round,
        "fact": _fact, "gcd": math.gcd, "lcm": math.lcm,
        "pi": math.pi, "e": math.e,
    }
    if x is not None:
        env["x"] = x
    return env


def _ev(node, env):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
        l, r = _ev(node.left, env), _ev(node.right, env)
        if isinstance(node.op, ast.Pow):
            if abs(r) > 10000:
                raise ValueError("Pangkat terlalu besar.")
            if isinstance(l, int) and isinstance(r, int) and abs(l) > 1 and r * math.log10(abs(l)) > 5000:
                raise ValueError("Hasil terlalu besar.")
        return _BIN[type(node.op)](l, r)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UN:
        return _UN[type(node.op)](_ev(node.operand, env))
    if isinstance(node, ast.Name):
        if node.id in env and not callable(env[node.id]):
            return env[node.id]
        raise ValueError(f"'{node.id}' tidak dikenal. Variabel yang boleh: x. Gunakan * untuk perkalian, contoh 2*pi.")
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        fn = env.get(node.func.id)
        if callable(fn):
            return fn(*[_ev(a, env) for a in node.args])
        raise ValueError(f"Fungsi '{node.func.id}' tidak tersedia.")
    raise ValueError("Bentuk ekspresi ini belum didukung.")


def _prep(expr):
    return (expr.replace("^", "**").replace("×", "*").replace("÷", "/").replace("−", "-")
                .replace("√", "sqrt").replace("π", "pi").strip())


def make_fn(expr, deg=False):
    """Kompilasi ekspresi sekali, kembalikan f(x). Aman: tanpa eval()."""
    tree = ast.parse(_prep(expr), mode="eval")
    return lambda x=None: _ev(tree.body, _env(deg, x))


def safe_eval(expr, deg=False, x=None):
    return make_fn(expr, deg)(x)


def explain(e):
    if isinstance(e, ZeroDivisionError):
        return "Tidak bisa membagi dengan nol."
    if isinstance(e, OverflowError):
        return "Hasilnya terlalu besar untuk dihitung."
    if isinstance(e, SyntaxError):
        return "Penulisan belum benar. Contoh: sin(30) + 2^3. Perkalian harus ditulis, misalnya 2*pi, bukan 2pi."
    if isinstance(e, (ValueError, TypeError)) and str(e) and "math domain" not in str(e):
        return str(e)
    return "Nilai berada di luar jangkauan fungsi (misalnya akar atau log dari bilangan negatif)."


def parse_matrix(text):
    rows = [r for r in re.split(r"[\n;]+", text.strip()) if r.strip()]
    if not rows:
        raise ValueError("Isi matriks dulu.")
    mat = [[float(v) for v in re.split(r"[,\s]+", r.strip()) if v] for r in rows]
    if len({len(r) for r in mat}) != 1:
        raise ValueError("Setiap baris harus punya jumlah angka yang sama.")
    return np.array(mat, dtype=float)


def factorize(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def divisors_from(f):
    divs = [1]
    for p, k in f.items():
        divs = [d * p ** i for d in divs for i in range(k + 1)]
    return sorted(divs)


def sieve(n):
    flags = bytearray([1]) * (n + 1)
    flags[:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if flags[i]:
            flags[i * i::i] = bytearray(len(flags[i * i::i]))
    return [i for i, v in enumerate(flags) if v]


def entropy_bits(length, pool):
    return length * math.log2(pool) if pool > 1 else 0.0


GRADES = {"A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7, "C+": 2.3, "C": 2.0, "D": 1.0, "E": 0.0}


# ============ halaman ============
def page_ilmiah():
    page_title("🔬 Kalkulator Ilmiah")
    c1, c2 = st.columns([3, 1])
    expr = c1.text_input("Ketik rumus", "sin(30) + sqrt(16) * 2^3", key="sci_expr")
    deg = c2.radio("Satuan sudut", ["Derajat", "Radian"], key="sci_deg") == "Derajat"
    try:
        val = safe_eval(expr, deg)
        st.success(f"{expr} = **{num(val)}**")
    except Exception as e:  # noqa: BLE001
        st.error(explain(e))
    with st.expander("Fungsi dan simbol yang bisa dipakai"):
        st.markdown(
            "- Operator: `+ − * / ^ %` dan tanda kurung\n"
            "- Trigonometri: `sin cos tan asin acos atan sinh cosh tanh`\n"
            "- Akar dan log: `sqrt cbrt ln log log2 exp`\n"
            "- Lainnya: `abs floor ceil round fact gcd lcm`\n"
            "- Konstanta: `pi` dan `e`\n"
            "- Perkalian harus ditulis, contoh `2*pi`, bukan `2pi`."
        )


def page_persamaan():
    page_title("🧩 Persamaan & Sistem")
    t1, t2, t3 = st.tabs(["Linear", "Polinomial", "Sistem persamaan"])
    with t1:
        st.write("Bentuk: **a·x + b = c**")
        a = st.number_input("a", value=2.0, key="lin_a")
        b = st.number_input("b", value=3.0, key="lin_b")
        c = st.number_input("c", value=11.0, key="lin_c")
        if a == 0:
            st.error("Nilai a tidak boleh nol.")
        else:
            st.success(f"x = (c − b) / a = **{num((c - b) / a)}**")
    with t2:
        st.write("Masukkan koefisien dari pangkat tertinggi, dipisah koma.")
        raw = st.text_input("Koefisien", "1, -6, 11, -6", key="poly_c")
        st.caption("Contoh: 1, -6, 11, -6 berarti x³ − 6x² + 11x − 6 = 0")
        try:
            coefs = np.trim_zeros([float(v) for v in raw.split(",") if v.strip()], "f")
            if len(coefs) < 2 or len(coefs) > 9:
                raise ValueError
            roots = np.roots(coefs)
            for i, r in enumerate(roots, 1):
                r = complex(np.round(r, 8))
                st.write(f"**x{i}** = {num(r.real) if abs(r.imag) < 1e-9 else num(r)}")
            st.caption(f"Derajat polinomial: {len(coefs) - 1}")
        except ValueError:
            st.error("Isi 2 sampai 9 koefisien angka, contoh: 1, -3, 2")
    with t3:
        n = st.radio("Jumlah variabel", [2, 3], horizontal=True, key="sys_n")
        default = "2, 1, 5\n1, -1, 1" if n == 2 else "1, 1, 1, 6\n0, 2, 5, -4\n2, 5, -1, 27"
        st.write("Satu persamaan per baris: koefisien lalu hasil. Contoh `2, 1, 5` berarti 2x + y = 5.")
        text = st.text_area("Persamaan", default, key=f"sys_t{n}", height=130)
        try:
            m = parse_matrix(text)
            if m.shape != (n, n + 1):
                raise ValueError(f"Butuh {n} baris dengan {n + 1} angka per baris.")
            sol = np.linalg.solve(m[:, :n], m[:, n])
            st.success("   ".join(f"{name} = **{num(v)}**" for name, v in zip("xyz", sol)))
        except np.linalg.LinAlgError:
            st.error("Sistem ini tidak punya satu solusi tunggal (determinan 0).")
        except ValueError as e:
            st.error(str(e) or "Format belum benar.")


def page_matriks():
    page_title("🔢 Kalkulator Matriks")
    c1, c2 = st.columns(2)
    ta = c1.text_area("Matriks A", "1 2\n3 4", key="mx_a", height=120)
    tb = c2.text_area("Matriks B", "5 6\n7 8", key="mx_b", height=120)
    st.caption("Pisahkan angka dengan spasi atau koma, satu baris per baris matriks.")
    ops = ["A + B", "A − B", "A × B", "Determinan A", "Invers A", "Transpos A"]
    pick = st.radio("Operasi", ops, horizontal=True, key="mx_op")
    try:
        A = parse_matrix(ta)
        B = parse_matrix(tb) if pick in ops[:3] else None
        if pick in ops[:2] and A.shape != B.shape:
            raise ValueError("Ukuran A dan B harus sama.")
        if pick == ops[2] and A.shape[1] != B.shape[0]:
            raise ValueError("Jumlah kolom A harus sama dengan jumlah baris B.")
        if pick in ops[3:5] and A.shape[0] != A.shape[1]:
            raise ValueError("Matriks A harus persegi.")
        if pick == ops[3]:
            st.success(f"det(A) = **{num(np.linalg.det(A))}**")
        else:
            res = {ops[0]: lambda: A + B, ops[1]: lambda: A - B, ops[2]: lambda: A @ B,
                   ops[4]: lambda: np.linalg.inv(A), ops[5]: lambda: A.T}[pick]()
            st.dataframe(pd.DataFrame(np.round(res, 6)))
            st.success("Hasil perhitungan matriks sudah siap.")
    except np.linalg.LinAlgError:
        st.error("Matriks singular (determinan 0), jadi inversnya tidak ada.")
    except ValueError as e:
        st.error(str(e) or "Format matriks belum benar.")


def page_kalkulus():
    page_title("📉 Kalkulus & Grafik")
    fx_text = st.text_input("Fungsi f(x)", "x^2 + 3*x", key="kal_f", help="Pakai x sebagai variabel, contoh sin(x)/x")
    try:
        f = make_fn(fx_text)
        f(1.0)
    except Exception as e:  # noqa: BLE001
        st.error(explain(e))
        return
    t1, t2, t3, t4 = st.tabs(["Turunan", "Integral", "Limit", "Grafik"])
    with t1:
        x0 = st.number_input("Titik x₀", value=2.0, key="kal_x0")
        try:
            h = 1e-5
            d1 = (f(x0 + h) - f(x0 - h)) / (2 * h)
            d2 = (f(x0 + 1e-4) - 2 * f(x0) + f(x0 - 1e-4)) / 1e-8
            c1, c2 = st.columns(2)
            c1.metric("f′(x₀)", num(d1, 4))
            c2.metric("f″(x₀)", num(d2, 2))
            st.success(f"Garis singgung: y = {num(d1, 4)}·(x − {num(x0)}) + {num(f(x0), 4)}")
        except Exception as e:  # noqa: BLE001
            st.error(explain(e))
    with t2:
        c1, c2 = st.columns(2)
        a = c1.number_input("Batas bawah", value=0.0, key="kal_a")
        b = c2.number_input("Batas atas", value=3.0, key="kal_b")
        try:
            n = 2000
            hh = (b - a) / n
            s = f(a) + f(b) + 4 * sum(f(a + (2 * i - 1) * hh) for i in range(1, n // 2 + 1)) \
                + 2 * sum(f(a + 2 * i * hh) for i in range(1, n // 2))
            st.success(f"∫ f(x) dx dari {num(a)} sampai {num(b)} ≈ **{num(s * hh / 3, 5)}**")
            st.caption("Dihitung numerik dengan metode Simpson (2000 langkah).")
        except Exception as e:  # noqa: BLE001
            st.error(explain(e))
    with t3:
        x0 = st.number_input("x mendekati", value=0.0, key="kal_lx")
        inf = st.checkbox("x menuju tak hingga (∞)", key="kal_inf")
        try:
            if inf:
                v1, v2 = f(1e6), f(1e9)
                if abs(v1 - v2) < 1e-3 * (1 + abs(v2)):
                    st.success(f"Limit mendekati **{num(v2, 5)}**")
                else:
                    st.warning("Nilainya tidak menuju satu angka tertentu (divergen).")
            else:
                left, right = f(x0 - 1e-7), f(x0 + 1e-7)
                if abs(left - right) < 1e-4 * (1 + abs(left)):
                    st.success(f"Limit ≈ **{num((left + right) / 2, 5)}**")
                else:
                    st.warning(f"Limit kiri ({num(left, 4)}) tidak sama dengan limit kanan ({num(right, 4)}).")
        except Exception as e:  # noqa: BLE001
            st.error(explain(e))
    with t4:
        c1, c2 = st.columns(2)
        lo = c1.number_input("x awal", value=-5.0, key="kal_lo")
        hi = c2.number_input("x akhir", value=5.0, key="kal_hi")
        if hi <= lo:
            st.error("x akhir harus lebih besar dari x awal.")
        else:
            xs = np.linspace(lo, hi, 300)
            ys = []
            for v in xs:
                try:
                    ys.append(float(f(float(v))))
                except Exception:  # noqa: BLE001
                    ys.append(float("nan"))
            st.line_chart(pd.DataFrame({"f(x)": ys}, index=np.round(xs, 3)))


def page_peluang():
    page_title("🎲 Peluang & Kombinatorika")
    t1, t2 = st.tabs(["Permutasi & kombinasi", "Distribusi binomial"])
    with t1:
        c1, c2 = st.columns(2)
        n = int(c1.number_input("n (jumlah objek)", 0, 1000, 10, 1, key="pk_n"))
        r = int(c2.number_input("r (diambil)", 0, 1000, 3, 1, key="pk_r"))
        if r > n:
            st.error("r tidak boleh lebih besar dari n.")
        else:
            a, b = st.columns(2)
            a.metric("n!", num(math.factorial(n)))
            b.metric("Permutasi P(n,r)", num(math.perm(n, r)))
            a.metric("Kombinasi C(n,r)", num(math.comb(n, r)))
            b.metric("Pengulangan nʳ", num(n ** r))
        word = st.text_input("Permutasi unsur yang sama (contoh: MATEMATIKA)", "MATEMATIKA", key="pk_w")
        if word.strip():
            cnt = Counter(word.strip().upper())
            total = math.factorial(sum(cnt.values())) // reduce(op.mul, (math.factorial(v) for v in cnt.values()), 1)
            st.success(f"Susunan huruf berbeda dari **{word.strip().upper()}**: **{num(total)}**")
    with t2:
        n = int(st.number_input("Jumlah percobaan (n)", 1, 1000, 10, 1, key="bn_n"))
        p = st.slider("Peluang sukses (p)", 0.0, 1.0, 0.5, 0.01, key="bn_p")
        k = int(st.number_input("Jumlah sukses (k)", 0, n, min(3, n), 1, key="bn_k"))
        pmf = [math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
        a, b = st.columns(2)
        a.metric("P(X = k)", num(pmf[k], 6))
        b.metric("P(X ≤ k)", num(sum(pmf[:k + 1]), 6))
        a.metric("Rata-rata np", num(n * p))
        b.metric("Varians npq", num(n * p * (1 - p)))
        if n <= 100:
            st.bar_chart(pd.DataFrame({"P(X = k)": pmf}))


def page_bilangan():
    page_title("🔍 Teori Bilangan")
    t1, t2, t3 = st.tabs(["Analisis bilangan", "Deret & prima", "FPB/KPK banyak bilangan"])
    with t1:
        n = int(st.number_input("Bilangan bulat positif", 1, 10 ** 12, 360, 1, key="tb_n"))
        f = factorize(n)
        divs = divisors_from(f)
        prime = n > 1 and f == {n: 1}
        st.success(f"{num(n)} **{'adalah' if prime else 'bukan'}** bilangan prima.")
        if n > 1:
            st.write("**Faktorisasi prima:** " + " × ".join(f"{p}^{k}" if k > 1 else str(p) for p, k in f.items()))
        a, b, c = st.columns(3)
        a.metric("Jumlah faktor", len(divs))
        b.metric("Jumlah semua faktor", num(sum(divs)))
        phi = n
        for p in f:
            phi = phi // p * (p - 1)
        c.metric("φ(n) Euler", num(phi))
        if len(divs) <= 120:
            st.write("**Semua faktor:** " + ", ".join(map(str, divs)))
    with t2:
        mode = st.radio("Pilih", ["Bilangan prima", "Fibonacci", "Collatz"], horizontal=True, key="tb_m")
        if mode == "Bilangan prima":
            top = int(st.number_input("Cari prima sampai", 2, 200000, 100, 1, key="tb_p"))
            ps = sieve(top)
            st.success(f"Ada **{len(ps)}** bilangan prima sampai {num(top)}.")
            st.write(", ".join(map(str, ps[:200])) + (" ..." if len(ps) > 200 else ""))
        elif mode == "Fibonacci":
            k = int(st.number_input("Jumlah suku", 2, 300, 15, 1, key="tb_f"))
            seq = [0, 1]
            while len(seq) < k:
                seq.append(seq[-1] + seq[-2])
            st.write(", ".join(num(v) for v in seq[:k]))
            st.caption(f"Suku ke-{k}: {num(seq[k - 1])}")
        else:
            s = int(st.number_input("Mulai dari", 1, 10 ** 9, 27, 1, key="tb_c"))
            seq = [s]
            while seq[-1] != 1 and len(seq) < 5000:
                seq.append(seq[-1] // 2 if seq[-1] % 2 == 0 else 3 * seq[-1] + 1)
            st.success(f"Sampai angka 1 butuh **{len(seq) - 1}** langkah, nilai tertinggi {num(max(seq))}.")
            st.line_chart(pd.DataFrame({"nilai": seq}))
    with t3:
        raw = st.text_input("Bilangan dipisah koma", "12, 18, 30", key="tb_g")
        try:
            vals = [int(v) for v in raw.split(",") if v.strip()]
            if len(vals) < 2 or any(v <= 0 for v in vals):
                raise ValueError
            a, b = st.columns(2)
            a.metric("FPB", num(reduce(math.gcd, vals)))
            b.metric("KPK", num(reduce(math.lcm, vals)))
        except ValueError:
            st.error("Isi minimal dua bilangan bulat positif, contoh: 12, 18, 30")


def page_ipk():
    page_title("🎓 Hitung IPK")
    st.caption("Ubah tabel di bawah. Tambah baris dengan klik baris kosong paling bawah.")
    df = pd.DataFrame({"Mata kuliah": ["Matematika Dasar", "Pemrograman", "Bahasa Inggris"],
                       "SKS": [3, 3, 2], "Nilai": ["A", "B+", "A-"]})
    edited = st.data_editor(
        df, num_rows="dynamic", key="ipk_tbl",
        column_config={
            "SKS": st.column_config.NumberColumn(min_value=1, max_value=6, step=1),
            "Nilai": st.column_config.SelectboxColumn(options=list(GRADES), required=True),
        },
    )
    rows = edited.dropna(subset=["SKS", "Nilai"])
    rows = rows[rows["Nilai"].isin(GRADES)]
    sks = rows["SKS"].astype(float)
    total = float(sks.sum())
    ips = float((sks * rows["Nilai"].map(GRADES)).sum() / total) if total else 0.0
    with st.expander("Gabungkan dengan semester sebelumnya"):
        c1, c2 = st.columns(2)
        prev_sks = c1.number_input("Total SKS sebelumnya", 0, 300, 0, 1, key="ipk_ps")
        prev_ipk = c2.number_input("IPK sebelumnya", 0.0, 4.0, 0.0, 0.01, key="ipk_pi")
    cum_sks = total + prev_sks
    ipk = (ips * total + prev_ipk * prev_sks) / cum_sks if cum_sks else 0.0
    a, b, c = st.columns(3)
    a.metric("IPS semester ini", f"{ips:.2f}")
    b.metric("IPK kumulatif", f"{ipk:.2f}")
    c.metric("Total SKS", num(cum_sks))
    st.caption("Skala nilai: A=4, A-=3.7, B+=3.3, B=3, B-=2.7, C+=2.3, C=2, D=1, E=0. Skala kampus bisa berbeda.")


def page_tagihan():
    page_title("🧾 Bagi Tagihan")
    total = st.number_input("Total makanan/minuman (Rp)", 0.0, value=250000.0, step=5000.0, key="bt_t")
    c1, c2 = st.columns(2)
    tax = c1.number_input("Pajak (%)", 0.0, 100.0, 10.0, 0.5, key="bt_x")
    svc = c2.number_input("Servis (%)", 0.0, 100.0, 5.0, 0.5, key="bt_s")
    people = int(st.number_input("Jumlah orang", 1, 100, 4, 1, key="bt_p"))
    step = st.radio("Pembulatan per orang", ["Tidak", "Rp 500", "Rp 1.000"], horizontal=True, key="bt_r")
    grand = total * (1 + tax / 100 + svc / 100)
    per = grand / people
    unit = {"Tidak": 0, "Rp 500": 500, "Rp 1.000": 1000}[step]
    if unit:
        per = math.ceil(per / unit) * unit
    st.success(f"Tiap orang bayar **Rp {num(per, 0)}**")
    a, b, c = st.columns(3)
    a.metric("Pajak + servis", f"Rp {num(grand - total, 0)}")
    b.metric("Total tagihan", f"Rp {num(grand, 0)}")
    c.metric("Kelebihan bayar", f"Rp {num(per * people - grand, 0)}")


def page_password():
    page_title("🔐 Pembuat Password")
    length = st.slider("Panjang", 8, 64, 16, key="pw_len")
    c1, c2 = st.columns(2)
    sets = [(c1.checkbox("Huruf besar", True, key="pw_u"), string.ascii_uppercase),
            (c1.checkbox("Huruf kecil", True, key="pw_l"), string.ascii_lowercase),
            (c2.checkbox("Angka", True, key="pw_d"), string.digits),
            (c2.checkbox("Simbol", True, key="pw_s"), "!@#$%^&*()-_=+[]{};:,.?")]
    pools = [chars for on, chars in sets if on]
    if st.button("Buat password baru", type="primary", key="pw_go") or "pw_val" not in st.session_state:
        if pools:
            pick = [secrets.choice(p) for p in pools]
            allc = "".join(pools)
            pick += [secrets.choice(allc) for _ in range(length - len(pick))]
            secrets.SystemRandom().shuffle(pick)
            st.session_state.pw_val = "".join(pick)
    if not pools:
        st.error("Pilih minimal satu jenis karakter.")
        return
    bits = entropy_bits(length, len("".join(pools)))
    label = "lemah" if bits < 40 else "sedang" if bits < 60 else "kuat" if bits < 80 else "sangat kuat"
    st.code(st.session_state.get("pw_val", ""), language=None)
    st.success(f"Kekuatan: **{label}** (± {bits:.0f} bit)")
    st.caption("Dibuat di sesi ini saja dan tidak disimpan. Salin ke pengelola password milikmu.")


def page_acak():
    page_title("🎡 Pengacak")
    t1, t2, t3, t4 = st.tabs(["Koin", "Dadu", "Pilih / bagi tim", "Angka acak"])
    with t1:
        n = int(st.number_input("Jumlah lemparan", 1, 1000, 1, 1, key="rc_n"))
        if st.button("Lempar koin", type="primary", key="rc_go"):
            res = [random.choice(["Gambar", "Angka"]) for _ in range(n)]
            if n == 1:
                st.success(f"Hasil: **{res[0]}**")
            else:
                st.success(f"Gambar **{res.count('Gambar')}** kali, Angka **{res.count('Angka')}** kali")
    with t2:
        c1, c2 = st.columns(2)
        k = int(c1.number_input("Jumlah dadu", 1, 20, 2, 1, key="rd_k"))
        sides = int(c2.number_input("Sisi dadu", 2, 100, 6, 1, key="rd_s"))
        if st.button("Lempar dadu", type="primary", key="rd_go"):
            rolls = [random.randint(1, sides) for _ in range(k)]
            st.success(f"Hasil: **{' + '.join(map(str, rolls))} = {sum(rolls)}**")
    with t3:
        text = st.text_area("Daftar nama (satu per baris)", "Andi\nBudi\nCitra\nDewi\nEko\nFani", key="rn_t", height=130)
        names = [x.strip() for x in text.splitlines() if x.strip()]
        mode = st.radio("Mau apa?", ["Pilih satu nama", "Bagi jadi tim"], horizontal=True, key="rn_m")
        teams = int(st.number_input("Jumlah tim", 2, 20, 2, 1, key="rn_k")) if mode == "Bagi jadi tim" else 0
        if st.button("Acak sekarang", type="primary", key="rn_go"):
            if not names:
                st.error("Isi minimal satu nama.")
            elif mode == "Pilih satu nama":
                st.success(f"Terpilih: **{random.choice(names)}**")
            elif teams > len(names):
                st.error("Jumlah tim lebih banyak dari jumlah nama.")
            else:
                random.shuffle(names)
                for i in range(teams):
                    st.write(f"**Tim {i + 1}:** " + ", ".join(names[i::teams]))
                st.success("Tim sudah dibagi.")
    with t4:
        c1, c2, c3 = st.columns(3)
        lo = int(c1.number_input("Dari", value=1, step=1, key="ra_lo"))
        hi = int(c2.number_input("Sampai", value=100, step=1, key="ra_hi"))
        cnt = int(c3.number_input("Banyaknya", 1, 1000, 5, 1, key="ra_n"))
        uniq = st.checkbox("Tanpa angka kembar", True, key="ra_u")
        if st.button("Buat angka", type="primary", key="ra_go"):
            if hi < lo:
                st.error("Batas atas harus lebih besar dari batas bawah.")
            elif uniq and cnt > hi - lo + 1:
                st.error("Banyaknya melebihi jumlah angka yang tersedia.")
            else:
                vals = random.sample(range(lo, hi + 1), cnt) if uniq else [random.randint(lo, hi) for _ in range(cnt)]
                st.success("Hasil: **" + ", ".join(map(str, vals)) + "**")


def page_teks():
    page_title("🔤 Alat Teks")
    text = st.text_area("Tempel teksmu di sini", "Belajar itu seru.\nBelajar itu seru.\nMari berlatih setiap hari!", key="tx_t", height=150)
    words = len(text.split())
    a, b, c = st.columns(3)
    a.metric("Kata", words)
    b.metric("Karakter", len(text))
    c.metric("Tanpa spasi", len(re.sub(r"\s", "", text)))
    a.metric("Kalimat", len(re.findall(r"[.!?]+(?:\s|$)", text)))
    b.metric("Paragraf", len([p for p in re.split(r"\n\s*\n", text) if p.strip()]) if text.strip() else 0)
    c.metric("Waktu baca", f"{max(1, round(words / 200))} menit" if words else "0 menit")
    pick = st.selectbox("Ubah teks", ["HURUF BESAR", "huruf kecil", "Awal Kata Besar", "Hapus baris kembar",
                                       "Urutkan baris A-Z", "Balik urutan baris", "Hapus spasi berlebih"], key="tx_m")
    lines = text.splitlines()
    out = {
        "HURUF BESAR": text.upper(), "huruf kecil": text.lower(), "Awal Kata Besar": text.title(),
        "Hapus baris kembar": "\n".join(dict.fromkeys(lines)),
        "Urutkan baris A-Z": "\n".join(sorted(lines, key=str.lower)),
        "Balik urutan baris": "\n".join(reversed(lines)),
        "Hapus spasi berlebih": "\n".join(" ".join(l.split()) for l in lines),
    }[pick]
    st.code(out, language=None)


_FOKUS = """
<link href="https://fonts.googleapis.com/css2?family=Gabarito:wght@600..900&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}body{margin:0;font-family:'Gabarito',system-ui,sans-serif;color:#0F1B3D;text-align:center}
.modes{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin:6px 6px 14px}
.modes button,.ctl button{font:700 15px 'Gabarito',sans-serif;border:2px solid #0F1B3D;border-radius:999px;padding:8px 16px;background:#fff;color:#0F1B3D;box-shadow:3px 3px 0 #0F1B3D;cursor:pointer;transition:transform .12s,box-shadow .12s}
.modes button:hover,.ctl button:hover{transform:translate(-1px,-1px);box-shadow:5px 5px 0 #0F1B3D}
.modes button:active,.ctl button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 #0F1B3D}
.modes .on{background:#0F1B3D;color:#fff}
.ctl #go{background:#2447F5;color:#fff}
.ring{position:relative;width:230px;height:230px;margin:0 auto}
svg{transform:rotate(-90deg)}circle{fill:none;stroke-width:14}
.bg{stroke:#DCE4FF}#ring{stroke:#2447F5;stroke-linecap:round;transition:stroke .3s}
#time{position:absolute;inset:0;display:grid;place-items:center;font-size:54px;font-weight:900;letter-spacing:-1px}
.ctl{display:flex;gap:10px;justify-content:center;margin:18px 0 8px}
#msg{margin:8px 0;font-size:15px;color:#55627F;min-height:22px}
</style>
<div class="modes"><button class="on" data-m="25">Fokus 25</button><button data-m="5">Istirahat 5</button><button data-m="15">Panjang 15</button></div>
<div class="ring"><svg width="230" height="230" viewBox="0 0 230 230"><circle class="bg" cx="115" cy="115" r="100"/><circle id="ring" cx="115" cy="115" r="100" stroke-dasharray="628.3" stroke-dashoffset="0"/></svg><div id="time">25:00</div></div>
<div class="ctl"><button id="go">Mulai</button><button id="rs">Reset</button></div>
<div id="msg">Siap fokus?</div>
<script>
var C=628.3,mins=25,left=mins*60,run=false,end=0,iv=null,done=0;
var $=function(i){return document.getElementById(i)};
function beep(){try{var a=new (window.AudioContext||window.webkitAudioContext)();[659,784,1046].forEach(function(f,i){var o=a.createOscillator(),g=a.createGain(),t=a.currentTime+i*.22;o.frequency.value=f;g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.2,t+.02);g.gain.exponentialRampToValueAtTime(.0001,t+.3);o.connect(g);g.connect(a.destination);o.start(t);o.stop(t+.32)})}catch(e){}}
function draw(){var m=Math.floor(left/60),s=Math.ceil(left%60);if(s===60){m++;s=0}$('time').textContent=('0'+m).slice(-2)+':'+('0'+s).slice(-2);$('ring').style.strokeDashoffset=C*(1-left/(mins*60))}
function stop(){run=false;clearInterval(iv);$('go').textContent='Mulai'}
function tick(){left=Math.max(0,(end-Date.now())/1000);draw();if(left<=0){stop();beep();if(mins===25)done++;$('msg').textContent=mins===25?'Sesi selesai! Total hari ini: '+done+'. Waktunya istirahat.':'Istirahat selesai, lanjut lagi?'}}
$('go').onclick=function(){if(run){stop();$('msg').textContent='Dijeda.';return}if(left<=0)left=mins*60;end=Date.now()+left*1000;run=true;$('go').textContent='Jeda';$('msg').textContent=mins===25?'Fokus dulu, ya.':'Santai sebentar.';iv=setInterval(tick,200)};
$('rs').onclick=function(){stop();left=mins*60;draw();$('msg').textContent='Siap fokus?'};
document.querySelectorAll('.modes button').forEach(function(b){b.onclick=function(){document.querySelectorAll('.modes button').forEach(function(x){x.classList.remove('on')});b.classList.add('on');mins=+b.dataset.m;stop();left=mins*60;draw();$('ring').style.stroke=mins===25?'#2447F5':'#0F1B3D';$('msg').textContent='Siap?'}});
draw();
</script>
"""


def page_fokus():
    page_title("🍅 Timer Fokus")
    components.html(_FOKUS, height=450)
    st.caption("Timer berjalan selama halaman ini terbuka. Pindah halaman akan mengatur ulang timer.")
