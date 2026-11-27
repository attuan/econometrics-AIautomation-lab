"""要旨の表記を、取得元（OpenAlex・Semantic Scholar・RePEc）に依らずそろえる。

取得元によって、冒頭の見出し（Abstract）や LaTeX の数式記号（$n^{-1/2}$）、HTML のタグが混ざる。
2026-11-24 の点検（research/qa_predicates.md）で、Semantic Scholar の要旨の約4割にこうした崩れがあり、
「文法の誤りがあるか」の判定を押し上げていた。取得元は雑誌によって偏るので、そろえてから判定する。
内容は変えない（記号を外すだけ）。
"""
import html
import re

_HEAD = re.compile(r"^\s*(abstract|summary)\s*[:.\-–—]?\s*", re.I)
_TAG = re.compile(r"</?[a-zA-Z][^>]*>")
_CMD_ARG = re.compile(r"\\(?:mathrm|mathbf|mathbb|mathcal|textit|textbf|text|emph|operatorname)\{([^{}]*)\}")
_CMD = re.compile(r"\\([a-zA-Z]+)")


def normalize(text):
    t = html.unescape(text or "")
    t = _TAG.sub(" ", t)
    t = _HEAD.sub("", t)
    t = t.replace("$", "")
    t = _CMD_ARG.sub(r"\1", t)
    t = _CMD.sub(r"\1", t)
    t = re.sub(r"\s+([,.;:])", r"\1", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t
