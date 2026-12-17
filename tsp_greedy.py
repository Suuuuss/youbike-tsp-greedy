# -*- coding: utf-8 -*-
"""
YouBike 2.0 夜間調度車補貨路線規劃：貪婪演算法（最近鄰居法）TSP 近似解
-----------------------------------------------------------------
讀取 data.json（與 index.html 內嵌的是同一份資料），輸出：
  1. 以「每一個站點」為起點的貪婪路線與總行車時間
  2. 總時間最短的出發站
  3. 暴力枚舉（固定起點 (n-1)! 種）的最佳解，用來對照貪婪的差距

用法：
    python tsp_greedy.py                # 人類可讀輸出
    python tsp_greedy.py --json         # 輸出 JSON（給 Node 交叉驗證用）
    python tsp_greedy.py other.json     # 指定其他資料檔

對應教材 ch15_4_1.py 的貪婪觀念：每一步都只挑「目前站點到未拜訪站點中最近的」。
平手時一律取編號較小者（網頁版採相同規則，結果才會完全一致）。
"""
import json
import sys
from itertools import permutations
from pathlib import Path


def load(path):
    if path is None:
        d = DEFAULT_DATA
    else:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    return d["stations"], d["matrix"], d.get("config", {}).get("RETURN_TO_START", True)


def greedy_from(start, matrix, return_to_start=True):
    """從 start 出發，每次都去『最近的未拜訪站』。回傳 (路線, 總時間)。"""
    n = len(matrix)                                  # 站點數 n
    visited = {start}                                # 已拜訪集合：起點一開始就算拜訪過
    path = [start]                                   # 走過的路線（依序記錄站點編號）
    current = start                                  # current ← start：目前所在站點
    total = 0                                        # 累計行車時間
    while len(visited) < n:                          # while 還有未拜訪站點：一次走一站，共 n-1 步
        nxt = min((j for j in range(n) if j not in visited),   # 候選 = 所有未拜訪的站
                  key=lambda j: (matrix[current][j], j))       # 挑時間最小者；平手取編號小者（貪婪選擇）
        total += matrix[current][nxt]                # total ← total + time[current][next]
        visited.add(nxt)                             # 標記 next 已拜訪
        path.append(nxt)                             # 把 next 接到路線後面
        current = nxt                                # current ← next：開過去，下一輪從這裡再挑
    if return_to_start:                              # 若需回到起點（CONFIG.RETURN_TO_START）
        total += matrix[current][start]              # 最後一站開回出發站，補上回程時間
    return path, total                               # 單一起點的複雜度 O(n²)：n 步 × 每步掃 n 個候選


def all_starts(matrix, return_to_start=True):
    """對每個站點當起點各跑一次貪婪；回傳 (全部結果, 最佳起點)。"""
    runs = []                                        # 收集每個起點的結果
    for s in range(len(matrix)):                     # 把每個站點都當一次起點
        path, total = greedy_from(s, matrix, return_to_start)      # 這個起點的貪婪路線與總時間
        runs.append({"start": s, "path": path, "total": total})    # 存起來，之後拿來比較
    best = min(runs, key=lambda r: (r["total"], r["start"]))["start"]   # 總時間最短者；平手取編號小者
    return runs, best                                # n 個起點各 O(n²)，合計 O(n³)


def brute_force(matrix, start=0, return_to_start=True):
    """暴力枚舉：固定起點，其餘 (n-1)! 種排列全部算一遍，取最短。"""
    n = len(matrix)                                  # 站點數 n
    rest = [i for i in range(n) if i != start]       # 除了起點以外的站，要排出所有拜訪順序
    best_total, best_path, count = None, None, 0     # 目前最短的總時間／路線；已檢查的排列數
    for perm in permutations(rest):                  # 逐一檢查 (n-1)! 種順序（字典序，與網頁版相同）
        count += 1                                   # 計數：n=8 時共 7! = 5040 種
        t, cur = 0, start                            # 這條路線的累計時間；目前位置從起點開始
        for j in perm:                               # 依這個排列的順序一站一站走
            t += matrix[cur][j]                      # 加上 cur → j 的行車時間
            cur = j                                  # 移到 j
        if return_to_start:                          # 若需回到起點
            t += matrix[cur][start]                  # 補上最後一站開回起點的時間
        if best_total is None or t < best_total:     # 比目前最短還短才更新（嚴格小於 → 平手保留先出現者）
            best_total, best_path = t, [start] + list(perm)   # 記下新的最短時間與完整路線
    return {"start": start, "path": best_path, "total": best_total, "count": count}   # 階乘成長，n=20 就算不完


def find_data_file(argv):
    """決定資料檔：命令列給的 .json > 程式旁的 data.json > 目前資料夾的 data.json > None（用內建資料）。
    Jupyter/Colab 會塞進 `-f <kernel>.json`，所以略過 -f 與它後面的參數，只看真正的資料檔。"""
    given = [a for i, a in enumerate(argv)
             if a.endswith(".json") and not a.startswith("-") and not (i > 0 and argv[i - 1] == "-f")]
    if given:
        return Path(given[0])
    here = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
    for p in (here / "data.json", Path.cwd() / "data.json"):
        if p.exists():
            return p
    return None


def main():
    # 導向檔案/管線時固定用 UTF-8，避免中文亂碼；Colab/Jupyter 的 stdout 沒有 reconfigure，要略過
    if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    as_json = "--json" in sys.argv
    stations, matrix, ret = load(find_data_file(sys.argv[1:]))
    names = [s["name"] for s in stations]
    shorts = [s.get("short", s["name"][:2]) for s in stations]
    runs, best = all_starts(matrix, ret)
    brute = brute_force(matrix, 0, ret)

    if as_json:
        print(json.dumps({"returnToStart": ret, "runs": runs, "best": best,
                          "brute": brute}, ensure_ascii=False))
        return

    def fmt(p):
        ids = list(p) + ([p[0]] if ret else [])
        return "→".join(str(i) for i in ids)

    print(f"=== 貪婪法：每個站點當起點（回到起點：{'是' if ret else '否'}）===")
    for r in runs:
        mark = "  ← 最佳出發站" if r["start"] == best else ""
        print(f"起點 {r['start']} {names[r['start']]}：{fmt(r['path'])}  共 {r['total']} 分{mark}")
    b = runs[best]
    print(f"\n最佳出發站：{best} {names[best]}（{b['total']} 分）")
    print("路線：" + "→".join(shorts[i] for i in b["path"] + ([b["path"][0]] if ret else [])))
    print(f"\n=== 暴力枚舉（固定起點 {names[0]}，共 {brute['count']} 種）===")
    print(f"最佳解：{fmt(brute['path'])}  共 {brute['total']} 分")
    for r in runs:
        gap = (r["total"] - brute["total"]) / brute["total"] * 100
        print(f"  起點 {r['start']} 貪婪 {r['total']} 分，比最佳多 {gap:.1f}%")


# 備用資料：與 data.json 完全相同。找不到 data.json 時（例如直接貼到 Colab）使用。
DEFAULT_DATA = {
    "config": {"RETURN_TO_START": True},
    "stations": [
        {"id": 0, "name": "台北車站", "short": "北車", "x": 45, "y": 55, "shortage": 8},
        {"id": 1, "name": "西門", "short": "西門", "x": 30, "y": 68, "shortage": 12},
        {"id": 2, "name": "中山", "short": "中山", "x": 48, "y": 32, "shortage": 6},
        {"id": 3, "name": "民權西路", "short": "民權", "x": 30, "y": 18, "shortage": 9},
        {"id": 4, "name": "忠孝復興", "short": "忠孝", "x": 68, "y": 52, "shortage": 14},
        {"id": 5, "name": "市政府", "short": "市府", "x": 92, "y": 58, "shortage": 5},
        {"id": 6, "name": "大安", "short": "大安", "x": 72, "y": 78, "shortage": 11},
        {"id": 7, "name": "公館", "short": "公館", "x": 46, "y": 92, "shortage": 7}
    ],
    "matrix": [
        [0, 3, 3, 6, 5, 9, 7, 9],
        [3, 0, 5, 8, 9, 12, 10, 10],
        [3, 5, 0, 5, 8, 12, 10, 11],
        [6, 8, 5, 0, 11, 15, 12, 14],
        [5, 9, 8, 11, 0, 6, 5, 10],
        [9, 12, 12, 15, 6, 0, 8, 12],
        [7, 10, 10, 12, 5, 8, 0, 9],
        [9, 10, 11, 14, 10, 12, 9, 0]
    ],
}


if __name__ == "__main__":
    main()
