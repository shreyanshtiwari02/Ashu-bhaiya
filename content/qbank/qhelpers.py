"""Helpers for writing question-bank items compactly.

Q  – single-answer MCQ: give the right answer first + 3 wrong ones; options are shuffled
     deterministically (seeded by the question text) so answers spread across A–D.
S  – "Consider the following statements… which is/are correct?" (2 or 3 statements).
AR – Assertion (A) / Reason (R).
Every item: level 1-3, sec = notes section id (e.g. "iii-F"), bilingual question and explanation.
"""
import random
import zlib

OPT2 = ["1 only · केवल 1", "2 only · केवल 2", "Both 1 and 2 · 1 और 2 दोनों", "Neither 1 nor 2 · न 1, न 2"]
KEY2 = {"1": 0, "2": 1, "both": 2, "neither": 3}
OPT3 = ["1 and 2 only · केवल 1 और 2", "2 and 3 only · केवल 2 और 3", "1 and 3 only · केवल 1 और 3", "1, 2 and 3 · 1, 2 और 3"]
KEY3 = {"12": 0, "23": 1, "13": 2, "123": 3}
OPT_AR = ["Both A and R are true, and R explains A · A व R दोनों सत्य, R, A की सही व्याख्या है",
          "Both A and R are true, but R does not explain A · दोनों सत्य, पर R, A की व्याख्या नहीं",
          "A is true, but R is false · A सत्य, R असत्य",
          "A is false, but R is true · A असत्य, R सत्य"]


def Q(level, sec, qe, qh, right, wrongs, we, wh=""):
    assert len(wrongs) == 3, qe
    opts = [right] + list(wrongs)
    order = list(range(4))
    random.Random(zlib.crc32(qe.encode())).shuffle(order)
    opts = [opts[i] for i in order]
    return dict(level=level, sec=sec, qe=qe, qh=qh, opts=opts, ci=opts.index(right), we=we, wh=wh, kind="mcq")


def S(level, sec, intro_e, intro_h, stmts, key, we, wh=""):
    """stmts: list of (english, hindi); key: '1','2','both','neither' (2 stmts) or '12','23','13','123' (3 stmts)."""
    lines_e = "".join(f"<br>{i}. {e}" for i, (e, _) in enumerate(stmts, 1))
    lines_h = "".join(f"<br>{i}. {h}" for i, (_, h) in enumerate(stmts, 1))
    opts, ci = (OPT2, KEY2[key]) if len(stmts) == 2 else (OPT3, KEY3[key])
    return dict(level=level, sec=sec,
                qe=f"{intro_e}{lines_e}<br>Which of the statements given above is/are correct?",
                qh=f"{intro_h}{lines_h}<br>उपर्युक्त कथनों में से कौन-सा/से सही है/हैं?",
                opts=list(opts), ci=ci, we=we, wh=wh, kind="stmt")


def AR(level, sec, a_e, a_h, r_e, r_h, key, we, wh=""):
    """key: 0 = both true & R explains A, 1 = both true, R doesn't explain, 2 = A true R false, 3 = A false R true."""
    return dict(level=level, sec=sec,
                qe=f"<b>Assertion (A):</b> {a_e}<br><b>Reason (R):</b> {r_e}",
                qh=f"<b>अभिकथन (A):</b> {a_h}<br><b>कारण (R):</b> {r_h}",
                opts=list(OPT_AR), ci=key, we=we, wh=wh, kind="ar")
