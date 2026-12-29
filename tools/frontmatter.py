"""The header of a skill, read without dependencies.

Whoever receives a skill over MCP reads its header and compares it field by field with the one that was announced; if
they differ, it is not loaded. So this either reads it exactly as a YAML 1.2 parser does or says that it cannot
(`Unreadable`): it never returns something approximate. It covers what skills use: text in one or several lines, quotes,
blocks (`|` and `>`), lists and maps, on lines or in brackets. Not covered, on purpose: anchors, tags and several
documents. `tools/import_external.py` compares it with a complete parser and writes down the headers that need it.
"""
import re

HEAD = re.compile(r"\A\ufeff?---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)
KEY = re.compile(r"""(?:"((?:[^"\\]|\\.)*)"|'((?:[^']|'')*)'|([^\s\-?:,\[\]{}#&*!|>'"%@`][^#:]*?(?:(?::(?=\S)|(?<=\S)#)[^#:]*?)*|[-?:](?=\S)[^#:]*?))[ \t]*:(?=[ \t]|$)""")
WORDS = {"": None, "~": None, "null": None, "Null": None, "NULL": None, "true": True, "True": True, "TRUE": True, "false": False, "False": False, "FALSE": False}
ESCAPES = {"0": "\0", "a": "\a", "b": "\b", "t": "\t", "\t": "\t", "n": "\n", "v": "\v", "f": "\f", "r": "\r", "e": "\x1b", " ": " ", '"': '"',
           "/": "/", "\\": "\\", "N": "\x85", "_": "\xa0", "L": "\u2028", "P": "\u2029"}


class Unreadable(ValueError):
    pass


def read(text):
    """The header as a dictionary. `Unreadable` if there is none or it uses something that is not covered."""
    m = HEAD.match(text)
    if not m:
        raise Unreadable("no header")
    r = Reader(m.group(1).replace("\r\n", "\n").split("\n"))
    value = r.block(0)
    r.skip()
    if r.n < len(r.lines) or not isinstance(value, dict):
        raise Unreadable("not a map from start to end")
    return value


def scalar(t):
    """The type that a text without quotes stands for."""
    if t in WORDS:
        return WORDS[t]
    if re.fullmatch(r"[-+]?[0-9]+", t):
        return int(t)
    if re.fullmatch(r"0o[0-7]+|0x[0-9a-fA-F]+", t):
        return int(t[2:], 8 if t[1] == "o" else 16)
    if re.fullmatch(r"[-+]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][-+]?[0-9]+)?", t):
        return float(t)
    if re.fullmatch(r"[-+]?\.(inf|Inf|INF)|\.(nan|NaN|NAN)", t):
        raise Unreadable("a number that JSON does not have")
    return t


def unescape(t):
    def one(m):
        c = m.group(1)
        if len(c) > 1 and int(c[1:], 16) < 0x110000:
            return chr(int(c[1:], 16))
        if c not in ESCAPES:
            raise Unreadable(f"escape \\{c}")
        return ESCAPES[c]
    return re.sub(r"\\(x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|.)", one, t, flags=re.S)


def fold(lines):
    """Lines of one text joined as YAML does: a break is a space, and each empty line in between is a break."""
    out, breaks = lines[0], 0
    for n, x in enumerate(lines[1:], 2):
        breaks += 1
        if x or n == len(lines):
            out += (" " if breaks == 1 else "\n" * (breaks - 1)) + x
            breaks = 0
    return out


class Reader:
    def __init__(self, lines):
        self.lines, self.n = lines, 0

    def skip(self):
        while self.n < len(self.lines) and re.match(r"[ \t]*(#|$)", self.lines[self.n]):
            self.n += 1

    def indent(self):
        self.skip()
        if self.n >= len(self.lines):
            return -1
        line = self.lines[self.n]
        if re.match(r" *\t", line) or re.match(r"(---|\.\.\.)(\s|$)", line):
            raise Unreadable("tab or document mark")
        return len(line) - len(line.lstrip(" "))

    def block(self, least):
        """What starts in the next line, if it is indented at least `least`."""
        at = self.indent()
        if at < least:
            return None
        line = self.lines[self.n][at:]
        if re.match(r"-(\s|$)", line):
            return self.items(at)
        if KEY.match(line):
            return self.pairs(at)
        self.lines[self.n] = " " * at + line
        return self.value(line, least - 1, own=True)

    def items(self, at):
        out = []
        while self.indent() == at and re.match(r"-(\s|$)", self.lines[self.n][at:]):
            rest = self.lines[self.n][at + 1:]
            inner = at + 1 + len(rest) - len(rest.lstrip(" "))
            rest = rest.strip()
            if not rest or rest.startswith("#"):
                self.n += 1
                out.append(self.block(at + 1))
            elif re.match(r"-(\s|$)", rest) or (KEY.match(rest) and rest[0] not in "[{"):
                self.lines[self.n] = " " * inner + self.lines[self.n][inner:]  # the dash stands for a space
                out.append(self.block(inner))
            else:
                out.append(self.value(self.lines[self.n][inner:], at))
        if self.indent() > at:
            raise Unreadable("indentation")
        return out

    def pairs(self, at):
        out = {}
        while self.indent() == at:
            line = self.lines[self.n][at:]
            m = KEY.match(line)
            if not m or re.match(r"-(\s|$)", line):
                break
            key = unescape(m.group(1)) if m.group(1) is not None else m.group(2).replace("''", "'") if m.group(2) is not None else scalar(m.group(3).strip())
            key = key if isinstance(key, str) else m.group(3).strip()
            if key in out or key == "<<":
                raise Unreadable("repeated or merged key")
            rest = line[m.end():].strip()
            if rest and not rest.startswith("#"):
                out[key] = self.value(line[m.end():].lstrip(), at)
            else:
                self.n += 1
                below = self.indent()
                listed = below == at and re.match(r"-(\s|$)", self.lines[self.n][at:])
                out[key] = self.block(at if listed else at + 1)
        if self.indent() > at:
            raise Unreadable("indentation")
        return out

    def value(self, first, parent, own=False):
        """What comes after a key or a dash. `parent` is the indentation it hangs from."""
        c = first[0]
        if c in "|>":
            return self.literal(first, parent)
        if c in "\"'":
            return self.quoted(first, c, parent)
        if c in "[{":
            return self.flow(first, parent)
        if c in "&*!%@`,]}" or re.match(r"[-?:](\s|$)", first):
            raise Unreadable(f"starts with {c}")
        return self.plain(first, parent)

    def plain(self, first, parent):
        lines, closed = [], False
        while True:
            t = re.split(r"(?:^|\s)#", first, maxsplit=1)
            closed = len(t) > 1
            if re.search(r":(\s|$)", t[0]):
                raise Unreadable("a colon inside a text without quotes")
            lines.append(t[0].strip())
            self.n += 1
            blank = self.n
            while blank < len(self.lines) and not self.lines[blank].strip():
                blank += 1
            if closed or blank >= len(self.lines):
                break
            line = self.lines[blank]
            if len(line) - len(line.lstrip(" ")) <= parent or line.lstrip().startswith("#"):
                break
            lines += [""] * (blank - self.n)
            self.n, first = blank, line.strip()
        return scalar(lines[0]) if len(lines) == 1 else fold(lines)

    def literal(self, first, parent):
        m = re.fullmatch(r"([|>])([-+]?)([1-9]?)([-+]?)[ \t]*(?:\s#.*)?", first.rstrip())
        if not m or (m.group(2) and m.group(4)):
            raise Unreadable("block header")
        keep, at = m.group(2) or m.group(4), max(parent, 0) + int(m.group(3)) if m.group(3) else None
        self.n += 1
        lines = []
        while self.n < len(self.lines):
            line = self.lines[self.n]
            own = len(line) - len(line.lstrip(" "))
            if line.strip(" "):
                if at is None:
                    at = own
                    if at <= parent:
                        at = None
                        break
                    if any(len(x) > at for x in lines):
                        raise Unreadable("blank line with more indentation")
                if own < at:
                    break
            lines.append(line)
            self.n += 1
        lines = [x[at:] if at is not None else "" for x in lines]
        tail = 0
        while lines and not lines[-1]:
            lines.pop()
            tail += 1
        if m.group(1) == "|":
            text = "\n".join(lines)
        else:
            text, breaks, before = "", 0, None
            for x in lines:
                if not x:
                    breaks += 1
                    continue
                deep = x[0] in " \t"
                if before is None:
                    text = "\n" * breaks + x
                else:
                    text += ("\n" * breaks or " " if not (deep or before) else "\n" * (breaks + 1)) + x
                breaks, before = 0, deep
        end = "" if keep == "-" or not lines else "\n"
        return text + end + ("\n" * tail if keep == "+" else "")

    def next(self, parent, what):
        """The next line of something that is still open."""
        self.n += 1
        line = self.lines[self.n] if self.n < len(self.lines) else None
        if line is None or (line.strip() and len(line) - len(line.lstrip(" ")) <= parent):
            raise Unreadable(f"{what} left open")
        return line

    def quoted(self, first, mark, parent):
        """Text between quotes, in one or several lines."""
        whole = re.compile(r'"((?:[^"\\]|\\.)*)"' if mark == '"' else r"'((?:[^']|'')*)'(?!')", re.S)
        text, start = first, self.n
        while True:
            m = whole.match(text)
            if m:
                break
            text += "\n" + self.next(parent, "quotes").strip(" \t")
        self.n += 1
        if not re.fullmatch(r"[ \t]*(?:\s#.*)?", text[m.end():]):
            raise Unreadable("text after the quotes")
        t = m.group(1)
        if self.n - start > 1:
            lines = t.split("\n")
            lines = [x.rstrip(" \t") for x in lines[:-1]] + lines[-1:]
            if mark == '"' and any(re.search(r"(?<!\\)(\\\\)*\\$", x) for x in lines[:-1]):
                raise Unreadable("break escaped with a bar")
            t = fold(lines)
        return unescape(t) if mark == '"' else t.replace("''", "'")

    def flow(self, first, parent):
        """A list or a map in brackets, in one or several lines."""
        text = first
        while True:
            try:
                value, end = Flow(text).parse()
                break
            except IndexError:
                text += "\n" + self.next(parent, "brackets")
        self.n += 1
        if not re.fullmatch(r"[ \t]*(?:\s#.*)?", text[end:]):
            raise Unreadable("text after the brackets")
        return value


class Flow:
    def __init__(self, text):
        self.t, self.i = text, 0

    def parse(self):
        return self.one(), self.i

    def gap(self):
        while self.t[self.i] in " \t\n" or (self.t[self.i] == "#" and self.t[self.i - 1] in " \t\n"):
            if self.t[self.i] == "#":
                while self.t[self.i] != "\n":
                    self.i += 1
            self.i += 1

    def one(self):
        c = self.t[self.i]
        if c == "[" or c == "{":
            return self.many(c)
        if c in "\"'":
            m = re.compile(r'"((?:[^"\\\n]|\\.)*)"' if c == '"' else r"'((?:[^'\n]|'')*)'(?!')").match(self.t, self.i)
            if not m:
                self.t[len(self.t)] if "\n" not in self.t[self.i:] else None
                raise Unreadable("quotes in several lines inside brackets")
            self.i = m.end()
            return unescape(m.group(1)) if c == '"' else m.group(1).replace("''", "'")
        m = re.compile(r"(?:[^\s,\[\]{}#:]|:(?=[^\s,\[\]{}])|(?<=[^\s,\[\]{}])#|[ \t]+(?=[^\s#,\[\]{}]))+").match(self.t, self.i)
        if not m or c in "&*!|>%@`?" or m.group(0)[:2] in ("-", "- "):
            raise Unreadable("inside brackets")
        self.i = m.end()
        return scalar(m.group(0).strip())

    def many(self, c):
        out, close = [] if c == "[" else {}, "]" if c == "[" else "}"
        self.i += 1
        while True:
            self.gap()
            if self.t[self.i] == close:
                self.i += 1
                return out
            key = self.one()
            self.gap()
            if c == "{":
                if self.t[self.i] != ":" or isinstance(key, (list, dict)):
                    raise Unreadable("map in brackets without a value")
                self.i += 1
                self.gap()
                key = key if isinstance(key, str) else str(key)
                out[key] = None if self.t[self.i] in ",}" else self.one()
                self.gap()
            elif self.t[self.i] == ":":
                raise Unreadable("a pair inside a list")
            else:
                out.append(key)
            if self.t[self.i] == ",":
                self.i += 1
            elif self.t[self.i] != close:
                if self.t[self.i] in " \t\n":
                    continue
                raise Unreadable("text between brackets")
