# -*- coding: utf-8 -*-
"""
abaAcademy.codelab.automata
===========================

الآلات المنتهية — deterministic finite automata, the first model of
computation in every theory course: define states, a start state,
accepting states and transitions, then run words through the machine and
hear each move. Ready-made machines show the classic examples.

Format, one item per line:
البداية: q0
القبول: q2
q0 a q1      (from q0, reading a, go to q1)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

EXAMPLES = {
    "عدد زوجي من الأصفار (الأبجدية 0 و1)": "البداية: زوجي\nالقبول: زوجي\nزوجي 0 فردي\nزوجي 1 زوجي\nفردي 0 زوجي\nفردي 1 فردي",
    "ينتهي بـ ab": "البداية: q0\nالقبول: q2\nq0 a q1\nq0 b q0\nq1 a q1\nq1 b q2\nq2 a q1\nq2 b q0",
    "عدد ثنائي يقبل القسمة على 3": "البداية: r0\nالقبول: r0\nr0 0 r0\nr0 1 r1\nr1 0 r2\nr1 1 r0\nr2 0 r1\nr2 1 r2",
}


class DFAError(ValueError):
    pass


@dataclass
class DFA:
    start: str = ""
    accept: Set[str] = field(default_factory=set)
    delta: Dict[Tuple[str, str], str] = field(default_factory=dict)

    @property
    def states(self) -> Set[str]:
        s = {self.start} | self.accept
        for (a, _), b in self.delta.items():
            s |= {a, b}
        return s

    @property
    def alphabet(self) -> Set[str]:
        return {c for _, c in self.delta}


def parse(text: str) -> DFA:
    d = DFA()
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("البداية"):
            d.start = line.split(":", 1)[1].strip() if ":" in line else ""
            continue
        if line.startswith("القبول"):
            d.accept = {x.strip() for x in line.split(":", 1)[1].replace("،", ",").split(",") if x.strip()}
            continue
        p = line.split()
        if len(p) != 3 or len(p[1]) != 1:
            raise DFAError(f"السطر {n}: الانتقال يُكتب: الحالة الحرف الحالة، مثل q0 a q1.")
        if (p[0], p[1]) in d.delta and d.delta[(p[0], p[1])] != p[2]:
            raise DFAError(f"السطر {n}: للحالة {p[0]} انتقالان بالحرف {p[1]}، والآلة الحتمية لها انتقال واحد.")
        d.delta[(p[0], p[1])] = p[2]
    if not d.start:
        raise DFAError("اكتب سطر البداية، مثل البداية: q0.")
    return d


def run(d: DFA, word: str) -> Tuple[bool, List[str]]:
    s = d.start
    steps = [f"نبدأ في {s}."]
    for i, c in enumerate(word, 1):
        nxt = d.delta.get((s, c))
        if nxt is None:
            steps.append(f"الحرف {i} ({c}): لا انتقال من {s}، فالكلمة مرفوضة.")
            return False, steps
        steps.append(f"الحرف {i} ({c}): من {s} إلى {nxt}.")
        s = nxt
    ok = s in d.accept
    steps.append(f"انتهت الكلمة في {s}، وهي {'حالة قبول، فالكلمة مقبولة' if ok else 'ليست حالة قبول، فالكلمة مرفوضة'}.")
    return ok, steps


def describe(d: DFA) -> str:
    return (f"{len(d.states)} حالات: {'، '.join(sorted(d.states))}. البداية {d.start}، والقبول "
            f"{'، '.join(sorted(d.accept)) or 'لا شيء'}. الأبجدية: {'، '.join(sorted(d.alphabet))}.")


def accepted_words(d: DFA, max_len: int = 4, limit: int = 30) -> List[str]:
    alpha = sorted(d.alphabet)
    out, frontier = [], [("", d.start)]
    if d.start in d.accept:
        out.append("الكلمة الفارغة")
    for _ in range(max_len):
        nxt = []
        for w, s in frontier:
            for c in alpha:
                t = d.delta.get((s, c))
                if t is not None:
                    nxt.append((w + c, t))
                    if t in d.accept:
                        out.append(w + c)
        frontier = nxt
    return out[:limit]
