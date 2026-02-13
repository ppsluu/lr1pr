import time
from docx import Document
import Levenshtein
from fuzzywuzzy import fuzz


def txt(p):
    d = Document(p)
    xs = []
    for pp in d.paragraphs:
        s = pp.text.strip()
        if s:
            xs.append(s)
    return " ".join(xs)


def lev(a, b):
    n, m = len(a), len(b)
    if n > m:
        a, b = b, a
        n, m = m, n
    cur = list(range(n + 1))
    for i in range(1, m + 1):
        prev, cur = cur, [i] + [0] * n
        for j in range(1, n + 1):
            add = prev[j] + 1
            rem = cur[j - 1] + 1
            chg = prev[j - 1]
            if a[j - 1] != b[i - 1]:
                chg += 1
            cur[j] = min(add, rem, chg)
    return cur[n]


def sim(d, n1, n2):
    k = max(n1, n2)
    if k == 0:
        return 100.0
    return max(0.0, 100.0 - (d / k * 100.0))


def cmp_str(a, b):
    print(f"\nA: {a}")
    print(f"B: {b}")

    t0 = time.perf_counter()
    d = lev(a, b)
    t1 = time.perf_counter()
    s = sim(d, len(a), len(b))
    print(f"own lev: d={d}, s={s:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    d2 = Levenshtein.distance(a, b)
    t1 = time.perf_counter()
    s2 = sim(d2, len(a), len(b))
    print(f"lev dist: d={d2}, s={s2:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    r0 = Levenshtein.ratio(a, b)
    t1 = time.perf_counter()
    print(f"lev ratio: s={r0 * 100:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    f0 = fuzz.ratio(a, b)
    t1 = time.perf_counter()
    print(f"fz: s={f0:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    f1 = fuzz.partial_ratio(a, b)
    t1 = time.perf_counter()
    print(f"fz partial: s={f1:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    f2 = fuzz.token_sort_ratio(a, b)
    t1 = time.perf_counter()
    print(f"fz token_sort: s={f2:.2f}%, t={t1 - t0:.6f}s")


def tests():
    print("=== small tests ===")
    xs = [
        ("Австралия", "Австрия"),
        ("кот", "кит"),
        ("машина", "машинка"),
        ("вечер", "вечера"),
        ("информатика", "информатикс"),
        ("ООО Рога и Копыта", "Рога и копыта, ООО"),
    ]
    for a, b in xs:
        cmp_str(a, b)


def docs():
    print("\n=== docx ===")
    f1 = "хороший.docx"
    f2 = "плохой.docx"
    t1 = txt(f1)
    t2 = txt(f2)
    print(f"len1={len(t1)}, len2={len(t2)}")
    cmp_str(t1, t2)


if __name__ == "__main__":
    tests()
    docs()
