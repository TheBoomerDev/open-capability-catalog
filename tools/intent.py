"""What a person's words ask for, before searching: whether there is work to start, and who they are talking about.

Small readings, by rule, in English and Spanish and, for what not to do, Galician. They only recognise what is plain: anything else goes on to the
search as before, because losing a real request costs more than an unneeded suggestion.
"""
import re

# Verbs that also follow a bare “no” or “don't” when somebody describes a problem: “no puedes entrar”, “don't know why”.
STATES = "tienes|puedes|sabes|entiendes|ves|eres|estas|quieres|vienes|debes|funcionas"
IDLE = [re.compile(x) for x in (
    # Greeting and thanks
    r"(hola|buenas|buenos dias|buenas (tardes|noches)|que tal|como (estas|vas)|bos dias|hello|hi|hey|good (morning|afternoon|evening)|how are you)( a todos| there| all)?",
    r"((hoy )?(solo|only|just|i just|i only) )?(queria|wanted to) (saludarte|saludar|say (hi|hello))",
    r"(muchas |mil )?(gracias|grazas)( por (todo|la ayuda|tu ayuda))?|(many |ok |okay )?(thanks|thank you|cheers)( a lot| so much| for everything)?",
    r"(con (esto|eso) )?(ya )?(me (vale|basta|sirve)|es suficiente|esta bien asi)( asi| con (esto|eso))?|(that'?s|that is) (all|enough|it)( i needed| for now| for today)?",
    # Taking leave
    r"(adios|chao|ciao|bye( bye)?|goodbye|farewell|hasta (luego|pronto|manana|la vista|la proxima|otra)|nos vemos|ata logo|see (you|ya)( (later|soon|tomorrow|around))?)( a todos| all| everyone)?",
    # Pause
    r"(por favor )?(no hagas|no toques|no cambies|do not do|don'?t do|do not touch|don'?t touch|do) (nada|nothing|anything)( mas| more| else)?( (hasta|until|por ahora|for now|yet|de momento).*)?",
    r"(espera|esperate|para|wait|stop|pause|hold on)( (un (momento|segundo)|a moment|a second|here|there|now|ahora|ahi|a que .*|hasta .*|for (my|me) .*|until .*))?( please| por favor)?",
    # Cancelling
    r"(olvida|cancela|deja|forget|cancel|drop)(lo|la)?( about)?( (todo|eso|esto|it|that|this|everything|(el|la|lo|the|my) (encargo|tarea|trabajo|anterior|de antes|pedido de antes|previous (task|request|job)|task|request|job|last (task|request|job))( de antes| anterior)?))?",
    # Nothing decided
    r"(todavia|aun) no (he decidido|se)( (que|lo que) .*)?|i (haven'?t|have not) decided( yet| what .*)?|not sure (yet )?what i want",
)]
# Only what not to do
BANS = [re.compile(x) for x in (
    r"(por favor )?no (?!(" + STATES + r")\b)[a-z]+[ae](s|is)( .*)?",
    r"(por favor )?non (?!(tes|podes|sabes|entendes|ves|es|estas|queres|vas|debes|funcionas)\b)[a-z]+[ae]s( .*)?",
    r"no quiero (que [a-z]+[ae]s .*|(un|una|unos|unas|ningun|ninguna|nada|mas)\b.*)",
    r"(please )?(do not|don'?t|never) (?!(know|understand|see|have|want|get|work|remember|think|like|feel|need)\b)[a-z]+( .*)?",
    r"i (do not|don'?t) (want|need) (a|an|any|anything|you to)\b.*",
    r"no [a-z][a-z -]{2,40} (please|needed|required|today|for now|thanks)",
    r"(ni|nor|or) (un|una|a|an) [a-z]+",
)]
IDLE += BANS


def plain(text):
    t = text.lower().replace("’", "'")
    for a, b in zip("áéíóúüàèìòù", "aeiouuaeiou"):
        t = t.replace(a, b)
    return t


def clauses(text):
    """The parts that could each be a request. A comma or an “and” may join a ban to a real errand: “no borres nada y arregla esto”."""
    return [x.strip() for x in re.split(r"[.;:,!?¿¡\n]+|\s+(?:pero|but|y|and|e)\s+", plain(text)) if x.strip()]


def idle(text):
    """True when there is nothing to start: a greeting, thanks, a pause, a cancellation or only what not to do."""
    parts = clauses(text)
    return bool(parts) and all(any(r.fullmatch(p) for r in IDLE) for p in parts)


# Small words that give a language away. Those that are also English (“a”, “no”, “me”, “on”, “die”, “son”, “pour”) are left out.
OTHERS = set("""el la los las un una unos unas del al que se su sus mi mis tu tus es esta este esto estas estos con sin para por como
cuando donde cual quien pero muy mas ya hay tengo tiene quiero necesito hacer ha han he y lo le les nos si porque hasta desde sobre entre
de en o os as um uma do da dos das ao nao non na nas nos meu minha teu seu sua com sem mais ten teño quero preciso facer isto unha
je tu il elle nous vous le les des du une et est pas ne mon ma mes dans avec sans pourquoi comment quel quelle
der das und ist nicht ein eine mit ohne wie warum ich mein meine wir sie zu auf fur von
il gli uno che di non sono mio mia perche dove
els amb sense meu meva perque com fer""".split()) - {"do", "as", "me", "no", "on", "com", "he", "si", "ha", "o", "y", "ten"}
ENGLISH = set("""the an of to in on for and or is are was were be my our your his her its their this that these those it i we you she
they with without from by at not do does did how what why when where which who can should would will has have had if but than then
into over under after before between about""".split())


def not_english(text):
    """True when it is plainly in another language, so that whoever understands it translates before searching.

    By its small words and by letters English does not have. A label with neither (“factura luz”) is not recognised:
    better to miss it than to send back somebody who already wrote in English."""
    if re.search(r"[¿¡ñß]|[^\W\d_a-zA-Z\u00c0-\u024f]", text):
        return True
    said = re.findall(r"[a-z'-]+", plain(text))
    other = sum(w in OTHERS for w in said)
    accents = len(re.findall(r"\w*[áéíóúàèìòùâêôãõçäöü]\w*", text.lower()))
    return other + accents > sum(w in ENGLISH for w in said)


QUOTE = re.compile(r"«[^»]*»|“[^”]*”|\"[^\"]*\"")
# Work on the words themselves: what is quoted is the material, not the errand.
WORDING = re.compile(r"\b(traduc\w*|translat\w*|corrig\w*|corrix\w*|proofread|reescrib\w*|rewrite|rephrase|deletrea|spell|pronuncia\w*|pronounce|titul\w*|como se (dice|escribe|di)|how do you (say|spell)|que significa|what does)\b")
APART = re.compile(r"(sin|sen) (hacer|facer) .*|without doing .*|(no|non|not) (el|la|los|las|lo|o|a|os|as|the|his|her|its|su|sus|seu|sua)( (su|seu|sua))? [a-z]+")


def core(text):
    """The request without what it says not to do, nor the words it quotes to have them translated or corrected."""
    kept = QUOTE.sub(" ", text) if WORDING.search(plain(QUOTE.sub(" ", text))) else text
    parts = [x.strip() for x in re.split(r"(?<=[.;:!?\n,])\s+", kept) if x.strip()]
    asked = [p for p in parts if not any(b.fullmatch(plain(p).strip(" .;:!?,¿¡")) for b in (*BANS, APART))]
    return " ".join(asked) if asked and re.search(r"\w{3}", " ".join(asked)) else text


WAS = r"\b(ya no (soy|trabajo|ejerzo)|no soy|era|fui|antes (era|trabajaba)|(i'?m|i am) (not|no longer)|i (was|used to be|worked as)|not an?)\b"
OWN = r"\b(soy|trabajo (de|como|en)|me dedico|ejerzo (de|como)|(i'?m|i am) (an?|the)\b|i work (as|in)|i work|my (job|trade) is|mi (oficio|profesion) es)"
OTHER = (r"\b(mi|mis|su|tu|nuestro|nuestra|my|his|her|our|your) [a-z]+( [a-z]+)? (es|son|era|is|are|was|trabaja|works)\b"
         r"|\b(he|she|they|el|ella) (is|are|es|trabaja|works)\b"
         r"|\b(busco|buscamos|contratar|contrato a|necesito (a )?(un|una)|hay (algun|alguna|un|una)|conoces (a )?(un|una|algun|alguna)|llamar a|looking for|hire|hiring|need an?|is there an?|find me an?|call an?)\b")


def speaker(text):
    """(the words that describe the person who speaks, whether the rest only names somebody else).

    “My partner is a doctor, I teach” is about a teacher; “I need a plumber” is about nobody's own trade."""
    parts = clauses(text)
    away = [bool(re.search(WAS, p) or (re.search(OTHER, p) and not re.search(OWN, p))) for p in parts]
    if not any(away):
        return text, False
    mine = [p for p, a in zip(parts, away) if not a and re.search(OWN, p)] or [p for p, a in zip(parts, away) if not a]
    return ". ".join(mine), not mine
