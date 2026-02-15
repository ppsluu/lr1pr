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

    res = {}

    t0 = time.perf_counter()
    d = lev(a, b)
    t1 = time.perf_counter()
    s = sim(d, len(a), len(b))
    res["own_lev"] = {"sim": s, "time": t1 - t0}
    print(f"own lev: d={d}, s={s:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    d2 = Levenshtein.distance(a, b)
    t1 = time.perf_counter()
    s2 = sim(d2, len(a), len(b))
    res["lev_dist"] = {"sim": s2, "time": t1 - t0}
    print(f"lev dist: d={d2}, s={s2:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    r0 = Levenshtein.ratio(a, b)
    t1 = time.perf_counter()
    res["lev_ratio"] = {"sim": r0 * 100, "time": t1 - t0}
    print(f"lev ratio: s={r0 * 100:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    f0 = fuzz.ratio(a, b)
    t1 = time.perf_counter()
    res["fz"] = {"sim": float(f0), "time": t1 - t0}
    print(f"fz: s={f0:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    f1 = fuzz.partial_ratio(a, b)
    t1 = time.perf_counter()
    res["fz_partial"] = {"sim": float(f1), "time": t1 - t0}
    print(f"fz partial: s={f1:.2f}%, t={t1 - t0:.6f}s")

    t0 = time.perf_counter()
    f2 = fuzz.token_sort_ratio(a, b)
    t1 = time.perf_counter()
    res["fz_token_sort"] = {"sim": float(f2), "time": t1 - t0}
    print(f"fz token_sort: s={f2:.2f}%, t={t1 - t0:.6f}s")

    return res


def tests():
    print("ТЕСТЫ")
    xs = [
        ("Австралия", "Австрия"),
        ("кот", "кит"),
        ("машина", "машинка"),
        ("вечер", "вечера"),
        ("информатика", "информатикс"),
        ("ООО Рога и Копыта", "Рога и копыта, ООО"),
    ]
    all_res = []
    for a, b in xs:
        res = cmp_str(a, b)
        all_res.append(res)
    return all_res


def docs():
    print("\n ТОП ФРАЗЫ")
    f1 = "хороший.docx"
    f2 = "плохой.docx"
    t1 = txt(f1)
    t2 = txt(f2)
    print(f"len1={len(t1)}, len2={len(t2)}")
    res = cmp_str(t1, t2)
    return res


def conclusions(all_res):
    print("\n ВЫВОДЫ ")
    
    if not all_res:
        return
    
    methods = ["own_lev", "lev_dist", "lev_ratio", "fz", "fz_partial", "fz_token_sort"]
    avg_sim = {m: 0.0 for m in methods}
    avg_time = {m: 0.0 for m in methods}
    count = len(all_res)
    
    for res in all_res:
        for m in methods:
            if m in res:
                avg_sim[m] += res[m]["sim"]
                avg_time[m] += res[m]["time"]
    
    for m in methods:
        if count > 0:
            avg_sim[m] /= count
            avg_time[m] /= count
    
    print("\n ПОХОЖЕСТЬ:")
    sorted_sim = sorted(avg_sim.items(), key=lambda x: x[1], reverse=True)
    for m, s in sorted_sim:
        print(f"  {m}: {s:.2f}%")
    
    print("\n ВРЕМЯ:")
    sorted_time = sorted(avg_time.items(), key=lambda x: x[1])
    for m, t in sorted_time:
        print(f"  {m}: {t:.6f}s")
    
    fastest = sorted_time[0][0]
    most_accurate = sorted_sim[0][0]
    
    print(f"\nСамый быстрый метод: {fastest} ({avg_time[fastest]:.6f}s)")
    print(f"Самый точный метод: {most_accurate} ({avg_sim[most_accurate]:.2f}%)")


if __name__ == "__main__":
    test_res = tests()
    doc_res = docs()
    conclusions(test_res)
