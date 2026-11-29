"""Asisten belajar lokal berbasis aturan; tidak mengirim pesan ke layanan luar."""
import ast, operator, re
_BIN={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow,ast.Mod:operator.mod,ast.FloorDiv:operator.floordiv}
_UN={ast.UAdd:operator.pos,ast.USub:operator.neg}

def safe_calculate(expression):
    expression=expression.replace("×","*").replace("÷","/").replace("^","**")
    tree=ast.parse(expression,mode="eval")
    def walk(node):
        if isinstance(node,ast.Expression): return walk(node.body)
        if isinstance(node,ast.Constant) and isinstance(node.value,(int,float)): return node.value
        if isinstance(node,ast.BinOp) and type(node.op) in _BIN:
            a,b=walk(node.left),walk(node.right)
            if isinstance(node.op,ast.Pow) and abs(b)>12: raise ValueError("Pangkat terlalu besar untuk chatbot lokal.")
            return _BIN[type(node.op)](a,b)
        if isinstance(node,ast.UnaryOp) and type(node.op) in _UN: return _UN[type(node.op)](walk(node.operand))
        raise ValueError("Ekspresi tidak didukung. Gunakan angka dan + - * / ^ %.")
    result=walk(tree)
    if abs(result)>1e100: raise ValueError("Hasil terlalu besar.")
    return result

def reply(message):
    q=message.strip().lower()
    if not q: return "Tulis pertanyaan terlebih dahulu."
    candidate=q.replace("hitung","").replace("berapa","").replace("hasil","").strip(" ?=:")
    if re.fullmatch(r"[0-9.() +\-*/×÷%^]+",candidate) and re.search(r"[+\-*/×÷%^]",candidate):
        try: return f"Hasil perhitungan: **{safe_calculate(candidate):,.8g}**"
        except Exception as exc: return f"Aku belum bisa menghitung itu: {exc}"
    rules=[
      (("fpb","faktor persekutuan terbesar"),"FPB adalah faktor terbesar yang membagi dua bilangan atau lebih tanpa sisa. Tulis faktor masing-masing bilangan, lalu pilih faktor persekutuan terbesar."),
      (("kpk","kelipatan persekutuan terkecil"),"KPK adalah kelipatan positif terkecil yang sama dari dua bilangan atau lebih. Kamu bisa mencari dengan daftar kelipatan atau faktorisasi prima."),
      (("persamaan kuadrat","kuadrat"),"Bentuk umum persamaan kuadrat adalah ax² + bx + c = 0, dengan a ≠ 0. Diskriminan D = b² − 4ac. Akar real: x = (−b ± √D)/(2a) jika D ≥ 0."),
      (("turunan","derivative"),"Turunan menyatakan laju perubahan fungsi. Aturan pangkat: jika f(x)=xⁿ, maka f′(x)=n·xⁿ⁻¹. Konstanta turunannya 0."),
      (("bunga majemuk",),"Rumus bunga majemuk A = P(1 + r/n)^(nt), dengan r dalam bentuk desimal."),
      (("python","print"),"Di Python, print() menampilkan informasi. Contoh: print('Halo, Fairus!'). Teks ditulis di dalam tanda kutip."),
      (("pseudocode",),"Pseudocode adalah penulisan langkah algoritma dengan bahasa sederhana yang menyerupai kode, tetapi tidak terikat sintaks bahasa pemrograman tertentu."),
      (("halo","hai","hello"),"Halo! Aku FAIRUS AI versi lokal. Aku bisa membantu rumus dasar, istilah matematika, dan Python sederhana."),
      (("bantuan","help","bisa apa"),"Aku bisa menjelaskan FPB/KPK, persamaan kuadrat, turunan, bunga majemuk, pseudocode, Python dasar, dan aritmetika."),
    ]
    for keys,answer in rules:
        if any(k in q for k in keys): return answer
    return "Aku belum punya materi yang cocok. Coba tanyakan FPB, KPK, persamaan kuadrat, turunan, bunga majemuk, pseudocode, atau Python dasar."
