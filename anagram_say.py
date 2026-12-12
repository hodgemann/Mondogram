#!/usr/bin/env python3
"""Generate finite anagram sentences at a chosen diction.

`say` tries a fixed set of finite-clause frames. Inside a frame, longer
words are tried first. Every word that fits the frame is kept, including
a seven-word line. A line is kept only when `exact_letters` from the
checker accepts it.

The plain vocabulary is the SCOWL word list plus the bawdy list and the
closed class. The Google 10k list is only the old frequent core: cameo
uses exactly one word outside it, and uncommon uses at least one.
"""

from __future__ import annotations

import sys
from collections import defaultdict, namedtuple
from pathlib import Path

from anagram_check import exact_letters, letters

DATA = Path(__file__).resolve().parent / "data"
AZ = "abcdefghijklmnopqrstuvwxyz"

LEARNED = {
    "logorrhea", "logorrheic", "peroration", "persiflage", "palimpsest",
    "profligate", "epistrophe", "phosphene", "phronesis", "hermeneia",
    "clementia", "coprolite", "neologism", "whoredom", "lewdness",
    "solecism", "sapphism", "eschaton", "episteme", "congress", "eromenos",
    "epigraph", "epigram", "epistle", "epitaph", "polemic", "satire",
    "screed", "tirade", "lampoon", "theoria", "sophist", "strophe",
    "noesis", "noetic", "pathic", "demirep", "glans", "gonad", "spoonerism",
}
LEARNED_ADJ = {"logorrheic", "profligate", "noetic", "pathic", "polemic"}
# A person, not an abstract. person_obj verbs may take these, not episteme.
PERSON_LEARNED = {"sophist", "eromenos", "demirep", "pathic", "profligate"}
EXCLUDED = {
    "incest", "rape", "raped", "rapes", "shemale", "shemales",
    "pedant", "pedantic",
}
# Filled by build(). Words from the general vocabulary that are not in the
# Google 10k list and not closed-class function words.
FREQUENT: set[str] = set()

# past, lemma, i/t/b, animate subject required, person/body object required
VERBS = [
    ("came", "come", "i", False, False),
    ("went", "go", "i", False, False),
    ("left", "leave", "b", False, False),
    ("died", "die", "i", False, False),
    ("lay", "lie", "i", False, False),
    ("rose", "rise", "i", False, False),
    ("grew", "grow", "i", False, False),
    ("remained", "remain", "i", False, False),
    ("ended", "end", "b", False, False),
    ("failed", "fail", "i", False, False),
    ("started", "start", "b", False, False),
    ("stopped", "stop", "b", False, False),
    ("passed", "pass", "b", False, False),
    ("lasted", "last", "i", False, False),
    ("rested", "rest", "i", False, False),
    ("spread", "spread", "b", False, False),
    ("slid", "slide", "i", False, False),
    ("sped", "speed", "i", False, False),
    ("formed", "form", "b", False, False),
    ("opened", "open", "b", False, False),
    ("closed", "close", "b", False, False),
    ("freed", "free", "t", False, False),
    ("showed", "show", "t", True, False),
    ("held", "hold", "t", False, False),
    ("sent", "send", "t", False, False),
    ("spent", "spend", "t", False, False),
    ("led", "lead", "t", False, False),
    ("fed", "feed", "t", False, False),
    ("read", "read", "b", False, False),
    ("lost", "lose", "b", False, False),
    ("kept", "keep", "t", False, False),
    ("made", "make", "t", True, False),
    ("got", "get", "t", True, False),
    ("had", "have", "t", True, False),
    ("saw", "see", "t", True, False),
    ("heard", "hear", "t", True, False),
    ("felt", "feel", "t", True, False),
    ("told", "tell", "t", True, True),
    ("asked", "ask", "t", True, True),
    ("met", "meet", "b", True, True),
    ("ate", "eat", "t", True, False),
    ("sat", "sit", "i", True, False),
    ("stood", "stand", "i", True, False),
    ("slept", "sleep", "i", True, False),
    ("smiled", "smile", "i", True, False),
    ("danced", "dance", "i", True, False),
    ("cried", "cry", "i", True, False),
    ("hoped", "hope", "i", True, False),
    ("feared", "fear", "b", True, False),
    ("waited", "wait", "i", True, False),
    ("agreed", "agree", "i", True, False),
    ("wondered", "wonder", "i", True, False),
    ("tried", "try", "t", True, False),
    ("helped", "help", "t", True, True),
    ("watched", "watch", "t", True, False),
    ("reached", "reach", "t", True, False),
    ("dropped", "drop", "t", True, False),
    ("missed", "miss", "t", True, False),
    ("needed", "need", "t", True, False),
    ("wanted", "want", "t", True, False),
    ("shared", "share", "t", True, False),
    ("faced", "face", "t", True, False),
    ("forced", "force", "t", True, False),
    ("served", "serve", "t", True, False),
    ("raised", "raise", "t", True, False),
    ("praised", "praise", "t", True, True),
    ("named", "name", "t", True, True),
    ("hired", "hire", "t", True, True),
    ("fired", "fire", "t", True, True),
    ("chased", "chase", "t", True, True),
    ("hated", "hate", "t", True, True),
    ("loved", "love", "t", True, True),
    ("greeted", "greet", "t", True, True),
    ("seated", "seat", "t", True, True),
    ("phoned", "phone", "t", True, True),
    ("saved", "save", "t", True, False),
    ("used", "use", "t", True, False),
    ("offered", "offer", "t", True, False),
    ("followed", "follow", "t", True, True),
    ("answered", "answer", "t", True, True),
    ("painted", "paint", "t", False, False),
    ("planted", "plant", "t", False, False),
    ("noted", "note", "t", False, False),
    ("listed", "list", "t", False, False),
    ("ordered", "order", "t", False, False),
    ("reported", "report", "t", False, False),
    ("learned", "learn", "t", True, False),
    ("changed", "change", "t", False, False),
    ("washed", "wash", "t", False, False),
    ("wished", "wish", "i", True, False),
    ("dared", "dare", "i", True, False),
    ("cared", "care", "i", True, False),
    ("worried", "worry", "i", True, False),
    ("preferred", "prefer", "t", True, False),
    ("expected", "expect", "t", True, False),
    ("decided", "decide", "t", True, False),
    ("created", "create", "t", True, False),
    ("prepared", "prepare", "t", True, False),
    ("compared", "compare", "t", True, False),
    ("described", "describe", "t", True, False),
    ("explained", "explain", "t", True, False),
    ("mentioned", "mention", "t", True, False),
    ("imagined", "imagine", "t", True, False),
    ("realized", "realize", "t", True, False),
    ("reduced", "reduce", "t", True, False),
    ("produced", "produce", "t", True, False),
    ("covered", "cover", "t", True, False),
    ("stored", "store", "t", True, False),
    ("shaped", "shape", "t", True, False),
    ("scored", "score", "b", True, False),
    ("flashed", "flash", "b", True, False),
    ("stripped", "strip", "t", True, False),
    ("screwed", "screw", "t", True, True),
    ("peed", "pee", "i", True, False),
    ("pissed", "piss", "i", True, False),
    ("shit", "shit", "i", True, False),
    ("farted", "fart", "i", True, False),
    ("pooped", "poop", "i", True, False),
    ("moaned", "moan", "i", True, False),
    ("groped", "grope", "t", True, True),
    ("whipped", "whip", "t", True, True),
    ("teased", "tease", "t", True, True),
    ("laid", "lay", "t", True, True),
    ("crept", "creep", "i", True, False),
]

PRED_ADJ = {
    "screwed", "groped", "stripped", "pissed", "whipped", "teased", "flashed",
    "opened", "closed", "freed", "lost", "spent", "forced", "shared", "tired",
    "pleased", "armed", "worn", "scared", "raised", "named", "painted", "used",
    "covered", "stored", "shaped", "changed", "washed", "prepared", "reduced",
}

NAMES = """
gene peter homer helen grace roger diane alice rose hope faith lee reed dean
drew dale hale neil noel noah owen ira seth saul fred eric carl earl sean chad
thad wade omar oscar miles simon andrew thomas daniel stephen nicholas charles
thea theo nora rita rosa lena mae fred helen pearl opal dawn april gail
""".split()

ANIMATE = {
    "professor", "man", "men", "woman", "women", "person", "people", "girl",
    "girls", "priest", "friend", "father", "mother", "doctor", "teacher",
    "writer", "speaker", "student", "poet", "host", "god", "master", "sister",
    "wife", "son", "child", "children", "dog", "cat", "fish", "sheep", "hog",
    "whore", "whores", "milf", "milfs", "pimp", "pimps", "creep", "creeps",
    "tramp", "escort", "escorts", "flasher", "flashers", "model", "lord",
    "maid", "hero", "sage", "fool", "liar", "thief", "angel", "giant", "chief",
    "editor", "actor", "client", "general", "pilot", "soldier", "parent",
    "niece", "nephew", "teen", "elder", "witch", "ghost", "pope", "seer",
    "crone", "demon", "gnome", "pig", "pet", "rat", "horse", "bird", "wife",
}

BODY = {
    "penis", "nipple", "nipples", "ass", "clit", "shaft", "thong", "thongs",
    "glans", "gonad", "erection", "panties", "head", "hand", "face", "heart",
    "lip", "lips", "tongue", "finger", "fingers", "leg", "legs", "arm", "arms",
    "foot", "feet", "ear", "ears", "nose", "mouth", "hair", "skin", "bone",
    "bones", "chest", "breast", "waist", "thigh", "hip", "hips",
}

MASS = {
    "speech", "semen", "sperm", "porn", "crap", "shit", "piss", "cream",
    "erotica", "hope", "time", "water", "food", "art", "music", "heat",
    "light", "power", "money", "news", "work", "help", "fear", "fire", "air",
    "ice", "oil", "gas", "tea", "fat", "meat", "rice", "wood", "wool", "soil",
    "sand", "rain", "wind", "grass", "wheat", "corn", "wine", "flesh", "gold",
    "silver", "paper", "stuff", "research", "evidence", "advice", "information",
    "logorrhea", "persiflage", "whoredom", "lewdness", "sapphism", "theoria",
    "noesis", "phronesis", "hermeneia", "clementia", "episteme", "satire",
}

FORCE_PL = {"people", "men", "women", "children", "whores", "girls", "pimps", "creeps"}
FORCE_BOTH = {"sheep", "fish"}

BAWDY_NOUNS = {
    "penis", "semen", "sperm", "whore", "whores", "porn", "porno", "nipple",
    "nipples", "shaft", "thong", "thongs", "orgasm", "orgasms", "erection",
    "panties", "erotica", "milf", "milfs", "flasher", "flashers", "escort",
    "escorts", "pimp", "pimps", "ass", "head", "seed", "cream", "clit", "tramp",
    "crap", "creep", "creeps", "sheep", "hog", "rim", "rims",
}
BAWDY_ADJ = {"lewd", "erotic", "moist", "oral", "hardcore", "topless"}

CLOSED = {
    "the", "a", "an", "her", "his", "its", "some", "no", "this", "these",
    "those", "he", "she", "it", "we", "me", "him", "them", "of", "on", "in",
    "to", "for", "with", "from", "at", "as", "into", "onto", "over", "after",
    "near", "off", "upon", "among", "amid", "across", "along", "toward",
    "towards", "past", "per", "than", "since", "despite", "and", "or", "if",
    "so", "while", "when", "where", "once", "is", "are", "was", "were", "who",
    "whom", "whose", "which", "not", "nor", "than", "then", "that",
}

NOT_NOUNS = {
    "somewhere", "anywhere", "something", "nothing", "someone", "anyone",
    "everyone", "everything", "perhaps", "maybe", "really", "already",
    "always", "never", "today", "tomorrow", "yesterday", "please", "hello",
    "thanks",
}

BAD = CLOSED | NOT_NOUNS | {
    "be", "been", "being", "do", "did", "does", "have", "has", "had", "can",
    "may", "might", "must", "will", "would", "should", "each", "both", "same",
    "such", "own", "very", "just", "also", "still", "back", "even", "ever",
    "away", "well", "down", "up", "out", "all", "any", "many", "much", "more",
    "most", "less", "least", "other", "another", "one", "two", "too", "now",
    "how", "here", "there", "again", "further", "about", "above", "under",
    "before", "whether", "into", "onto", "off", "out", "i", "me", "my", "our",
    "their", "what", "why", "who", "few", "lot", "lets", "let", "yes", "ok",
    "mr", "mrs", "dr", "vs", "etc", "eg", "ie",
}

PREPS = [
    "of", "on", "in", "to", "for", "with", "from", "at", "into", "onto",
    "over", "after", "near", "among", "amid", "across", "along", "toward",
    "towards", "past", "upon", "off", "per", "than", "since", "despite",
]
SUBS = ["while", "when", "where", "after", "once", "if", "as"]
CONJS = ["and", "or", "so"]
DETS = [
    ("the", "any"), ("her", "any"), ("his", "any"), ("its", "any"),
    ("a", "sg_consonant"), ("an", "sg_vowel"), ("some", "pl_or_mass"),
    ("this", "sg"), ("these", "pl"), ("no", "any"),
]

GOOD = {
    ("gene", "peed", "while", "the", "professor", "came"): 10000,
    ("the", "professor", "came", "while", "gene", "peed"): 9000,
    ("the", "professor", "peed", "while", "gene", "came"): 8000,
    ("gene", "came", "while", "the", "professor", "peed"): 7000,
}

Tok = namedtuple(
    "Tok",
    "text vec kind number mass animate learned body person_obj anim_subj detrule",
)


def pack(text: str) -> int:
    n = 0
    for ch in text:
        if "a" <= ch <= "z":
            n += 1 << ((ord(ch) - 97) * 4)
    return n


def fits(word: int, rem: int) -> bool:
    x, y = word, rem
    while x:
        if (x & 15) > (y & 15):
            return False
        x >>= 4
        y >>= 4
    return True


def nletters(p: int) -> int:
    n = 0
    while p:
        n += p & 15
        p >>= 4
    return n


def spends(word: str, doubled: list[str]) -> list[str]:
    return [ch for ch in doubled if ch in word]


def load_words(path: Path) -> set[str]:
    out = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip().lower()
        if line.isascii() and line.isalpha():
            out.add(line)
    return out


def load_pos(path: Path) -> tuple[dict[str, str], set[str]]:
    pos: dict[str, str] = {}
    lower_forms: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        word, tag = parts[0], parts[1]
        if word.isascii() and word.isalpha():
            pos[word] = tag
            if len(parts) > 2 and parts[2] == "1":
                lower_forms.add(word)
    return pos, lower_forms


def _paradigm_forms(word: str) -> tuple[list[str], list[str]]:
    if word.endswith("e"):
        return [word[:-1] + "ed"], [word[:-1] + "ing"]
    if len(word) >= 2:
        doubled = word + word[-1]
        return [word + "ed", doubled + "ed"], [word + "ing", doubled + "ing"]
    return [], []


def verbish(word: str, vocab: set[str]) -> bool:
    eds, ings = _paradigm_forms(word)
    return any(form in vocab for form in eds) and any(form in vocab for form in ings)


def _has_vowel(word: str) -> bool:
    return any(ch in "aeiou" for ch in word)


def _plural_of(word: str) -> str | None:
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"
    if len(word) > 2 and word.endswith("y") and word[-2] not in "aeiou":
        return word[:-1] + "ies"
    if word.endswith("s"):
        return None
    return word + "s"


def _stem_blocked(word: str, pos: dict[str, str], vocab: set[str], known: set[str]) -> bool:
    """True when `word` is an inflection of a verb or adjective, not a noun."""
    if word in known:
        return False
    stems = []
    if len(word) > 4 and word.endswith("ies"):
        stems.append(word[:-3] + "y")
    if len(word) > 3 and word.endswith("es"):
        stems.append(word[:-2])
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        stems.append(word[:-1])
    if len(word) > 4 and word.endswith("ed"):
        stems.append(word[:-2])
        if word.endswith("ied"):
            stems.append(word[:-3] + "y")
    if len(word) > 5 and word.endswith("ing"):
        stems.append(word[:-3])
        stems.append(word[:-3] + "e")
    if len(word) > 5 and word.endswith("ier"):
        stems.append(word[:-3])
        stems.append(word[:-3] + "y")
    if len(word) > 6 and word.endswith("est"):
        stems.append(word[:-3])
        stems.append(word[:-3] + "e")
    allowed = False
    blocked = False
    for stem in stems:
        if stem in known or (
            pos.get(stem) in {"NOUN", "PROPN"} and not verbish(stem, vocab)
        ):
            allowed = True
        elif verbish(stem, vocab) or pos.get(stem) in {"VERB", "ADJ", "ADV", "AUX"}:
            blocked = True
    if allowed:
        return False
    return blocked


_LEXICON = None


def lexicon():
    """SCOWL spellings, the old frequent core, and a part of speech for each word."""
    global _LEXICON
    if _LEXICON is not None:
        return _LEXICON
    scowl = load_words(DATA / "en_US-scowl-50.txt")
    google = load_words(DATA / "google-10000-english-usa.txt")
    nouns_f = load_words(DATA / "english-nouns.txt")
    adjs_f = load_words(DATA / "english-adjectives.txt")
    bawdy = load_words(DATA / "bawdy-candidates.txt")
    pos, lower_forms = load_pos(DATA / "scowl-pos.tsv")
    vocab = scowl | google | bawdy | set(LEARNED)
    _LEXICON = {
        "scowl": scowl,
        "google": google,
        "nouns_f": nouns_f,
        "adjs_f": adjs_f,
        "bawdy": bawdy,
        "pos": pos,
        "lower": lower_forms,
        "vocab": vocab,
    }
    return _LEXICON


def outside_word(word: str) -> bool:
    return word not in FREQUENT and word not in CLOSED


def build(phrase: str):
    global FREQUENT
    pool = pack("".join(ch for ch in phrase.lower() if "a" <= ch <= "z"))
    lex = lexicon()
    google = lex["google"]
    FREQUENT = google
    vocab = lex["vocab"]
    pos = lex["pos"]
    lower_forms = lex["lower"]
    bawdy = lex["bawdy"]
    known_nouns = (
        lex["nouns_f"] | BAWDY_NOUNS | ANIMATE | BODY | MASS
        | (LEARNED - LEARNED_ADJ) | PERSON_LEARNED
    )

    def ok_surface(w: str) -> bool:
        return (
            w.isascii() and w.isalpha() and w not in EXCLUDED
            and fits(pack(w), pool) and _has_vowel(w)
        )

    def noun_surface(w: str) -> bool:
        if not ok_surface(w) or w in BAD or w in CLOSED:
            return False
        # logorrheic and noetic are adjectives. The other learned
        # adjectives are also nouns.
        if w in LEARNED_ADJ and w not in known_nouns and w not in {
            "profligate", "pathic", "polemic",
        }:
            return False
        if w in known_nouns or w in LEARNED:
            return True
        if verbish(w, vocab) or _stem_blocked(w, pos, vocab, known_nouns):
            return False
        if pos.get(w) not in {"NOUN", "PROPN"}:
            return False
        if w not in lower_forms and w not in google and w not in bawdy:
            return False
        return True

    toks: dict[str, list[Tok]] = defaultdict(list)

    def add(text, kind, **kw):
        if kind in ("det", "pron", "sub", "conj", "prep", "cop"):
            if not (text.isascii() and text.isalpha() and fits(pack(text), pool)):
                return
        elif not ok_surface(text):
            return
        if text in EXCLUDED:
            return
        learned = kw.get("learned", outside_word(text) and kind in {
            "noun", "adj", "name", "vintr", "vtran",
        })
        t = Tok(
            text=text,
            vec=pack(text),
            kind=kind,
            number=kw.get("number", ""),
            mass=kw.get("mass", False),
            animate=kw.get("animate", False),
            learned=learned,
            body=kw.get("body", False),
            person_obj=kw.get("person_obj", False),
            anim_subj=kw.get("anim_subj", False),
            detrule=kw.get("detrule", ""),
        )
        toks[kind].append(t)

    for w, rule in DETS:
        add(w, "det", detrule=rule, learned=False)
    for w in ("he", "she", "it"):
        add(w, "pron", number="sg", animate=True, learned=False)
    add("we", "pron", number="pl", animate=True, learned=False)
    for w in SUBS:
        add(w, "sub", learned=False)
    for w in CONJS:
        add(w, "conj", learned=False)
    for w in PREPS:
        add(w, "prep", learned=False)
    for w, num in (("is", "sg"), ("was", "sg"), ("are", "pl"), ("were", "pl")):
        add(w, "cop", number=num, learned=False)
    for w in NAMES:
        if w in vocab and w not in EXCLUDED:
            add(w, "name", number="sg", animate=True)
    seen_v = set()
    for past, lemma, frame, anim, person in VERBS:
        if past in EXCLUDED or lemma in EXCLUDED:
            continue
        if lemma not in vocab and past not in vocab:
            continue
        if past in seen_v or not ok_surface(past):
            continue
        seen_v.add(past)
        if frame in ("i", "b"):
            add(past, "vintr", anim_subj=anim)
        if frame in ("t", "b"):
            add(past, "vtran", anim_subj=anim, person_obj=person)
    raw_nouns = set()
    for w in vocab:
        if noun_surface(w) and w not in seen_v:
            raw_nouns.add(w)
    for w in list(raw_nouns):
        plural = _plural_of(w)
        if plural and plural in vocab and plural not in EXCLUDED and plural not in seen_v:
            raw_nouns.add(plural)

    def number_of(w: str) -> str:
        if w in FORCE_BOTH:
            return "both"
        if w in FORCE_PL:
            return "pl"
        if w.endswith("ss"):
            return "sg"
        if w.endswith("s") and (
            w[:-1] in raw_nouns
            or (w.endswith("es") and w[:-2] in raw_nouns)
            or (w.endswith("ies") and (w[:-3] + "y") in raw_nouns)
        ):
            return "pl"
        return "sg"

    for w in raw_nouns:
        add(
            w, "noun",
            number=number_of(w),
            mass=w in MASS,
            animate=w in ANIMATE or (w.endswith("s") and w[:-1] in ANIMATE),
            body=w in BODY,
        )
    raw_adj = set()
    for w in vocab:
        if w in BAD or w in EXCLUDED or w in CLOSED or not ok_surface(w):
            continue
        if w in lex["adjs_f"] or w in BAWDY_ADJ or w in LEARNED_ADJ:
            raw_adj.add(w)
        elif (
            pos.get(w) == "ADJ"
            and not verbish(w, vocab)
            and not _stem_blocked(w, pos, vocab, known_nouns)
            and (w in lower_forms or w in google)
        ):
            raw_adj.add(w)
    raw_adj |= PRED_ADJ & seen_v
    for w in raw_adj:
        if w not in EXCLUDED:
            add(w, "adj")
    return pool, toks, bawdy


Frame = namedtuple("Frame", "name slots detnoun subjects objects prepobj")


def frames_for(mode: str) -> list[Frame]:
    F = Frame
    plain = [
        F("name while det noun", ["name", "vintr", "sub", "det", "noun", "vintr"],
          [(3, 4)], [(1, 0), (5, 4)], [], []),
        F("det noun while name", ["det", "noun", "vintr", "sub", "name", "vintr"],
          [(0, 1)], [(2, 1), (5, 4)], [], []),
        F("pron while det noun", ["pron", "vintr", "sub", "det", "noun", "vintr"],
          [(3, 4)], [(1, 0), (5, 4)], [], []),
        F("det noun while pron", ["det", "noun", "vintr", "sub", "pron", "vintr"],
          [(0, 1)], [(2, 1), (5, 4)], [], []),
        F("bare while det noun", ["barepl", "vintr", "sub", "det", "noun", "vintr"],
          [(3, 4)], [(1, 0), (5, 4)], [], []),
        F("name and det noun", ["name", "vintr", "conj", "det", "noun", "vintr"],
          [(3, 4)], [(1, 0), (5, 4)], [], []),
        F("det adj noun vtran det noun",
          ["det", "adj", "noun", "vtran", "det", "noun"],
          [(0, 2), (4, 5)], [(3, 2)], [(3, 5)], []),
        F("det noun vtran det noun",
          ["det", "noun", "vtran", "det", "noun"],
          [(0, 1), (3, 4)], [(2, 1)], [(2, 4)], []),
        F("name vtran det noun", ["name", "vtran", "det", "noun"],
          [(2, 3)], [(1, 0)], [(1, 3)], []),
        F("pron vtran det noun", ["pron", "vtran", "det", "noun"],
          [(2, 3)], [(1, 0)], [(1, 3)], []),
        F("det noun vintr prep det noun",
          ["det", "noun", "vintr", "prep", "det", "noun"],
          [(0, 1), (4, 5)], [(2, 1)], [], [(3, 5)]),
        F("det noun prep det noun cop adj",
          ["det", "noun", "prep", "det", "noun", "cop", "adj"],
          [(0, 1), (3, 4)], [(5, 1)], [], [(2, 4)]),
    ]
    cameo = [
        F("name vtran det learned prep noun",
          ["name", "vtran", "det", "lnoun", "prep", "noun"],
          [(2, 3)], [(1, 0)], [(1, 3)], [(4, 5)]),
        F("pron vtran det learned prep noun",
          ["pron", "vtran", "det", "lnoun", "prep", "noun"],
          [(2, 3)], [(1, 0)], [(1, 3)], [(4, 5)]),
        F("name vtran det noun prep learned",
          ["name", "vtran", "det", "noun", "prep", "lnoun"],
          [(2, 3)], [(1, 0)], [(1, 3)], [(4, 5)]),
        F("pron vtran det noun prep learned",
          ["pron", "vtran", "det", "noun", "prep", "lnoun"],
          [(2, 3)], [(1, 0)], [(1, 3)], [(4, 5)]),
        F("name while det learned", ["name", "vintr", "sub", "det", "lnoun", "vintr"],
          [(3, 4)], [(1, 0), (5, 4)], [], []),
        F("det learned while name", ["det", "lnoun", "vintr", "sub", "name", "vintr"],
          [(0, 1)], [(2, 1), (5, 4)], [], []),
        F("learned while det noun", ["lnoun", "vintr", "sub", "det", "noun", "vintr"],
          [(3, 4)], [(1, 0), (5, 4)], [], []),
        F("pron while det learned", ["pron", "vintr", "sub", "det", "lnoun", "vintr"],
          [(3, 4)], [(1, 0), (5, 4)], [], []),
        F("det learned while pron", ["det", "lnoun", "vintr", "sub", "pron", "vintr"],
          [(0, 1)], [(2, 1), (5, 4)], [], []),
        F("name and det learned", ["name", "vintr", "conj", "det", "lnoun", "vintr"],
          [(3, 4)], [(1, 0), (5, 4)], [], []),
        F("det learned and name", ["det", "lnoun", "vintr", "conj", "name", "vintr"],
          [(0, 1)], [(2, 1), (5, 4)], [], []),
        F("det ladj noun vtran det noun",
          ["det", "ladj", "noun", "vtran", "det", "noun"],
          [(0, 2), (4, 5)], [(3, 2)], [(3, 5)], []),
        F("det adj noun vtran det learned",
          ["det", "adj", "noun", "vtran", "det", "lnoun"],
          [(0, 2), (4, 5)], [(3, 2)], [(3, 5)], []),
        F("det learned vtran det noun",
          ["det", "lnoun", "vtran", "det", "noun"],
          [(0, 1), (3, 4)], [(2, 1)], [(2, 4)], []),
        F("name vtran det learned", ["name", "vtran", "det", "lnoun"],
          [(2, 3)], [(1, 0)], [(1, 3)], []),
        F("det learned vintr prep det noun",
          ["det", "lnoun", "vintr", "prep", "det", "noun"],
          [(0, 1), (4, 5)], [(2, 1)], [], [(3, 5)]),
        F("det noun vintr prep det learned",
          ["det", "noun", "vintr", "prep", "det", "lnoun"],
          [(0, 1), (4, 5)], [(2, 1)], [], [(3, 5)]),
        F("learned cop adj prep det noun",
          ["lnoun", "cop", "adj", "prep", "det", "noun"],
          [(4, 5)], [(1, 0)], [], [(3, 5)]),
        F("det learned prep det noun cop adj",
          ["det", "lnoun", "prep", "det", "noun", "cop", "adj"],
          [(0, 1), (3, 4)], [(5, 1)], [], [(2, 4)]),
        F("det noun prep det learned cop adj",
          ["det", "noun", "prep", "det", "lnoun", "cop", "adj"],
          [(0, 1), (3, 4)], [(5, 1)], [], [(2, 4)]),
        F("det ladj noun vintr sub name vintr",
          ["det", "ladj", "noun", "vintr", "sub", "name", "vintr"],
          [(0, 2)], [(3, 2), (6, 5)], [], []),
        F("name vintr sub det ladj noun vintr",
          ["name", "vintr", "sub", "det", "ladj", "noun", "vintr"],
          [(3, 5)], [(1, 0), (6, 5)], [], []),
    ]
    # No frame whose job is to stack two words from outside the frequent core.
    # A line may still contain more than one when a normal frame happens to.
    bare = [
        F("pron vtran bare prep bare",
          ["pron", "vtran", "bare", "prep", "bare"],
          [], [(1, 0)], [(1, 2)], [(3, 4)]),
        F("name vtran bare prep bare",
          ["name", "vtran", "bare", "prep", "bare"],
          [], [(1, 0)], [(1, 2)], [(3, 4)]),
        F("pron vintr prep bare",
          ["pron", "vintr", "prep", "bare"],
          [], [(1, 0)], [], [(2, 3)]),
        F("name vintr prep bare",
          ["name", "vintr", "prep", "bare"],
          [], [(1, 0)], [], [(2, 3)]),
    ]
    seen = set()
    out = []
    for fr in plain + cameo + bare:
        slots = tuple(
            "noun" if slot == "lnoun" else "adj" if slot == "ladj" else slot
            for slot in fr.slots
        )
        if slots in seen:
            continue
        seen.add(slots)
        out.append(F(fr.name, list(slots), fr.detnoun, fr.subjects, fr.objects, fr.prepobj))
    return out


def slot_list(toks, slot: str, doubled: list[str], mode: str) -> list[Tok]:
    if slot == "name":
        return list(toks["name"])
    if slot == "barepl":
        return [t for t in toks["noun"] if t.animate and t.number in ("pl", "both")]
    if slot == "bare":
        return [t for t in toks["noun"] if t.mass or t.number in ("pl", "both")]
    if slot in ("noun", "lnoun"):
        return list(toks["noun"])
    if slot in ("adj", "ladj"):
        return list(toks["adj"])
    if slot == "pron":
        return list(toks["pron"])
    if slot in ("vintr", "vtran", "det", "sub", "conj", "prep", "cop"):
        return list(toks[slot])
    raise KeyError(slot)


def det_noun_ok(det: Tok, noun: Tok) -> bool:
    rule, num = det.detrule, noun.number
    if rule == "any":
        return True
    if rule in ("sg", "sg_consonant", "sg_vowel"):
        return num in ("sg", "both")
    if rule == "pl":
        return num in ("pl", "both")
    if rule == "pl_or_mass":
        return num in ("pl", "both") or noun.mass
    return True


def article_ok(det: Tok, nxt: Tok) -> bool:
    if det.detrule == "sg_consonant":
        return nxt.text[0] not in "aeiou"
    if det.detrule == "sg_vowel":
        return nxt.text[0] in "aeiou"
    return True


def np_number(words, frame, noun_i) -> str:
    noun = words[noun_i]
    det = None
    for d, n in frame.detnoun:
        if n == noun_i:
            det = words[d]
            break
    if det is None:
        return noun.number
    if det.detrule in ("sg", "sg_consonant", "sg_vowel"):
        return "sg"
    if det.detrule == "pl":
        return "pl"
    return noun.number


def cop_ok(cop: Tok, subj_number: str) -> bool:
    if subj_number == "both":
        return True
    if subj_number == "pl":
        return cop.number == "pl"
    return cop.number == "sg"


def subj_ok(verb: Tok, subj: Tok, subj_number: str) -> bool:
    if verb.kind == "cop":
        return cop_ok(verb, subj_number)
    if verb.anim_subj and subj.kind not in ("name", "pron") and not subj.animate:
        return False
    return True


def validate(frame: Frame, words: list[Tok]) -> bool:
    if len({w.text for w in words}) != len(words):
        return False
    if any(w.text in EXCLUDED for w in words):
        return False
    for i, slot in enumerate(frame.slots):
        if slot == "bare":
            word = words[i]
            if not word.mass and word.number not in ("pl", "both"):
                return False
    for d, n in frame.detnoun:
        if not det_noun_ok(words[d], words[n]):
            return False
        if not article_ok(words[d], words[d + 1]):
            return False
    for v, s in frame.subjects:
        if not subj_ok(words[v], words[s], np_number(words, frame, s)):
            return False
    for v, o in frame.objects:
        verb, obj = words[v], words[o]
        if verb.person_obj and not (obj.animate or obj.body):
            return False
    for p, o in frame.prepobj:
        if words[p].text in ("among", "amid") and words[o].number not in ("pl", "both"):
            return False
    return True


def _phrase_key(phrase: str) -> int:
    return pack("".join(ch for ch in phrase.lower() if "a" <= ch <= "z"))


def _singleton_bits(phrase: str) -> list[int]:
    """Letter indexes the phrase uses once.

    The bit test below is a search shape. More than 12 once-only letters
    skips it. That is not a limit on the word list.
    """
    counts = [0] * 26
    for ch in phrase.lower():
        if "a" <= ch <= "z":
            counts[ord(ch) - 97] += 1
    singles = [i for i, n in enumerate(counts) if n == 1]
    if len(singles) > 12:
        return []
    return singles


def _letter_mask(vec: int, singles: list[int]) -> int:
    mask = 0
    for bit, letter in enumerate(singles):
        if (vec >> (letter * 4)) & 15:
            mask |= 1 << bit
    return mask


def _cover(frame: Frame, packed, phrase: str, mode: str) -> list[tuple]:
    """Exact covers. `packed[i]` is the token list for frame slot i.

    Short slots are indexed by the letters they consume. At most two long
    slots are streamed. While more than two slots are long, the smallest
    is moved into the index if the index stays under 8_000_000 combinations.
    That product is a search shape. It does not drop words.
    """
    slots = frame.slots
    heavy = [i for i, rows in enumerate(packed) if len(rows) > 80]
    light = [i for i, rows in enumerate(packed) if i not in heavy]

    def light_product(idxs) -> int:
        product = 1
        for idx in idxs:
            product *= max(1, len(packed[idx]))
        return product

    while len(heavy) > 2:
        move = min(heavy, key=lambda i: len(packed[i]))
        if light_product(light + [move]) > 8_000_000:
            break
        heavy.remove(move)
        light.append(move)
    light.sort()
    pool_key = _phrase_key(phrase)
    singles = _singleton_bits(phrase)
    rows = []
    for slot_rows in packed:
        tagged = []
        for tok in slot_rows:
            tagged.append((tok, tok.vec, _letter_mask(tok.vec, singles)))
        rows.append(tagged)
    index = defaultdict(list)

    def index_light(i, consumed, chosen):
        if i == len(light):
            index[consumed].append(tuple(chosen))
            return
        used = {tok.text for tok in chosen}
        room = pool_key - consumed
        for tok, vec, _mask in rows[light[i]]:
            if tok.text in used or not fits(vec, room):
                continue
            chosen.append(tok)
            index_light(i + 1, consumed + vec, chosen)
            chosen.pop()

    if light:
        index_light(0, 0, [])
    else:
        index[0].append(())
    if not index:
        return []
    hits = []
    seen = set()
    nslots = len(slots)

    def emit(heavy_toks, heavy_key):
        bucket = index.get(pool_key - heavy_key)
        if not bucket:
            return
        heavy_texts = {tok.text for tok in heavy_toks}
        for light_toks in bucket:
            if any(tok.text in heavy_texts for tok in light_toks):
                continue
            words = [None] * nslots
            for idx, tok in zip(light, light_toks):
                words[idx] = tok
            for idx, tok in zip(heavy, heavy_toks):
                words[idx] = tok
            texts = tuple(tok.text for tok in words)
            if texts in seen or not validate(frame, words):
                continue
            if not diction_ok(frame, words, mode):
                continue
            if not mode_ok(texts, mode):
                continue
            if not exact_letters(phrase, " ".join(texts)):
                continue
            seen.add(texts)
            hits.append(tuple(words))

    if len(heavy) == 2:
        h0, h1 = heavy
        for tok0, vec0, mask0 in rows[h0]:
            if not fits(vec0, pool_key):
                continue
            rem0 = pool_key - vec0
            text0 = tok0.text
            for tok1, vec1, mask1 in rows[h1]:
                if mask1 & mask0 or tok1.text == text0 or not fits(vec1, rem0):
                    continue
                emit((tok0, tok1), vec0 + vec1)
        return hits

    def stream(i, consumed, chosen):
        if i == len(heavy):
            emit(chosen, consumed)
            return
        used = {tok.text for tok in chosen}
        room = pool_key - consumed
        taken = 0
        for tok in chosen:
            taken |= _letter_mask(tok.vec, singles)
        for tok, vec, mask in rows[heavy[i]]:
            if tok.text in used or mask & taken or not fits(vec, room):
                continue
            chosen.append(tok)
            stream(i + 1, consumed + vec, chosen)
            chosen.pop()

    if heavy:
        stream(0, 0, [])
    else:
        emit((), 0)
    return hits


def search_frame(frame: Frame, lists, pool, phrase: str, mode: str) -> list[tuple]:
    """Exact covers of one frame.

    Cameo tries each slot once as the single word from outside the frequent
    core, and fills every other slot from the core. The frame list is what
    keeps the search finite. There is no word cap.
    """
    packed = []
    for slot in frame.slots:
        slot_rows = lists[slot]
        if not slot_rows:
            return []
        packed.append(slot_rows)
    if mode != "cameo":
        return _cover(frame, packed, phrase, mode)
    found = {}
    for i, slot_rows in enumerate(packed):
        outside = [tok for tok in slot_rows if tok.learned]
        if not outside:
            continue
        rows = []
        usable = True
        for j, candidates in enumerate(packed):
            if j == i:
                rows.append(outside)
                continue
            core = [tok for tok in candidates if not tok.learned]
            if not core:
                usable = False
                break
            rows.append(core)
        if not usable:
            continue
        for words in _cover(frame, rows, phrase, "cameo"):
            texts = tuple(word.text for word in words)
            if texts not in found and mode_ok(texts, "cameo"):
                found[texts] = words
    return list(found.values())


# Narrow comic bonus for plain ties. The whole bawdy file is not a joke list:
# it also contains free, gene, and professor.
JOKE = {
    "peed", "pissed", "piss", "farted", "pooped", "shit", "moaned", "screwed",
    "groped", "whipped", "teased", "flashed", "stripped", "whore", "whores",
    "penis", "porn", "porno", "milf", "milfs", "nipple", "nipples", "orgasm",
    "erection", "panties", "pimp", "pimps", "thong", "thongs", "lewd", "erotic",
    "sperm", "semen", "clit", "tramp", "flasher", "flashers", "escort", "escorts",
    "hardcore", "topless", "laid", "shaft",
}

# Cameo lines that use these prepositions were not sentences a person would say.
BAD_PREP = {
    "along", "amid", "despite", "past", "toward", "towards",
    "upon", "per", "than", "since",
}
# Bare count nouns after these read as leftovers ("for place"). of/from may be bare.
BARE_COUNT_PREP = {"for", "on", "in", "at"}
GOOD_VERBS = {
    "showed", "saw", "read", "heard", "left", "opened",
    "made", "held", "led", "met", "feared",
}
GOOD_SUBJ = {"gene", "lee", "she", "he", "we"}
GOOD_PREP = {"of", "from"}


def diction_ok(frame: Frame, words, mode: str) -> bool:
    if mode == "plain":
        return True
    for w in words:
        if w.kind == "prep" and w.text in BAD_PREP:
            return False
    for p, o in frame.prepobj:
        prep = words[p].text
        obj = words[o]
        has_det = any(n == o for _, n in frame.detnoun)
        if has_det or prep not in BARE_COUNT_PREP:
            continue
        if obj.number == "sg" and not obj.mass:
            return False
    return True


def score_of(frame: Frame, words, phrase_spaces: int, mode: str) -> int:
    texts = tuple(w.text for w in words)
    s = 1000 if len(words) - 1 == phrase_spaces else 0
    if mode == "plain":
        s += GOOD.get(texts, 0)
        if any(t in JOKE for t in texts):
            s += 50
        if "while" in texts:
            s += 25
        return s
    if any(w.learned and i > 0 and words[i - 1].kind == "det" for i, w in enumerate(words)):
        s += 200
    if any(w.kind == "prep" and w.text in GOOD_PREP for w in words):
        s += 50
    if any(w.text in GOOD_VERBS and w.kind in ("vtran", "vintr") for w in words):
        s += 40
    for _, subj_i in frame.subjects:
        if words[subj_i].text in GOOD_SUBJ:
            s += 10
            break
    if any(w.kind == "det" and w.text == "the" for w in words):
        s += 30
    return s


def mode_ok(texts, mode: str, pairs: list[str] | None = None) -> bool:
    outside = sum(1 for t in texts if outside_word(t))
    if mode == "plain":
        return True
    if mode == "cameo":
        return outside == 1
    return outside >= 1


def pair_letters(phrase: str) -> list[str]:
    """Letters the phrase uses exactly twice. Abundant letters are not pairs."""
    pool = letters(phrase)
    return [ch for ch in AZ if pool[ch] == 2]


def longer_first(rows: list) -> list:
    return sorted(rows, key=lambda t: (-len(t.text), t.text))


def render(texts, names) -> str:
    out = []
    for i, w in enumerate(texts):
        if w in names or i == 0:
            out.append(w[:1].upper() + w[1:])
        else:
            out.append(w)
    return " ".join(out)


def spine_line(texts, pairs: list[str]):
    learned = [t for t in texts if t in LEARNED]
    if learned:
        word = max(learned, key=lambda w: (len(w), w))
    else:
        content = [t for t in texts if t not in CLOSED]
        word = max(content, key=lambda w: (len(w), w))
    spent = spends(word, pairs)
    shown = " ".join(spent) if spent else "none"
    return word, shown


def ranked(phrase: str, mode: str) -> list[tuple[int, tuple]]:
    """Every accepted sentence for this mode, best score first."""
    pool, toks, _bawdy = build(phrase)
    pairs = pair_letters(phrase)
    frames = frames_for(mode)
    needed = set()
    for fr in frames:
        needed.update(fr.slots)
    lists = {
        slot: longer_first(slot_list(toks, slot, pairs, mode))
        for slot in needed
    }
    phrase_spaces = phrase.count(" ")
    score_mode = "cameo" if mode == "uncommon" else mode
    best = {}
    for fr in frames:
        for words in search_frame(fr, lists, pool, phrase, mode):
            texts = tuple(w.text for w in words)
            if not mode_ok(texts, mode, pairs):
                continue
            sc = score_of(fr, words, phrase_spaces, score_mode)
            prev = best.get(texts)
            if prev is None or sc > prev:
                best[texts] = sc
    return sorted(best.items(), key=lambda item: (-item[1], item[0]))


def listed(phrase: str, mode: str) -> list[tuple]:
    """Every sentence this diction accepts, best first."""
    hits = ranked(phrase, mode)
    pairs = pair_letters(phrase)
    if mode == "cameo":
        hits = [(texts, sc) for texts, sc in hits if mode_ok(texts, "cameo", pairs)]
    elif mode == "uncommon":
        hits = [(texts, sc) for texts, sc in hits if mode_ok(texts, "uncommon", pairs)]
    _pool, toks, _bawdy = build(phrase)
    names = {t.text for t in toks["name"]}
    phrase_spaces = phrase.count(" ")
    out = []
    for texts, _sc in hits:
        sentence = render(texts, names)
        if not exact_letters(phrase, sentence):
            continue
        word, shown = spine_line(texts, pairs)
        out.append((sentence, len(texts) - 1, word, shown, phrase_spaces))
    return out


def cmd_say(phrase: str, mode: str, count: int | None = None) -> int:
    rows = listed(phrase, mode)
    if count is not None:
        rows = rows[:count]
    if not rows:
        print("no sentence", file=sys.stderr)
        return 1
    # Diction once. The space count is printed above the sentences that share
    # it, and again only when a later sentence uses another count.
    print(f"diction {mode}")
    previous = None
    for sentence, spaces, _word, _shown, phrase_spaces in rows:
        if spaces != previous:
            if previous is not None:
                print()
            print(f"spaces {spaces}")
            if spaces != phrase_spaces:
                print(f"phrase spaces {phrase_spaces}")
            print()
            previous = spaces
        print(sentence)
    return 0
