"""A long method, by parts.

What a task needs of a long text is seldom all of it, and what is read costs on every turn. The first load gives the
opening, what limits the method and a line for each part; whoever follows it asks for the parts it needs.
"""
import re

LONG = 6000  # tokens from which a text is given by parts: what `evolve` allows for all the methods of a task
OPENING, KEPT = 1200, 1500  # tokens of the opening and of the limits that are never left for later
FIRST = 1500  # what the first load of a long one takes, at most, in nine of ten
WIDE = 1500  # a part larger than this shows its own parts
FENCE = re.compile(r"\s{0,3}(`{3,}|~{3,})")
HEADING = re.compile(r"(#{1,6})\s+(\S.*?)\s*#*\s*$")
# What must be known before acting, whatever part is chosen.
LIMIT = re.compile(r"\b(when not|not to use|do not|don.t|never|must not|limits?|limitations?|boundar\w+|safety|caution|warnings?|guardrails?|prohibit\w*|forbidden|"
                   r"refuse|refer out|before acting|before you|red lines?|hard rules?|deprecated|disclaimer|stop conditions?|escalat\w+)\b", re.I)
# Where a method says how its result is checked or handed over. Four in ten of the external ones have such a heading.
CLOSING = re.compile(r"\b(check ?lists?|verification|verify|self[- ](?:check|review)|before (?:you )?(?:finish|submit|deliver|hand|commit|ship|present|return)\w*|definition of done|done (?:when|means)|"
                     r"(?:acceptance|success) criteria|quality (?:gates?|checks?|bar)|deliverables?|output (?:format|contract)|final (?:check|review))\b|^outputs?$", re.I)


def tokens(text):
    return round(len(text) / 4)


def headings(text):
    """(line, level, title) of each heading, leaving out what is inside a block of code."""
    found, fence = [], None
    for n, line in enumerate(text.splitlines()):
        m = FENCE.match(line)
        if m:
            fence = m[1][0] * 3 if fence is None else None if m[1].startswith(fence) else fence
        elif fence is None and (h := HEADING.match(line)):
            found.append((n, len(h[1]), h[2]))
    return found


def cut(text, level):
    """The opening and [(title, text)], split at the headings of that level or above."""
    lines, at = text.splitlines(), [(n, t) for n, deep, t in headings(text) if deep <= level]
    ends = [n for n, _ in at[1:]] + [len(lines)]
    return "\n".join(lines[:at[0][0]] if at else lines).strip(), [(t, "\n".join(lines[n:e]).strip()) for (n, t), e in zip(at, ends)]


def split(text):
    """The opening and the parts. The title of the document and what follows it are the opening, not a part."""
    deeps = [deep for _, deep, _ in headings(text)]
    level = next((n for n in (2, 1, 3) if len([d for d in deeps if d == n]) > 2), 3)
    start, parts = cut(text, level)
    if level > 1 and deeps.count(1) == 1 and not start and re.match(r"#\s", parts[0][1]):
        start, parts = parts[0][1], parts[1:]
    return start, parts


def short(t, most):
    return t if len(t) <= most else t[:most - 1].rsplit(" ", 1)[0] + "…"


def first_words(body):
    """The first sentence of a part, to know what it holds without opening it."""
    said, fence = "", None
    for line in body.splitlines()[1:]:
        if FENCE.match(line):
            fence = None if fence else line
        elif fence is None and not line.lstrip().startswith(("#", "|", "<", "---")):
            said += " " + re.sub(r"[*`]|(?<!\w)_|_(?!\w)|^\s*(?:[-+>]|\d+[.)])\s+|!?\[([^\]]*)\]\([^)]*\)", lambda m: m[1] or "", line).strip()
        whole = re.match(r"\s*(.{30,}?[.;?!])(?:\s|$)", said)
        if whole or len(said) > 110:
            said = whole[1] if whole else said
            break
    return short(" ".join(said.split()), 100)


def inner(body):
    """The parts of a wide part, if it has them."""
    return cut(body, 3)[1][1:] if tokens(body) > WIDE and len([1 for _, deep, _ in headings(body) if deep == 3]) > 1 else []


def splits(text):
    """Whether it is long and there is somewhere to cut."""
    return tokens(text) > LONG and len(split(text)[1]) > 2


def opening(text, ask):
    """What is given first. `ask` is how the parts are asked for."""
    start, parts = split(text)
    kept, room = set(), KEPT
    for n, (title, body) in enumerate(parts):
        if LIMIT.search(title) and tokens(body) <= room:
            kept.add(n)
            room -= tokens(body)
    lines = [f"Long text (~{tokens(text)} tokens). Here {'are its opening and what limits it' if kept else 'is its opening'}. Load only the parts that the task needs: {ask}, or `all`."
             + (" Read those marked ! before acting." if any(LIMIT.search(t) for n, (t, _) in enumerate(parts) if n not in kept) else "")]
    for n, (title, body) in enumerate(parts):
        what = "below" if n in kept else first_words(body)
        lines.append(f"  {n + 1}{'!' if LIMIT.search(title) and n not in kept else ''} {short(title, 90)} (~{tokens(body)})" + (f": {what}" if what else ""))
        if n not in kept:
            lines += [f"    {n + 1}.{k} {short(t, 90)} (~{tokens(b)})" for k, (t, b) in enumerate(inner(body), 1)]
    if tokens(start) > OPENING:
        start = start[:OPENING * 4].rsplit("\n", 1)[0] + "\n\n(The opening goes on: part 0.)"
    return "\n".join(lines) + "\n\n" + "\n\n".join([start, *(parts[n][1] for n in sorted(kept))]).strip()


def closing(text):
    """[(number of its part, title)] of the last headings that say how the result is checked or handed over. A short text has no parts to ask for."""
    found = [(str(n), t) for n, (t, _) in enumerate(split(text)[1], 1)] if splits(text) else [("", t) for *_, t in headings(text)]
    return [(n, short(t, 60)) for n, t in found if CLOSING.search(t)][-3:]


def pick(text, wanted):
    """The parts asked for, in the order of the text."""
    if wanted.strip().lower() == "all":
        return text
    start, parts = split(text)
    known = {"0": start, **{str(n): body for n, (_, body) in enumerate(parts, 1)}}
    known.update({f"{n}.{k}": b for n, (_, body) in enumerate(parts, 1) for k, (_, b) in enumerate(inner(body), 1)})
    asked = [w for w in re.split(r"[\s,;]+", wanted.strip()) if w]
    odd = [w for w in asked if w not in known]
    if odd or not asked:
        raise ValueError(f"there is no part {', '.join(odd) or '?'}. It has from 0, the opening, to {len(parts)}; or `all`")
    order = [k for k in known if k in asked and k.partition(".")[0] not in (set(asked) - {k})]
    return "\n\n".join(known[k] for k in order)
