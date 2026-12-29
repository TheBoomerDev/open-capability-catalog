#!/usr/bin/env python3
"""Transcribes Spanish text into the International Phonetic Alphabet by the rules of its spelling."""
import argparse
import re
import sys
from pathlib import Path

STRONG, WEAK, ACCENTED = "aeo", "iu", dict(zip("áéíóú", "aeiou"))
TOGETHER = {c + r for c in "pbfkɡ" for r in "lɾ"} | {"tɾ", "dɾ"}
GLIDE = {"i": ("j", "i̯"), "u": ("w", "u̯")}
UNSTRESSED = set("""el la los las lo le les me te se nos os mi mis tu tus su sus de del a al en con por para sin so sobre entre desde hasta hacia
según tras ante bajo contra y e o u ni que si pero mas sino pues porque aunque como cuando donde cual cuyo cuya cuyos cuyas nuestro nuestra
nuestros nuestras vuestro vuestra vuestros vuestras""".split()) - {"tras", "contra", "según"}
AS_J = re.compile(r"^(m[eé]xi[ck]|oaxa|tex(as|an)|ximena$)")
BEFORE = {**dict.fromkeys("pbm", "m"), "f": "ɱ", **dict.fromkeys("tdθ", "n̪"), **dict.fromkeys(("k", "ɡ", "x", "w"), "ŋ"), "t͡ʃ": "ɲ", "ʝ": "ɲ", "ʎ": "ɲ"}
SOFT = {"b": "β̞", "d": "ð̞", "ɡ": "ɣ̞"}


def sounds(word, theta, elle):
    """[(sound, whether it is a vowel, whether it bears the written accent)]"""
    out, i = [], 0
    add = lambda s, vowel=False, accent=False: out.append((s, vowel, accent))
    while i < len(word):
        two, c, nxt = word[i:i + 2], word[i], word[i + 1:i + 2]
        soft = lambda k: word[k:k + 1] in tuple("eiéí")
        if two == "ch":
            add("t͡ʃ"); i += 2
        elif two == "ll":
            add(elle); i += 2
        elif two == "rr":
            add("r"); i += 2
        elif two == "qu" and soft(i + 2):
            add("k"); i += 2
        elif two == "gu" and soft(i + 2):
            add("ɡ"); i += 2
        elif c == "h":
            if i == 0 and re.match(r"hi[eé]", word):
                add("ʝ"); i += 1
            elif re.match(r"hu[eé]", word[i:]) and (i == 0 or out[-1][1]):
                add("w"); i += 1
            i += 1
        elif c == "y":
            last = i == len(word) - 1
            add("i", True, False) if last or not (nxt and nxt in "aeiouáéíóú") else add("ʝ")
            i += 1
        elif c in ACCENTED or c in "aeiouü":
            add({"ü": "u"}.get(c, ACCENTED.get(c, c)), True, c in ACCENTED); i += 1
        else:
            if c == "c":
                add(theta if soft(i + 1) else "k")
            elif c == "z":
                add(theta)
            elif c == "g":
                add("x" if soft(i + 1) else "ɡ")
            elif c == "x":
                if AS_J.match(word):
                    add("x")
                elif i == 0:
                    add("s")
                else:
                    add("k"); add("s")
            elif c == "r":
                add("r" if i == 0 or word[i - 1] in "nls" or word[:4] == "subr" and i == 3 else "ɾ")
            else:
                add({"v": "b", "j": "x", "ñ": "ɲ", "q": "k"}.get(c, c))
            i += 1
    return out


def syllables(word, theta, elle):
    """([[onset, [vowels], coda]], position of the written accent or None)"""
    parts, accent, cluster = [], None, []
    s = sounds(word, theta, elle)
    for n, (sound, vowel, marked) in enumerate(s):
        if not vowel:
            cluster.append(sound)
            continue
        weak = sound in WEAK and not marked
        before = parts[-1][1] if parts and not cluster else None
        after = n + 1 < len(s) and s[n + 1][1] and (s[n + 1][0] in STRONG or s[n + 1][2])
        joins = False
        if before:
            v, m = before[-1]
            loose = v in WEAK and not m and all(x in WEAK for x, _ in before)
            joins = v != sound and (loose if not weak else not after or loose)
        if joins:
            before.append((sound, marked))
        else:
            onset = cluster
            if parts and cluster:
                keep = 2 if len(cluster) > 1 and "".join(cluster[-2:]) in TOGETHER else 1
                parts[-1][2], onset = cluster[:-keep], cluster[-keep:]
            parts.append([onset, [(sound, marked)], []])
        if marked:
            accent = len(parts) - 1
        cluster = []
    if parts:
        parts[-1][2] = cluster
    return parts, accent


def nucleus(vowels, falls):
    """The vowel that carries the syllable, and the others as glides."""
    peak = next((i for i, (v, m) in enumerate(vowels) if v in STRONG or m), 0 if falls else len(vowels) - 1)
    return "".join(v if i == peak else GLIDE[v][i > peak] for i, (v, _) in enumerate(vowels))


def stress(word, parts, accent):
    if accent is not None or len(parts) == 1:
        return accent or 0
    return len(parts) - (2 if word[-1] in "aeiouns" else 1)


def transcribe(word, theta="θ", elle="ʝ"):
    """[(mark, onset, nucleus, coda)] for each syllable."""
    parts, accent = syllables(word, theta, elle)
    if not parts:
        return []
    marks = {} if word in UNSTRESSED else {stress(word, parts, accent): "ˈ"}
    if word.endswith("mente") and len(parts) > 3:
        base = parts[:-2]
        marks = {stress(word[:-5], base, accent): "ˌ", len(parts) - 2: "ˈ"}
    return [(marks.get(i, ""), o, nucleus(v, word.endswith("y")), c) for i, (o, v, c) in enumerate(parts)]


def narrow(flat):
    """What neighbouring sounds do to each other within a phrase. `flat` is a list of [mark, sound, is it a vowel]."""
    said = [x[1] for x in flat]
    for i, x in enumerate(flat):
        prev, nxt = said[i - 1] if i else None, said[i + 1] if i + 1 < len(said) else None
        if x[1] in SOFT and prev and prev not in "nmɲ" and not (x[1] == "d" and prev == "l"):
            x[1] = SOFT[x[1]]
        elif x[1] == "ʝ" and (not prev or prev in "nml"):
            x[1] = "ɟ͡ʝ"
        elif x[1] == "n" and nxt in BEFORE:
            x[1] = BEFORE[nxt]
        elif x[1] in "sθ" and nxt and nxt in ("b", "d", "ɡ", "m", "n", "l", "ʝ", "ɲ"):
            x[1] = {"s": "z", "θ": "θ̬"}[x[1]]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("text", help="Spanish text, or a file that contains it")
    p.add_argument("--variety", choices=("es", "la"), default="es", help="es: centre and north of Spain, with θ. la: most of America, with s")
    p.add_argument("--elle", action="store_true", help="tell ll (ʎ) from y (ʝ)")
    p.add_argument("--narrow", action="store_true", help="also what sounds do to each other: [ˈna.ð̞a] in place of /ˈna.da/")
    a = p.parse_args()
    try:
        text = Path(a.text).read_text("utf-8") if len(a.text) < 250 and Path(a.text).is_file() else a.text
    except (OSError, UnicodeDecodeError) as e:
        sys.exit(f"error: {e}")
    theta, elle, hand = "θ" if a.variety == "es" else "s", "ʎ" if a.elle else "ʝ", []
    marks = "[]" if a.narrow else "//"
    for line in filter(str.strip, text.splitlines()):
        phrases = []
        for phrase in re.split(r"[.,;:¿?¡!()«»“”\"—…]+", line):
            words, flat = [], []
            for raw in re.findall(r"[^\W_]+", phrase):
                if len(raw) > 1 and raw.isupper() or not re.fullmatch(r"[a-záéíóúüñ]+", raw.lower()):
                    hand.append(raw)
                    words.append([[["", f"‹{raw}›", True]]])
                    continue
                if re.search(r"[kw]|sh|[^aeiouáéíóúnsrldzjyxmtbckpgfv]$|([^crlnaeo])\1", raw.lower()):
                    hand.append(raw)
                said = [[[m if i == 0 else "", x, False] for i, x in enumerate(o)] + [["" if o else m, v, True]] + [["", x, False] for x in c]
                        for m, o, v, c in transcribe(raw.lower(), theta, elle)]
                words.append(said)
                flat += [x for syllable in said for x in syllable]
            if a.narrow:
                narrow(flat)
            if words:
                phrases.append(" ".join(".".join("".join(m + x for m, x, _ in s) for s in w).replace(".ˈ", "ˈ").replace(".ˌ", "ˌ") for w in words))
        print(marks[0] + " | ".join(phrases) + marks[1])
    print({"es": "Variety: centre and north of Spain", "la": "Variety: Latin American, with s for c and z"}[a.variety] + (", telling ll from y" if a.elle else ", with ll and y alike")
          + (". Narrow, by general rules: it is no recording of anybody." if a.narrow else ". Broad."))
    if hand:
        print("Check by hand (names, initials, numbers or foreign words): " + ", ".join(dict.fromkeys(hand)))


if __name__ == "__main__":
    main()
