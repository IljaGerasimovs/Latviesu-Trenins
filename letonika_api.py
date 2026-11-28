# -*- coding: utf-8 -*-
"""User-triggered Letonika morphology adapter.

The adapter fetches one public analysis page at a time and normalizes the
rendered morphology tables into data structures used by the GUI.
It deliberately does not attempt authentication/captcha bypass or bulk crawling.
"""
from copy import deepcopy
from html import unescape
from html.parser import HTMLParser
import re
import time
import urllib.parse
import urllib.request

LET_URL = "https://www.letonika.lv/groups/default.aspx?r=1100&q={q}&title={q}/0&g=5"
CACHE_TTL = 10 * 60
_CACHE = {}
_LAST_HTML = {"html": ""}

CASES = ["Nominatīvs", "Ģenitīvs", "Datīvs", "Akuzatīvs", "Lokatīvs", "Vokatīvs"]
PERSONS = ["Es", "Tu", "Viņš; viņa", "Mēs", "Jūs", "Viņi; viņas"]
NEED_PERSONS = ["Man", "Tev", "Viņam; viņai", "Mums", "Jums", "Viņiem; viņām"]


def _clean(value):
    return re.sub(r"\s+", " ", unescape(value or "")).strip()


def _label(value):
    return _clean(value).lower().replace("/", "; ")


class _MorphologyParser(HTMLParser):
    """Dependency-free HTML parser. Keeps a STACK of tables, so nested layout tables do not swallow
    the inner paradigm tables, and tolerates omitted </td>/</tr> end tags."""
    CELL = {"td", "th"}
    BLOCK_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6", "caption"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.tables = []
        self.blocks = []
        self._block_tag = None
        self._block_buffer = []

    @staticmethod
    def _close_cell(ctx):
        if ctx["cell"] is not None:
            if ctx["row"] is None:
                ctx["row"] = []
            ctx["row"].append(_clean("".join(ctx["cell"])))
            ctx["cell"] = None

    def _close_row(self, ctx):
        self._close_cell(ctx)
        if ctx["row"] is not None:
            row = [c for c in ctx["row"] if c]
            if row:
                ctx["rows"].append(row)
            ctx["row"] = None

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag == "table":
            self.stack.append({"rows": [], "row": None, "cell": None})
            return
        if not self.stack:
            if tag in self.BLOCK_TAGS:
                self._block_tag = tag
                self._block_buffer = []
            return
        ctx = self.stack[-1]
        if tag == "tr":
            self._close_row(ctx)
            ctx["row"] = []
        elif tag in self.CELL:
            self._close_cell(ctx)
            if ctx["row"] is None:
                ctx["row"] = []
            ctx["cell"] = []
        elif tag == "br" and ctx["cell"] is not None:
            ctx["cell"].append(" ")

    def handle_startendtag(self, tag, attrs):
        if self.stack and self.stack[-1]["cell"] is not None and tag.lower() == "br":
            self.stack[-1]["cell"].append(" ")

    def handle_data(self, data):
        if self.stack:
            if self.stack[-1]["cell"] is not None:
                self.stack[-1]["cell"].append(data)
        elif self._block_tag:
            self._block_buffer.append(data)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if self.stack:
            ctx = self.stack[-1]
            if tag in self.CELL:
                self._close_cell(ctx)
            elif tag == "tr":
                self._close_row(ctx)
            elif tag == "table":
                self._close_row(ctx)
                self.stack.pop()
                if ctx["rows"]:
                    self.tables.append(ctx["rows"])
            return
        if self._block_tag == tag:
            text = _clean(" ".join(self._block_buffer))
            if text:
                self.blocks.append(text)
            self._block_tag = None
            self._block_buffer = []


def _summary(result, html):
    # Keep a lightly-normalized copy of the visible page text for the morphology
    # summary, but do not depend on one exact CSS layout.
    text = _clean(re.sub(r"<[^>]+>", " ", html))
    pos_match = re.search(
        r"[^;\n]{0,120}?\s*-\s*(lietvārds|darbības vārds|īpašības vārds|vietniekvārds|apstākļa vārds)\s*;",
        text,
        flags=re.I,
    )
    if pos_match:
        result["part_of_speech"] = pos_match.group(1)
    lemma_match = re.search(r"pamatforma:\s*([^;]+)", text, flags=re.I)
    if lemma_match:
        result["lemma"] = _clean(lemma_match.group(1))
    features = result["features"]
    for phrase, key, value in [
        ("vīriešu dzimte", "gender", "vīriešu"),
        ("sieviešu dzimte", "gender", "sieviešu"),
        ("daudzskaitlis", "number", "daudzskaitlis"),
        ("vienskaitlis", "number", "vienskaitlis"),
        ("nominatīvs", "case", "Nominatīvs"),
        ("ģenitīvs", "case", "Ģenitīvs"),
        ("datīvs", "case", "Datīvs"),
        ("akuzatīvs", "case", "Akuzatīvs"),
        ("lokatīvs", "case", "Lokatīvs"),
        ("vokatīvs", "case", "Vokatīvs"),
    ]:
        if phrase in text.lower():
            features[key] = value

    warning_match = re.search(r"Vārdu formu ģenerēšana.*?(?=©|$)", text, flags=re.I)
    if warning_match:
        result["warning"] = _clean(warning_match.group(0))


def _case_runs(table):
    rows = []
    for row in table:
        if not row:
            continue
        case = row[0]
        if case in CASES and len(row) >= 3:
            rows.append({
                "case": case,
                "singular": row[1],
                "plural": row[2],
            })
    return rows if len(rows) >= 4 else []


PERSON_WORDS = {"es": 0, "tu": 1, "viņš": 2, "viņa": 2, "mēs": 3, "jūs": 4, "viņi": 5, "viņas": 5}
NEED_WORDS = {"man": 0, "tev": 1, "viņam": 2, "viņai": 2, "mums": 3, "jums": 4, "viņiem": 5, "viņām": 5}
MOOD_WORDS = ("izteiksme", "divdab", "nenoteiksme", "tagadne", "pagātne", "nākotne", "vajadzības", "pavēles", "atstāstījuma", "vēlējuma")


def _first_word(label):
    words = re.sub(r"[;,/().:]", " ", _clean(label).lower()).split()
    return words[0] if words else ""


def _labelled_rows(table, words):
    """{person_index: (label, [values...])}; the person label may be in column 0 or 1."""
    found = {}
    for row in table:
        for pos in (0, 1):
            if pos < len(row):
                idx = words.get(_first_word(row[pos]))
                if idx is not None and idx not in found:
                    found[idx] = (row[pos], row[pos + 1:])
                    break
    return found


def _classify_verb_tables(table):
    """Return a LIST of sections found in one table (a table may hold several moods side by side)."""
    sections = []
    pers = _labelled_rows(table, PERSON_WORDS)
    if len(pers) >= 5:
        order = sorted(pers)
        labels = [pers[i][0] for i in order]
        vals = [pers[i][1] for i in order]
        ncol = min(len(v) for v in vals)
        if ncol >= 3:
            sections.append({
                "title": "Īstenības izteiksme", "kind": "verb_indicative",
                "columns": ["Persona", "Tagadne", "Pagātne", "Nākotne"],
                "rows": [{"person": labels[k], "present": vals[k][0], "past": vals[k][1], "future": vals[k][2]} for k in range(len(order))],
            })
            if ncol >= 4 and any(v[3] not in ("", "—", "-") for v in vals):
                sections.append({
                    "title": "Pavēles izteiksme", "kind": "verb_conditional",
                    "columns": ["Persona", "Forma"],
                    "rows": [{"person": labels[k], "form": vals[k][3]} for k in range(len(order)) if vals[k][3] not in ("", "—", "-")],
                })
        elif ncol == 2:
            a = [v[0] for v in vals]
            b = [v[1] for v in vals]
            if any(x.lower().endswith("ot") for x in a) or any(x.lower().endswith("šot") for x in b):
                sections.append({"title": "Atstāstījuma izteiksme", "kind": "verb_reported", "columns": ["Persona", "Tagadne", "Nākotne"],
                                 "rows": [{"person": labels[k], "present": a[k], "future": b[k]} for k in range(len(order))]})
            else:
                sections.append({"title": "Vēlējuma izteiksme", "kind": "verb_conditional", "columns": ["Persona", "Forma"],
                                 "rows": [{"person": labels[k], "form": a[k] + (" / " + b[k] if b[k] else "")} for k in range(len(order))]})
        elif ncol == 1:
            sections.append({"title": "Vēlējuma izteiksme", "kind": "verb_conditional", "columns": ["Persona", "Forma"],
                             "rows": [{"person": labels[k], "form": vals[k][0]} for k in range(len(order))]})
        return sections

    need = _labelled_rows(table, NEED_WORDS)
    if len(need) >= 4:
        order = sorted(need)
        sections.append({"title": "Vajadzības izteiksme", "kind": "verb_necessity", "columns": ["Persona", "Forma"],
                         "rows": [{"person": need[i][0], "form": " / ".join(x for x in need[i][1] if x)} for i in order]})
        return sections

    imp_rows = [row for row in table if row and re.match(r"^[123]\.\s*pers", _clean(row[0]), flags=re.I)]
    if len(imp_rows) >= 2:
        sections.append({"title": "Pavēles izteiksme", "kind": "verb_imperative", "columns": ["Persona", "Vienskaitlis", "Daudzskaitlis"],
                         "rows": [{"person": r[0], "singular": r[1] if len(r) > 1 else "", "plural": r[2] if len(r) > 2 else ""} for r in imp_rows]})
    return sections


def _classify_verb_table(table):  # backward compatible: first section only
    found = _classify_verb_tables(table)
    return found[0] if found else None


def parse_letonika_html(html, query="", url=""):
    parser = _MorphologyParser()
    parser.feed(html)
    result = {
        "query": query,
        "url": url,
        "part_of_speech": None,
        "lemma": None,
        "features": {},
        "sections": [],
        "tables": parser.tables,
        "blocks": parser.blocks,
        "warning": "",
        "source": "Letonika",
    }
    _summary(result, html)

    # Nouns: each table containing six case rows is a separate paradigm. The
    # second one is the diminutive table on Letonika's noun pages.
    noun_tables = []
    for table in parser.tables:
        rows = _case_runs(table)
        if rows:
            noun_tables.append(rows)
    if noun_tables:
        result["sections"].append({
            "title": "Lietvārdu locīšana",
            "kind": "noun",
            "rows": noun_tables[0],
        })
        if len(noun_tables) > 1:
            result["sections"].append({
                "title": "Pamazinājuma formu locīšana",
                "kind": "noun_diminutive",
                "rows": noun_tables[1],
            })

    # Verbs: classify each table independently so a change in page layout does
    # not require matching brittle element IDs/classes.
    classified = set()
    for n, table in enumerate(parser.tables):
        found = _classify_verb_tables(table)
        if found:
            classified.add(n)
            result["sections"].extend(found)
    # Safety net: show any other table that clearly belongs to the paradigm (participles, nominal forms, ...)
    for n, table in enumerate(parser.tables):
        flat = " ".join(" ".join(r) for r in table).lower()
        if n not in classified and 2 <= len(table) <= 40 and any(w in flat for w in MOOD_WORDS) and not _case_runs(table) and len(flat) < 3000:
            result["sections"].append({"title": table[0][0] if len(table[0]) == 1 else "Tabula", "kind": "raw", "rows": table[:40]})

    # Infinitive is always useful even if the page does not wrap it in a table.
    if result["part_of_speech"] == "darbības vārds" and result["lemma"]:
        if not any(s.get("kind") == "verb_infinitive" for s in result["sections"]):
            result["sections"].insert(0, {
                "title": "Nenoteiksme",
                "kind": "verb_infinitive",
                "form": result["lemma"],
            })

    return result


def fetch_letonika(word, timeout=15, use_cache=True):
    word = (word or "").strip()
    if not word:
        raise ValueError("Vārds nav norādīts.")
    key = word.casefold()
    now = time.time()
    cached = _CACHE.get(key)
    if use_cache and cached and now - cached[0] < CACHE_TTL:
        return deepcopy(cached[1])

    q = urllib.parse.quote(word, safe="")
    url = LET_URL.format(q=q)
    headers = {
        "User-Agent": "LatviesuTrenins/2.1 (user-triggered morphology lookup)",
        "Accept-Language": "lv-LV,lv;q=0.9,en;q=0.7",
        "Accept": "text/html,application/xhtml+xml",
    }
    last_error = None
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as response:
                raw = response.read().decode("utf-8", "replace")
            _LAST_HTML["html"] = raw
            result = parse_letonika_html(raw, word, url)
            _CACHE[key] = (now, result)
            return deepcopy(result)
        except Exception as exc:
            last_error = exc
            if attempt == 0:
                time.sleep(0.5)
    raise RuntimeError(f"Letonika: neizdevās iegūt datus: {last_error}")


def last_html():
    """Raw HTML of the last fetched page (for diagnostics: the user can save it to a file)."""
    return _LAST_HTML["html"]
