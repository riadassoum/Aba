# -*- coding: utf-8 -*-
"""
abaAcademy.codelab.graphs
=========================

مختبر خوارزميات المخطّطات — the graph algorithms of every computer-science
course, run step by step with each step said in words: breadth-first and
depth-first search, Dijkstra's shortest path, Prim's minimum spanning
tree, topological order and connected components. The ready-made graph is
a road map between Arab cities (distances in kilometres, rounded road
distances for teaching, not navigation); learners can also type their own
edges as "أ ب 5".
"""

from __future__ import annotations

import heapq
from collections import deque
from typing import Dict, List, Tuple

Graph = Dict[str, Dict[str, float]]

# rounded road distances, for practice only
CITY_EDGES = [("القدس", "عمّان", 75), ("القدس", "غزة", 100), ("القدس", "نابلس", 65), ("نابلس", "جنين", 40),
              ("عمّان", "دمشق", 200), ("دمشق", "بيروت", 115), ("بيروت", "طرابلس", 85), ("دمشق", "حمص", 160),
              ("حمص", "طرابلس", 95), ("حمص", "حلب", 190), ("عمّان", "العقبة", 330), ("غزة", "القاهرة", 400),
              ("العقبة", "القاهرة", 470), ("عمّان", "بغداد", 1000), ("دمشق", "بغداد", 800), ("حلب", "الموصل", 450),
              ("الموصل", "بغداد", 400), ("القاهرة", "الإسكندرية", 220)]


def build(edges, directed: bool = False) -> Graph:
    g: Graph = {}
    for a, b, w in edges:
        g.setdefault(a, {})[b] = float(w)
        g.setdefault(b, {})
        if not directed:
            g[b][a] = float(w)
    return g


def cities() -> Graph:
    return build(CITY_EDGES)


def parse_edges(text: str) -> List[Tuple[str, str, float]]:
    out = []
    for line in text.replace("،", "\n").splitlines():
        p = line.split()
        if not p:
            continue
        if len(p) not in (2, 3):
            raise ValueError(f"السطر {line.strip()} يجب أن يكون: عقدة عقدة وزن، مثل أ ب 5.")
        w = 1.0
        if len(p) == 3:
            try:
                w = float(p[2].translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
            except ValueError:
                raise ValueError(f"الوزن في السطر {line.strip()} ليس عددًا.")
        out.append((p[0], p[1], w))
    if not out:
        raise ValueError("اكتب حافّة واحدة على الأقلّ.")
    return out


def _w(x: float) -> str:
    return str(int(x)) if x == int(x) else f"{x:g}"


def bfs(g: Graph, start: str) -> Tuple[List[str], List[str]]:
    seen, order, steps = {start}, [], []
    q = deque([start])
    steps.append(f"نضع {start} في الطابور.")
    while q:
        u = q.popleft()
        order.append(u)
        new = [v for v in sorted(g[u]) if v not in seen]
        for v in new:
            seen.add(v)
            q.append(v)
        steps.append(f"نزور {u}" + (f"، ونضيف جيرانه غير المزورين: {'، '.join(new)}." if new else "، ولا جيران جدد."))
    return order, steps


def dfs(g: Graph, start: str) -> Tuple[List[str], List[str]]:
    seen, order, steps = set(), [], []

    def go(u, depth):
        seen.add(u)
        order.append(u)
        steps.append(("  " * depth) + f"ندخل {u}.")
        for v in sorted(g[u]):
            if v not in seen:
                go(v, depth + 1)
        steps.append(("  " * depth) + f"نرجع من {u}.")
    go(start, 0)
    return order, steps


def dijkstra(g: Graph, start: str, goal: str) -> Tuple[List[str], float, List[str]]:
    if any(w < 0 for u in g for w in g[u].values()):
        raise ValueError("خوارزمية دايكسترا لا تعمل مع الأوزان السالبة.")
    dist = {start: 0.0}
    prev: Dict[str, str] = {}
    pq = [(0.0, start)]
    done = set()
    steps = []
    while pq:
        d, u = heapq.heappop(pq)
        if u in done:
            continue
        done.add(u)
        steps.append(f"نثبّت {u} بمسافة {_w(d)}.")
        if u == goal:
            break
        for v, w in sorted(g[u].items()):
            nd = d + w
            if v not in done and nd < dist.get(v, float("inf")):
                old = dist.get(v)
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
                steps.append(f"  نحدّث {v}: {_w(nd)} عبر {u}" + (f" بدل {_w(old)}." if old is not None else "."))
    if goal not in dist:
        return [], float("inf"), steps + [f"لا طريق من {start} إلى {goal}."]
    path = [goal]
    while path[-1] != start:
        path.append(prev[path[-1]])
    path.reverse()
    return path, dist[goal], steps


def prim(g: Graph) -> Tuple[List[Tuple[str, str, float]], float, List[str]]:
    if not g:
        return [], 0.0, []
    start = sorted(g)[0]
    seen = {start}
    edges = [(w, start, v) for v, w in g[start].items()]
    heapq.heapify(edges)
    tree, steps, total = [], [f"نبدأ من {start}."], 0.0
    while edges and len(seen) < len(g):
        w, u, v = heapq.heappop(edges)
        if v in seen:
            continue
        seen.add(v)
        tree.append((u, v, w))
        total += w
        steps.append(f"نضيف أخفّ حافّة تخرج من الشجرة: {u} إلى {v} بوزن {_w(w)}.")
        for x, wx in g[v].items():
            if x not in seen:
                heapq.heappush(edges, (wx, v, x))
    if len(seen) < len(g):
        steps.append("المخطّط غير متّصل، فهذه شجرة الجزء المتّصل بنقطة البداية فقط.")
    return tree, total, steps


def topological(g: Graph) -> Tuple[List[str], List[str]]:
    indeg = {u: 0 for u in g}
    for u in g:
        for v in g[u]:
            indeg[v] += 1
    q = deque(sorted(u for u, d in indeg.items() if d == 0))
    order, steps = [], []
    while q:
        u = q.popleft()
        order.append(u)
        steps.append(f"نأخذ {u}، لا شيء قبله باقٍ.")
        for v in sorted(g[u]):
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    if len(order) < len(g):
        steps.append("في المخطّط دورة، فلا ترتيب طوبولوجي كاملًا له.")
    return order, steps


def components(g: Graph) -> List[List[str]]:
    seen, out = set(), []
    for s in sorted(g):
        if s in seen:
            continue
        comp, _ = bfs({u: {**g[u], **{x: 1 for x in g if u in g[x]}} for u in g}, s)
        seen.update(comp)
        out.append(comp)
    return out


ALGOS = ["البحث بالعرض BFS", "البحث بالعمق DFS", "أقصر طريق (دايكسترا)", "أصغر شجرة ممتدّة (بريم)",
         "الترتيب الطوبولوجي (مخطّط موجّه)", "المكوّنات المتّصلة"]


def run(i: int, g: Graph, start: str = "", goal: str = "") -> List[str]:
    if i in (0, 1, 2) and start not in g:
        raise ValueError(f"العقدة {start or 'الأولى'} ليست في المخطّط.")
    if i == 0:
        order, steps = bfs(g, start)
        return [f"ترتيب الزيارة: {'، '.join(order)}."] + steps
    if i == 1:
        order, steps = dfs(g, start)
        return [f"ترتيب الزيارة: {'، '.join(order)}."] + steps
    if i == 2:
        if goal not in g:
            raise ValueError(f"العقدة {goal or 'الهدف'} ليست في المخطّط.")
        path, d, steps = dijkstra(g, start, goal)
        head = f"أقصر طريق: {' ثم '.join(path)}، طوله {_w(d)}." if path else steps[-1]
        return [head] + steps
    if i == 3:
        tree, total, steps = prim(g)
        return [f"مجموع أوزان الشجرة {_w(total)} في {len(tree)} حافّة."] + steps
    if i == 4:
        order, steps = topological(g)
        return [f"الترتيب: {'، '.join(order)}."] + steps
    comps = components(g)
    return [f"عدد المكوّنات المتّصلة {len(comps)}."] + [f"المكوّن {k + 1}: {'، '.join(c)}" for k, c in enumerate(comps)]
