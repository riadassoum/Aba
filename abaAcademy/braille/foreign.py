# -*- coding: utf-8 -*-
"""
abaAcademy.braille.foreign
==========================

برايل اللغات الأجنبية — uncontracted (grade 1) braille for English, as in
Unified English Braille, and for French, with its accented letters, as in
the French braille code: text to Unicode braille cells and back, every cell
described by its dots, with a quiz on letters. Contracted English braille
(grade 2) is not covered.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Optional

LETTERS = {"a": "1", "b": "12", "c": "14", "d": "145", "e": "15", "f": "124", "g": "1245", "h": "125", "i": "24",
           "j": "245", "k": "13", "l": "123", "m": "134", "n": "1345", "o": "135", "p": "1234", "q": "12345",
           "r": "1235", "s": "234", "t": "2345", "u": "136", "v": "1236", "w": "2456", "x": "1346", "y": "13456",
           "z": "1356"}
FRENCH = {"é": "123456", "à": "12356", "è": "2346", "ù": "23456", "â": "16", "ê": "126", "î": "146", "ô": "1456",
          "û": "156", "ë": "1246", "ï": "12456", "ü": "1256", "ç": "12346", "œ": "246"}
EN_PUNCT = {",": "2", ";": "23", ":": "25", ".": "256", "!": "235", "?": "236", "'": "3", "-": "36"}
FR_PUNCT = {",": "2", ";": "23", ":": "25", ".": "256", "!": "235", "?": "26", "'": "3", "-": "36"}
EN_CAPITAL, FR_CAPITAL = "6", "46"
EN_NUMBER, FR_NUMBER = "3456", "6"
# French braille writes digits as a–j with dot 6 added (the Antoine system)
FR_DIGITS = {"1": "16", "2": "126", "3": "146", "4": "1456", "5": "156", "6": "1246", "7": "12456", "8": "1256",
             "9": "246", "0": "3456"}
DIGIT_LETTER = dict(zip("1234567890", "abcdefghij"))


def cell(dots: str) -> str:
    v = 0
    for d in dots:
        v |= 1 << (int(d) - 1)
    return chr(0x2800 + v)


def dots_of(ch: str) -> str:
    v = ord(ch) - 0x2800
    return "".join(str(i + 1) for i in range(8) if v >> i & 1)


def to_braille(text: str, lang: str = "en") -> str:
    fr = lang == "fr"
    out = []
    in_number = False
    for ch in text:
        if ch.isdigit():
            if fr:
                out.append(cell(FR_DIGITS[ch]) if in_number else cell(FR_NUMBER) + cell(FR_DIGITS[ch]))
            else:
                out.append(cell(LETTERS[DIGIT_LETTER[ch]]) if in_number else
                           cell(EN_NUMBER) + cell(LETTERS[DIGIT_LETTER[ch]]))
            in_number = True
            continue
        in_number = False if not (ch in ".," and out) else in_number
        low = ch.lower()
        if low in LETTERS or (fr and low in FRENCH):
            prefix = cell(FR_CAPITAL if fr else EN_CAPITAL) if ch != low else ""
            out.append(prefix + cell(FRENCH[low] if low in FRENCH else LETTERS[low]))
        elif ch == " ":
            out.append("⠀")
        elif ch in (FR_PUNCT if fr else EN_PUNCT):
            out.append(cell((FR_PUNCT if fr else EN_PUNCT)[ch]))
        elif ch == "\n":
            out.append("\n")
        else:
            out.append(ch)
    return "".join(out)


def from_braille(cells: str, lang: str = "en") -> str:
    fr = lang == "fr"
    rev: Dict[str, str] = {cell(d): k for k, d in LETTERS.items()}
    if fr:
        rev.update({cell(d): k for k, d in FRENCH.items()})
    punct = {cell(d): k for k, d in (FR_PUNCT if fr else EN_PUNCT).items()}
    digits = ({cell(d): k for k, d in FR_DIGITS.items()} if fr else
              {cell(LETTERS[v]): k for k, v in DIGIT_LETTER.items()})
    cap, num = cell(FR_CAPITAL if fr else EN_CAPITAL), cell(FR_NUMBER if fr else EN_NUMBER)
    out, upper, number = [], False, False
    i = 0
    while i < len(cells):
        c = cells[i]
        i += 1
        if c == cap:
            upper = True
            continue
        if c == num and not number:
            number = True
            continue
        if c in ("⠀", " ", "\n"):
            out.append(" " if c != "\n" else "\n")
            number = False
            continue
        if number and c in digits:
            out.append(digits[c])
            continue
        number = False
        if c in rev:
            out.append(rev[c].upper() if upper else rev[c])
        elif c in punct:
            out.append(punct[c])
        else:
            out.append(c)
        upper = False
    return "".join(out)


def describe(text: str, lang: str = "en") -> List[str]:
    rows = []
    for ch in text:
        if ch == " ":
            continue
        b = to_braille(ch, lang)
        rows.append(f"{ch}: " + "، ثم ".join(f"النقاط {'، '.join(dots_of(c))}" for c in b if dots_of(c)))
    return rows


@dataclass
class Question:
    prompt: str
    options: List[str]
    answer: str
    explanation: str


def make_question(lang: str = "en", rng: Optional[random.Random] = None) -> Question:
    rng = rng or random.Random()
    table = dict(LETTERS)
    if lang == "fr":
        table = dict(FRENCH)
    letter = rng.choice(list(table))
    right = "، ".join(table[letter])
    wrong = rng.sample(["، ".join(v) for k, v in table.items() if k != letter], 3)
    opts = wrong + [right]
    rng.shuffle(opts)
    return Question(f"ما نقاط الحرف {letter}؟", opts, right, f"{letter}: النقاط {right}.")
