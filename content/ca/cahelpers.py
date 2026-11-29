"""Helpers for the Current Affairs 2025-26 bank: the qbank helpers plus an event date ("when").

CQ  – single-answer MCQ (right answer first, 3 wrong ones; options shuffled deterministically)
CS  – statement-type ("which is/are correct")
CAR – assertion–reason
sec = section code A–J (see meta.py); when = event month/year shown on the question, e.g. "Feb 2026".
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "qbank"))
from qhelpers import Q, S, AR  # noqa: E402


def CQ(level, sec, when, qe, qh, right, wrongs, we, wh=""):
    return dict(Q(level, sec, qe, qh, right, wrongs, we, wh), when=when)


def CS(level, sec, when, intro_e, intro_h, stmts, key, we, wh=""):
    return dict(S(level, sec, intro_e, intro_h, stmts, key, we, wh), when=when)


def CAR(level, sec, when, a_e, a_h, r_e, r_h, key, we, wh=""):
    return dict(AR(level, sec, a_e, a_h, r_e, r_h, key, we, wh), when=when)
