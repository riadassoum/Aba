# -*- coding: utf-8 -*-
"""Tests for the 4.0 tools: analyser, collocations, ciphers, SQL lab,
inheritance, solutions, distributions and the new math-lab operations."""

from fractions import Fraction as F

import pytest

from abaAcademy.tools import ciphers, mawarith
from abaAcademy.codelab import sql_lab
from abaAcademy.science import solutions
from abaAcademy.math_engine import distributions as dist
from abaAcademy.arabic_lab import collocations


def shares(h):
    return {s.key: s.fraction for s in mawarith.compute(h).shares}


@pytest.mark.parametrize("heirs,expect", [
    ({"wife": 1, "son": 1, "daughter": 1}, {"wife": F(1, 8), "son": F(7, 12), "daughter": F(7, 24)}),
    ({"husband": 1, "full_sister": 2, "mother": 1}, {"husband": F(3, 8), "full_sister": F(1, 2), "mother": F(1, 8)}),
    ({"husband": 1, "father": 1, "mother": 1}, {"mother": F(1, 6), "father": F(1, 3)}),
    ({"wife": 1, "father": 1, "mother": 1}, {"mother": F(1, 4), "father": F(1, 2)}),
    ({"daughter": 1, "sons_daughter": 1, "full_sister": 1}, {"sons_daughter": F(1, 6), "full_sister": F(1, 3)}),
    ({"daughter": 2, "mother": 1}, {"daughter": F(4, 5), "mother": F(1, 5)}),
    ({"wife": 1, "daughter": 2, "father": 1, "mother": 1}, {"wife": F(1, 9), "daughter": F(16, 27)}),
    ({"husband": 1, "mother": 1, "mat_brother": 2, "full_brother": 1}, {"full_brother": 0, "mat_brother": F(1, 3)}),
    ({"father": 1, "daughter": 1}, {"father": F(1, 2)}),
    ({"son": 1, "full_brother": 2}, {"full_brother": 0, "son": 1}),
    ({"full_uncle": 2, "wife": 2}, {"full_uncle": F(3, 4), "wife": F(1, 4)}),
    ({"daughter": 2, "sons_daughter": 1, "sons_son": 1}, {"sons_son": F(2, 9), "sons_daughter": F(1, 9)}),
])
def test_mawarith(heirs, expect):
    got = shares(heirs)
    for k, v in expect.items():
        assert got[k] == v, (k, got[k], v)
    assert sum(got.values()) == 1


def test_mawarith_errors():
    with pytest.raises(ValueError):
        mawarith.compute({"husband": 1, "wife": 1})
    with pytest.raises(ValueError):
        mawarith.compute({})


def test_ciphers():
    e = ciphers.caesar("العلم نور", 3)
    assert ciphers.caesar(e, 3, decrypt=True) == "العلم نور"
    assert ciphers.crack_caesar(ciphers.caesar("Attack at dawn, the enemy is near the river", 7))[0] == 7
    assert ciphers.vigenere("Hello World", "key") == "Rijvs Uyvjn"
    assert ciphers.rail_fence("WEAREDISCOVERED", 3) == "WECRERDSOEEAIVD"
    assert ciphers.rail_fence("WECRERDSOEEAIVD", 3, decrypt=True) == "WEAREDISCOVERED"
    assert ciphers.from_base64(ciphers.to_base64("سلام")) == "سلام"
    assert ciphers.from_binary(ciphers.to_binary("ab")) == "ab"
    assert ciphers.abjad("محمد") == 92
    assert ciphers.atbash(ciphers.atbash("abc")) == "abc"
    for i in range(len(ciphers.METHODS)):
        ciphers.run(i, "abc" if "من" not in ciphers.METHODS[i] else "YWJj" if "Base64" in ciphers.METHODS[i]
                    else ("01100001" if "الثنائي" in ciphers.METHODS[i] else "61"),
                    "key" if "فيجنير" in ciphers.METHODS[i] else "3")


def test_sql_lab():
    con = sql_lab.new_db()
    assert sql_lab.run(con, "select count(*) from students").rows == [(10,)]
    for ex in sql_lab.EXERCISES:
        assert sql_lab.check(ex, ex.answer)[0], ex.title
    assert not sql_lab.check(sql_lab.EXERCISES[2], "select name from students")[0]
    with pytest.raises(sql_lab.SQLError):
        sql_lab.run(con, "attach database 'x.db' as y")
    with pytest.raises(sql_lab.SQLError):
        sql_lab.run(con, "with recursive r(n) as (select 1 union all select n+1 from r) select count(*) from r")
    with pytest.raises(sql_lab.SQLError):
        sql_lab.run(con, "select 1; select 2")
    assert "إسرائيل" not in repr(sql_lab.STUDENTS + sql_lab.BOOKS)


def test_solutions():
    assert solutions.ph_strong_acid(0.01)[0] == pytest.approx(2)
    assert solutions.ph_weak_acid(0.1, 1.8e-5)[0] == pytest.approx(2.875, abs=1e-3)
    assert solutions.ph_strong_base(0.001)[0] == pytest.approx(11)
    assert solutions.dilution(2, 0.5, 0, 2)[0] == pytest.approx(0.5)
    assert solutions.ideal_gas(1, 0, 1, 273.15)[0] == pytest.approx(22.41, abs=0.01)
    with pytest.raises(ValueError):
        solutions.dilution(1, 0, 0, 2)


def test_distributions():
    assert dist.probability("ذات الحدّين", 10, 0.5, "يساوي", 5)[0] == pytest.approx(0.24609375)
    assert dist.probability("بواسون", 3, 0, "أقلّ من أو يساوي", 2)[0] == pytest.approx(0.42319, abs=1e-5)
    assert dist.probability("الطبيعي", 100, 15, "بين قيمتين (شاملًا)", 85, 115)[0] == pytest.approx(0.6827, abs=1e-4)
    assert dist.probability("الهندسي", 0.5, 0, "يساوي", 2)[0] == pytest.approx(0.25)
    assert dist.t_cdf(2.228, 10) == pytest.approx(0.975, abs=1e-3)
    lo, hi, _ = dist.confidence_interval(50, 10, 16)
    assert (lo, hi) == pytest.approx((44.67, 55.33), abs=0.01)


def test_collocations():
    if not collocations.available():
        pytest.skip("maskouk data missing")
    assert collocations.count() > 20000
    assert collocations.search("صلاة")
    q = collocations.make_question()
    assert q and q.answer in q.options and len(q.options) == 4
    assert not any("اللَّهُ الْيَهُودَ" == c.vocalized for c in collocations.search("اليهود", 500))


def test_math_lab_new():
    from abaAcademy import math_lab as ml
    if not ml.AVAILABLE:
        pytest.skip("sympy missing")
    w, s = ml.study("س^3-3س")
    assert "نهاية عظمى محلّية" in s and "نقاط الانعطاف" in s
    assert "خطّ تقارب رأسي" in ml.study("1/(س-1)")[1]
    assert "مائل" in ml.study("(س^2+1)/س")[1]
    assert ml.taylor("جا(س)", "0", 5)[0].startswith("س^5/120")
    assert ml.summation("ك^2", "1", "ن")[0] == "ن×(2×ن^2 + 3×ن + 1)/6"
    assert ml.summation("1/2^ك", "1", "∞")[0] == "1"
    assert "سالب ما لا نهاية" in ml.study("س^3")[1]


def test_analyzer():
    from abaAcademy.arabic_lab import analyzer, diacritizer
    rs = analyzer.analyse("المدرسة")
    assert rs and rs[0].root == "درس"
    assert analyzer.lemmas("ذهب الطلاب إلى المدارس") == ["ذهب", "طالب", "إلى", "مدارس"]
    with pytest.raises(ValueError):
        analyzer.analyse("كلمتان هنا")


@pytest.mark.parametrize("n,lang,expect", [
    (21, "fr", "vingt et un"), (71, "fr", "soixante et onze"), (80, "fr", "quatre-vingts"),
    (80000, "fr", "quatre-vingt mille"), (200, "fr", "deux cents"), (201, "fr", "deux cent un"),
    (2000000, "fr", "deux millions"), (21000, "es", "veintiún mil"), (500, "es", "quinientos"),
    (100, "es", "cien"), (101, "es", "ciento uno"), (1984, "de", "eintausendneunhundertvierundachtzig"),
    (1, "de", "eins"), (101, "de", "einhunderteins"), (28, "it", "ventotto"), (23, "it", "ventitré"),
    (108, "it", "centotto"), (2000, "it", "duemila"), (1984, "tr", "bin dokuz yüz seksen dört"),
    (100, "tr", "yüz"), (2001, "en", "two thousand and one"), (3021508, "es", "tres millones veintiún mil quinientos ocho"),
])
def test_num_words(n, lang, expect):
    from abaAcademy.tools import num_words
    assert num_words.words(n, lang) == expect


def test_num_words_quiz():
    from abaAcademy.tools import num_words
    import random
    r = random.Random(3)
    for lang in num_words.LANGS:
        for d in ("to_number", "to_words"):
            q = num_words.make_question(lang, 2, r, d)
            assert q.answer in q.options and len(set(q.options)) == 4
    with pytest.raises(ValueError):
        num_words.en(-1)


def test_english_pron():
    from abaAcademy import english_pron as ep
    if not ep.available():
        pytest.skip("cmudict missing")
    p = ep.lookup("photography")
    assert p.syllables == 4 and p.stress == 1 and p.ipa() == "/fətˈɑɡrəfi/"
    assert "k في kn" in ep.lookup("knight").describe()
    assert "night" in ep.rhymes("light")
    import random
    r = random.Random(1)
    for k, _ in [(k, 0) for _, k in ep.QUIZ_KINDS]:
        q = ep.make_question(k, r)
        assert q and q.answer in q.options


def test_vectors_complex():
    from abaAcademy.math_engine import vectors_complex as vc
    assert vc.dot([1, 2, 3], [4, 5, 6]) == 32
    assert vc.cross([1, 0, 0], [0, 1, 0]) == [0, 0, 1]
    assert "90 درجة" in vc.vector_op(3, [1, 0], [0, 1])[1]
    assert "الحجم = القيمة المطلقة = 1" in vc.vector_op(6, [1, 0, 0], [0, 1, 0], [0, 0, 1])[1]
    assert vc.parse_complex("3+4i") == 3 + 4j and vc.parse_complex("٢-i") == 2 - 1j
    assert vc.cstr((3 + 4j) / (1 - 2j)) == "-1 + 2i"
    roots = vc.complex_op(6, 8 + 0j, 3 + 0j)
    assert roots[1].endswith(": 2") and len(roots) == 4
    assert "5" in vc.complex_op(3, 3 + 4j, 0j)[0]
    with pytest.raises(ValueError):
        vc.parse_vector("1")


def test_graphs():
    from abaAcademy.codelab import graphs as g
    c = g.cities()
    path, d, _ = g.dijkstra(c, "القدس", "حلب")
    assert path == ["القدس", "عمّان", "دمشق", "حمص", "حلب"] and d == 625
    tree, total, _ = g.prim(c)
    assert len(tree) == len(c) - 1
    mine = g.build(g.parse_edges("أ ب 4\nأ ج 2\nب ج 1\nب د 5\nج د 8"))
    assert g.dijkstra(mine, "أ", "د")[1] == 8
    assert g.bfs(mine, "أ")[0] == ["أ", "ب", "ج", "د"]
    order, _ = g.topological(g.build(g.parse_edges("ثياب حذاء\nجوارب حذاء\nثياب حزام"), directed=True))
    assert order.index("ثياب") < order.index("حذاء")
    assert len(g.components(g.build(g.parse_edges("أ ب\nج د")))) == 2
    with pytest.raises(ValueError):
        g.parse_edges("أ")


def test_constants():
    from abaAcademy.science import constants as k
    syms = {c.symbol: c for c in k.CONSTANTS}
    assert syms["c"].value == 299792458 and syms["h"].value == 6.62607015e-34 and syms["Nₐ"].value == 6.02214076e23
    assert abs(syms["R"].value - syms["Nₐ"].value * syms["k"].value) < 1e-8
    assert abs(syms["F"].value - syms["Nₐ"].value * syms["e"].value) < 1e-4
    assert len(k.PREFIXES) == 24
    kilo = [i for i, p in enumerate(k.PREFIXES) if p[1] == "kilo"][0]
    milli = [i for i, p in enumerate(k.PREFIXES) if p[1] == "milli"][0]
    assert k.convert_prefix(2, kilo, milli)[0] == 2_000_000
    q = k.make_question()
    assert q.answer in q.options


def test_text_compare():
    from abaAcademy.tools import text_compare as tc
    r = tc.compare("ذهب الطالب إلى المدرسة صباحا", "ذهب الطالب الى المدرصة")
    assert r.correct == 2 and r.total == 5 and len(r.items) == 3
    r = tc.compare("ذهب الطالب إلى المدرسة", "ذهب الطالب الى المدرسة", tc.Options(ignore_hamza=True))
    assert r.score == 100
    assert tc.compare("العِلْمُ نورٌ.", "العلم نور").score == 100


def test_everyday_and_passwords():
    from abaAcademy.tools import everyday as e
    assert "زيادة" in e.calc(0, [100, 120])[0]
    assert "السعر الشامل = 111" in e.calc(1, [100, 11])[0]
    assert "الأرخص الثانية" in e.calc(4, [10, 500, 18, 1000])[1]
    assert "ساعة و30 دقيقة" in e.calc(5, [150, 100])[0]
    pw = e.generate(20)
    assert len(pw) == 20 and any(c.isdigit() for c in pw) and any(c in e.SYMBOLS for c in pw)
    assert e.strength("password")[0] == 0
    assert e.strength(pw)[0] > 100
    assert len(e.passphrase(5).split("-")) == 5
    with pytest.raises(ValueError):
        e.calc(4, [1, 2])


def test_huffman():
    from abaAcademy.tools import ciphers
    out = ciphers.huffman("abracadabra")
    assert "23 بت بدل 88" in out and "a: 0" in out


def test_triangles_sequences():
    from abaAcademy.math_engine import triangles_sequences as ts
    r = ts.solve_triangle(0, [3, 4, 5])
    assert "= 90°" in r[2] and "المساحة بقانون هيرون = 6" in r[3]
    assert sum(1 for x in ts.solve_triangle(4, [6, 8, 40]) if x.startswith("الحلّ")) == 2
    assert "ج = 5" in ts.solve_triangle(1, [3, 4, 90])[0]
    with pytest.raises(ValueError):
        ts.solve_triangle(0, [1, 2, 5])
    assert "الحدّ رقم 10 = 29" in ts.describe_sequence([2, 5, 8], 10)[1]
    assert "= 2" in ts.describe_sequence([1, 0.5, 0.25])[3]
    assert "تربيعية" in ts.describe_sequence([1, 4, 9, 16])[0]


def test_moon():
    from datetime import datetime, timezone
    from abaAcademy.science import moon
    nm = moon.previous_new_moon(datetime(2024, 4, 10, tzinfo=timezone.utc))
    assert abs((nm - datetime(2024, 4, 8, 18, 21, tzinfo=timezone.utc)).total_seconds()) < 300
    full = [t for n, t in moon.next_phases(datetime(2024, 9, 15, tzinfo=timezone.utc), 4) if n == "البدر"][0]
    assert abs((full - datetime(2024, 9, 18, 2, 34, tzinfo=timezone.utc)).total_seconds()) < 300
    age, illum, name = moon.state(datetime(2024, 9, 18, 2, 34, tzinfo=timezone.utc))
    assert name == "بدر" and illum > 0.99


def test_bits_json():
    from abaAcademy.codelab import data_tools as d
    assert d.bit_op(2, "12", "10")[-1].startswith("الناتج: 0000 0110")
    assert "-5 بإشارة" in d.bit_op(6, "5", "")[-1]
    assert "0xFF" in d.bit_op(3, "0", "")[-1]
    assert "فاصلة زائدة" in d.check('{"a": [1, 2,]}')[1]
    assert d.minify('{ "a" : 1 }') == '{"a":1}'
    assert 'users[0].name: نصّ "سارة"' in d.paths('{"users":[{"name":"سارة"}]}')


def test_world_clock():
    from datetime import datetime, timezone
    from abaAcademy.tools import world_clock as w
    if not w.available():
        pytest.skip("no tz database")
    i = w.NAMES.index("بيروت")
    out = w.convert("18:30", i, [w.NAMES.index("لندن")], datetime(2026, 1, 15, 12, tzinfo=timezone.utc))
    assert out[1] == "لندن: 16:30"
    assert len(w.now_all()) == len(w.CITIES)


def test_quran_stats():
    from abaAcademy.quran_engine import stats
    assert "77430 كلمة" in stats.totals()[1]
    s = stats.surah_stats(108)
    assert "3 آيات" in s[0] and "10 كلمات" in s[0] and "في الصفحة 602" in s[1]
    assert stats.surah_stats(2)[0].startswith("سورة البقرة")
    assert stats.ranking("ayat")[1] == "1. البقرة: 286 آية"
    assert stats.occurrences("الله")[0] > 2000
    assert stats.frequent(5)[0].startswith("الله")
    with pytest.raises(ValueError):
        stats.surah_stats(115)


def test_foreign_braille():
    from abaAcademy.braille import foreign as f
    b = f.to_braille("Hello 2026!")
    assert b == "⠠⠓⠑⠇⠇⠕⠀⠼⠃⠚⠃⠋⠖" and f.from_braille(b) == "Hello 2026!"
    b = f.to_braille("Élève à 15 ans", "fr")
    assert b.startswith("⠨⠿") and f.from_braille(b, "fr") == "Élève à 15 ans"
    assert f.dots_of("⠿") == "123456"
    q = f.make_question("fr")
    assert q.answer in q.options


def test_ions():
    from abaAcademy.science import ions as i
    C = {x.formula + str(x.charge): x for x in i.CATIONS}
    A = {x.formula: x for x in i.ANIONS}
    for c, a, want in [("Al3", "SO4", "Al2(SO4)3"), ("Ca2", "PO4", "Ca3(PO4)2"), ("Na1", "Cl", "NaCl"),
                       ("NH41", "CO3", "(NH4)2CO3"), ("Fe3", "O", "Fe2O3"), ("Mg2", "OH", "Mg(OH)2")]:
        assert i.compound(C[c], A[a])[0] == want
    assert "كلوريد الصوديوم" in i.compound(C["Na1"], A["Cl"])[1][-1]
    for _ in range(20):
        q = i.make_question()
        assert q.answer in q.options and len(set(q.options)) == 4


def test_rhymes():
    from abaAcademy.arabic_lab import rhymes
    words = rhymes.find("قمر")
    assert len(words) > 20 and "قمر" not in words
    assert rhymes.count_by_rawi()[0].startswith("ر:")


def test_cpu():
    from abaAcademy.codelab import cpu
    outs = [cpu.run(src)[0].out for src in cpu.EXAMPLES.values()]
    assert outs == [[15], [120], [42], [0, 1, 1, 2, 3, 5, 8, 13]]
    m, trace = cpu.run("loop:\nJMP loop", max_steps=50)
    assert "حلقة" in trace[-1]
    with pytest.raises(cpu.CPUError):
        cpu.assemble("FOO A")
    with pytest.raises(cpu.CPUError):
        cpu.run("MOV A, 1\nDIV A, 0")


def test_automata():
    from abaAcademy.codelab import automata as a
    d = a.parse(a.EXAMPLES["عدد ثنائي يقبل القسمة على 3"])
    assert [a.run(d, format(n, "b"))[0] for n in range(10)] == [n % 3 == 0 for n in range(10)]
    e = a.parse(a.EXAMPLES["ينتهي بـ ab"])
    assert a.run(e, "aab")[0] and not a.run(e, "aba")[0]
    with pytest.raises(a.DFAError):
        a.parse("البداية: q0\nq0 a q1\nq0 a q2")


def test_worksheets():
    import random
    from abaAcademy.teacher import worksheets as w
    r = random.Random(4)
    for k in range(len(w.KINDS)):
        items = w.make(k, 1, 10, r)
        assert len(items) == 10 and all(q and a for q, a in items)
    for q, a in w.make(0, 0, 20, r):
        x, y = q.rstrip(" =").split(" + ")
        assert int(x) + int(y) == int(a)
    for q, a in w.make(3, 1, 20, r):
        x, y = q.rstrip(" =").split(" ÷ ")
        assert int(x) // int(y) == int(a) and int(x) % int(y) == 0
    assert "page-break-before" in w.as_html("ورقة", w.make(0, 0, 3))
