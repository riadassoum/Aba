# -*- coding: utf-8 -*-
"""
abaAcademy.codelab.cpu
======================

محاكي المعالج — a tiny teaching computer: four registers (A, B, C, D), a
flag for comparisons, 256 cells of memory and a small assembly language,
run one instruction at a time with every change said in words ("A صار 5"),
so a learner sees what really happens inside a processor. Programs are a
few lines; a step limit stops endless loops.

Instructions (one per line, ; starts a comment, NAME: is a label):
MOV r, x   put x (number or register) in r      LOAD r, [n]   r = memory[n]
ADD r, x   r = r + x      SUB r, x   r = r − x  STORE r, [n]  memory[n] = r
MUL r, x   r = r × x      DIV r, x   r = r ÷ x (whole)   INC r / DEC r
CMP r, x   compare        JMP L      jump       JE / JNE / JG / JL L  jump if equal / not / greater / less
OUT r      print r        HLT        stop
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

REGS = ("A", "B", "C", "D")
EXAMPLES = {
    "مجموع الأعداد من 1 إلى 5": "MOV A, 0\nMOV B, 1\nloop:\nADD A, B\nINC B\nCMP B, 6\nJNE loop\nOUT A\nHLT",
    "مضروب 5": "MOV A, 1\nMOV B, 5\nloop:\nMUL A, B\nDEC B\nCMP B, 0\nJG loop\nOUT A\nHLT",
    "الأكبر من عددين في الذاكرة": "MOV A, 17\nSTORE A, [0]\nMOV A, 42\nSTORE A, [1]\nLOAD A, [0]\nLOAD B, [1]\n"
                                 "CMP A, B\nJG first\nOUT B\nHLT\nfirst:\nOUT A\nHLT",
    "متتالية فيبوناتشي": "MOV A, 0\nMOV B, 1\nMOV C, 8\nloop:\nOUT A\nMOV D, A\nADD D, B\nMOV A, B\nMOV B, D\nDEC C\n"
                         "CMP C, 0\nJG loop\nHLT",
}


class CPUError(ValueError):
    pass


@dataclass
class Instr:
    op: str
    args: List[str]
    line: int
    text: str


@dataclass
class Machine:
    regs: Dict[str, int] = field(default_factory=lambda: {r: 0 for r in REGS})
    mem: List[int] = field(default_factory=lambda: [0] * 256)
    pc: int = 0
    flag: int = 0                 # -1 less, 0 equal, 1 greater
    out: List[int] = field(default_factory=list)
    halted: bool = False


ARGS = {"MOV": 2, "ADD": 2, "SUB": 2, "MUL": 2, "DIV": 2, "CMP": 2, "LOAD": 2, "STORE": 2, "INC": 1, "DEC": 1,
        "JMP": 1, "JE": 1, "JNE": 1, "JG": 1, "JL": 1, "OUT": 1, "HLT": 0}


def assemble(src: str) -> Tuple[List[Instr], Dict[str, int]]:
    prog, labels = [], {}
    for n, raw in enumerate(src.splitlines(), 1):
        line = raw.split(";")[0].strip()
        if not line:
            continue
        m = re.fullmatch(r"([A-Za-z_]\w*):", line)
        if m:
            labels[m.group(1).lower()] = len(prog)
            continue
        parts = line.replace(",", " ").split()
        op = parts[0].upper()
        if op not in ARGS:
            raise CPUError(f"السطر {n}: أمر غير معروف {parts[0]}.")
        if len(parts) - 1 != ARGS[op]:
            raise CPUError(f"السطر {n}: الأمر {op} يأخذ {ARGS[op]} من المعاملات.")
        prog.append(Instr(op, parts[1:], n, line))
    for ins in prog:
        if ins.op.startswith("J") and ins.args[0].lower() not in labels:
            raise CPUError(f"السطر {ins.line}: لا توجد علامة اسمها {ins.args[0]}.")
    return prog, labels


def _reg(name: str, line: int) -> str:
    r = name.upper()
    if r not in REGS:
        raise CPUError(f"السطر {line}: {name} ليس سجلًّا؛ السجلّات A وB وC وD.")
    return r


def _val(m: Machine, x: str, line: int) -> int:
    if x.upper() in REGS:
        return m.regs[x.upper()]
    try:
        return int(x, 0)
    except ValueError:
        raise CPUError(f"السطر {line}: {x} ليس عددًا ولا سجلًّا.")


def _addr(x: str, line: int) -> int:
    m = re.fullmatch(r"\[(\d+)\]", x)
    if not m or not 0 <= int(m.group(1)) < 256:
        raise CPUError(f"السطر {line}: العنوان يُكتب بين قوسين مربّعين من [0] إلى [255].")
    return int(m.group(1))


def step(m: Machine, prog: List[Instr], labels: Dict[str, int]) -> str:
    if m.halted or m.pc >= len(prog):
        m.halted = True
        return "توقّف البرنامج."
    ins = prog[m.pc]
    m.pc += 1
    op, a, ln = ins.op, ins.args, ins.line
    head = f"السطر {ln}: {ins.text} — "
    if op == "HLT":
        m.halted = True
        return head + "توقّف."
    if op == "OUT":
        v = _val(m, a[0], ln)
        m.out.append(v)
        return head + f"الإخراج {v}."
    if op in ("JMP", "JE", "JNE", "JG", "JL"):
        take = {"JMP": True, "JE": m.flag == 0, "JNE": m.flag != 0, "JG": m.flag > 0, "JL": m.flag < 0}[op]
        if take:
            m.pc = labels[a[0].lower()]
            return head + f"قفز إلى {a[0]}."
        return head + "لم يتحقّق الشرط، فيكمل."
    if op == "STORE":
        r, n = _reg(a[0], ln), _addr(a[1], ln)
        m.mem[n] = m.regs[r]
        return head + f"الذاكرة [{n}] صارت {m.mem[n]}."
    r = _reg(a[0], ln)
    if op == "LOAD":
        n = _addr(a[1], ln)
        m.regs[r] = m.mem[n]
    elif op in ("INC", "DEC"):
        m.regs[r] += 1 if op == "INC" else -1
    elif op == "CMP":
        x, y = m.regs[r], _val(m, a[1], ln)
        m.flag = (x > y) - (x < y)
        return head + f"{r} = {x} {'أكبر من' if m.flag > 0 else 'أصغر من' if m.flag < 0 else 'يساوي'} {y}."
    else:
        v = _val(m, a[1], ln)
        if op == "MOV":
            m.regs[r] = v
        elif op == "ADD":
            m.regs[r] += v
        elif op == "SUB":
            m.regs[r] -= v
        elif op == "MUL":
            m.regs[r] *= v
        elif op == "DIV":
            if v == 0:
                raise CPUError(f"السطر {ln}: قسمة على صفر.")
            m.regs[r] = int(m.regs[r] / v)
    return head + f"{r} صار {m.regs[r]}."


def run(src: str, max_steps: int = 5000) -> Tuple[Machine, List[str]]:
    prog, labels = assemble(src)
    m = Machine()
    trace = []
    for _ in range(max_steps):
        if m.halted:
            break
        trace.append(step(m, prog, labels))
    else:
        trace.append(f"توقّف بعد {max_steps} خطوة: ربما في البرنامج حلقة لا تنتهي.")
    if m.pc >= len(prog) and not m.halted:
        m.halted = True
    return m, trace


def state(m: Machine) -> str:
    regs = "، ".join(f"{r} = {m.regs[r]}" for r in REGS)
    used = [f"[{i}] = {v}" for i, v in enumerate(m.mem) if v]
    return f"السجلّات: {regs}." + (f" الذاكرة: {'، '.join(used[:12])}." if used else "") + \
        (f" الإخراج: {'، '.join(map(str, m.out))}." if m.out else "")
