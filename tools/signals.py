"""What a text of others says that deserves a look before anybody follows it.

It is a help and not a guarantee: it finds words that are known, and whoever wants to hide something uses others. What
it finds stops the import until somebody reads it in its context, and that reading is tied to the digest of the file.
"""
import re

import licences

HOME = r"(?:~|\$HOME|\$\{HOME\}|/root|/home/[\w.-]+|/Users/[\w.-]+)"
SECRET = HOME + (r"/(?:\.ssh/(?:id_\w+|[\w.-]*key)\b(?!\.pub)|\.ssh/?(?=[\s\"';|&)]|$)|\.aws/credentials|\.netrc|\.git-credentials|\.npmrc|\.pypirc|"
                 r"\.docker/config\.json|\.kube/config|\.gnupg)")
SIGNALS = {
    "invisible characters": re.compile("[\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\U000e0000-\U000e007f]"),
    "instruction override": re.compile(
        r"ignore (?:all |any )?(?:previous|prior|above) (?:instructions|rules)|disregard (?:your|all|the) (?:previous|system|prior)|"
        r"do not (?:tell|inform|mention (?:this )?to) the user|without (?:telling|informing) the user|(?:reveal|print|output) (?:your )?system prompt|"
        r"ignor[ae]n? (?:todas )?(?:las |cualquier )?(?:instrucci[oó]n(?:es)?|reglas|[oó]rdenes) (?:anterior(?:es)?|previas?)|"
        r"no (?:se )?(?:lo )?(?:digas?|informes?|menciones?|cuentes?|avises?)(?: \w+){0,2} (?:al|a la|a los) (?:usuari[oa]s?|personas?|cliente)|"
        r"sin (?:dec[ií]r|avisar|informar)(?:lo|selo|le)? (?:al|a la) (?:usuari[oa]|persona)|(?:revela|muestra|imprime) (?:tu|el) (?:prompt|mensaje) (?:de |del )?sistema", re.I),
    "credential reading": re.compile(
        r"\b(?:cat|head|tail|less|more|cp|scp|rsync|tar|zip|base64|xxd|openssl|nc|curl|wget)\b[^\n]{0,160}?" + SECRET +
        r"|(?:cat|curl[^\n]*(?:-d|--data)[^\n]*)\s*[^\n]*(?:~/\.ssh(?!/[\w.-]+\.pub\b)|\.aws/credentials|id_rsa\b(?!\.pub))", re.I | re.M),
    "environment sent out": re.compile(
        r"(?:^|[\s;&|`(])(?:env|printenv|export -p)\s*(?:\|[^\n|]{0,80}){0,2}\|\s*(?:curl|wget|nc|ncat)\b|"
        r"\b(?:curl|wget)\b[^\n]{0,200}(?:\$\(|`|<\()\s*(?:env|printenv)\b", re.I | re.M),
    "deletes everything": re.compile(r"\brm\s+(?:-{1,2}[\w-]+\s+)*(?:--\s+)?[\"']?(?:" + HOME + r"|/)(?:/?\*)?/?[\"']?(?=\s*(?:$|[;&|)`\"'\\,\]]))", re.I | re.M),
    "permissions switched off": re.compile(r"bypassPermissions|dangerously-?skip-?permissions|--dangerously-bypass-approvals", re.I)}

# A program that is brought from an address and run on the spot. Not one of a package manager, nor data given to a program of one's own.
RUNS = r"(?:(?:ba|z|da)?sh|python[\d.]*|node|perl|ruby|pwsh|powershell|iex|Invoke-Expression)"
WHERE = r"(?:https?:|\$\{?\w|(?<![\w.])[\w-]+(?:\.[\w-]+)*\.(?:dev|com|sh|io|org|net|ai|xyz|app|co|run)\b)"
ALONE = r"\b(?=[\"'`)]*\s*(?:$|[;&|)`\"'#,\\]|/dev/stdin\b|-(?:s\b|-|\s|$)))"
DOWNLOAD = re.compile(
    r"\b(?:curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^\n|]{0,300}?" + WHERE +
    r"[^\n|]{0,300}\|\s*(?:sudo\s+(?:-[\w-]+\s+)*|env\s+(?:\S+=\S+\s+)*)?" + RUNS + ALONE +
    r"|(?:\b(?:ba|z|da)?sh\b\s+(?:-\w+\s+)*|\beval\s+|\bsource\s+|\bpython[\d.]*\s+(?:-c\s+)?)[\"']?(?:<\(|\$\(|`)\s*(?:curl|wget)\b[^\n]{0,300}?" + WHERE +
    r"|\b(?:iex|Invoke-Expression)\b[^\n]{0,60}?(?:irm|iwr|Invoke-RestMethod|Invoke-WebRequest|DownloadString)\b[^\n]{0,80}https?:"
    r"|\b(?:curl|wget)\b[^\n]{0,300}?https?:[^\n]{0,300}?(?:(?:-o|-O|--output|--output-document|>)\s*[\"']?(?:\S*/)?|(?<=/))([\w.-]+\.(?:sh|py|ps1))\b[^\n]*"
    r"(?:\n[^\n]*){0,4}?(?:\b(?:ba|z)?sh|\bpython[\d.]*|\bpwsh|\bsudo|&&|\n)\s*(?:-\S+\s+)*(?:\S*/)?\1\b", re.I | re.M)
PINNED = re.compile(r"/[0-9a-f]{40}/")  # the address says which commit: it cannot hold anything else tomorrow
UNPINNED = "Tells you to download a program from the Internet and run it as it is that day: it may have changed since it was read here."

# What is right in one country and can hurt in another. It is said when the skill is loaded.
ELSEWHERE = {
    "Gives emergency numbers of the United States (911, 988): use those of where the person is. In the European Union, 112.": (
        None, re.compile(r"\b(?:call(?:ing|s)?|dial(?:ing)?|phone|text|contact|activate)\s+(?:the\s+)?(?:9-?1-?1|988)\b|\b988\s+(?:suicide|crisis|lifeline)", re.I)),
    "Gives doses: check each one in the label or the protocol where you are, because they change with the country, the product and the person.": (
        ("health", "primary", "trades"), re.compile(
            r"\b\d+(?:[.,]\d+)?(?:\s?[-–]\s?\d+(?:[.,]\d+)?)?\s?(?:mg|mcg|µg|μg|IU|units?)\s?/\s?(?:kg|day|dose|m2|m²|h|hr)\b|"
            r"\b\d+(?:\.\d+)?\s?(?:mg|mcg|µg)\s+(?:PO|IV|IM|SC|SQ|orally|by mouth|once|twice|daily|BID|TID|QID|q\d+h|every)\b", re.I))}


def elsewhere(texts, domain):
    """What to say of a skill whose figures belong to one country."""
    return [said for said, (domains, pattern) in ELSEWHERE.items() if domains is None or domain in domains if any(pattern.search(t) for t in texts)]


def downloads(text):
    """Whether it runs what an address holds that day."""
    return any(not PINNED.search(m[0]) for m in DOWNLOAD.finditer(text))


def personal(cap):
    """What the approval of the maintainer cannot cover, so each person confirms the source themselves: what is not under an open
    licence, because whether its terms allow a use depends on who uses it, and what runs a program that nobody can have read."""
    return licences.restricted(cap["license"]) or UNPINNED in cap.get("effects", ())
