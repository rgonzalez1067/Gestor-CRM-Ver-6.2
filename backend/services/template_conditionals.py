"""Bloques condicionales en plantillas (asunto y cuerpo).

  {{#si_distinto Var1 Var2}} texto {{/si_distinto}} -> se muestra solo si Var1 != Var2
  {{#si_igual Var1 Var2}} texto {{/si_igual}}       -> se muestra solo si Var1 == Var2
  {{#si Var1}} texto {{/si}}                         -> se muestra solo si Var1 tiene valor
La comparación ignora mayúsculas, acentos, espacios extra y etiquetas HTML.
"""
import html as _html
import re
import unicodedata

_BLOCK = re.compile(
    r"\{\{\s*#\s*(si_distinto|si_igual|si)\s+([A-Za-z0-9_]+)(?:\s+([A-Za-z0-9_]+))?\s*\}\}(.*?)\{\{\s*/\s*\1\s*\}\}",
    re.S | re.I,
)
_TAGS = re.compile(r"<[^>]+>")


def _norm(v) -> str:
    s = _html.unescape(_TAGS.sub("", str(v or "")))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return " ".join(s.split()).casefold()


def apply_conditionals(text: str, variables: dict) -> str:
    if not text or "{{#" not in text.replace(" ", ""):
        return text
    vars_ci = {k.lower(): v for k, v in (variables or {}).items()}

    def repl(m):
        op, a, b, inner = m.group(1).lower(), m.group(2), m.group(3), m.group(4)
        va = _norm(vars_ci.get(a.lower(), ""))
        if op == "si":
            keep = bool(va)
        else:
            vb = _norm(vars_ci.get((b or "").lower(), ""))
            keep = (va != vb) if op == "si_distinto" else (va == vb)
        return inner if keep else ""

    prev = None
    while prev != text:
        prev, text = text, _BLOCK.sub(repl, text)
    return text
