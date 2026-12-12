#!/usr/bin/env python3
"""Check exact anagrams and which slang words fit a phrase.

The phrase's letters are a multiset. A sentence is exact when it uses each
of those letters once, uses only letters and spaces, and adds no other
character. Spaces may be retied into words. Pass --spaces to also require
the same space count as the phrase.

Letter vectors count a-z. A vector of only the letters that happen to
appear in the phrase will accept words that also contain y, k, u, x, and
the rest. That bug produced false covers such as "employee".

Examples:
  python3 anagram_check.py inventory "Open weight models are free speech"
  python3 anagram_check.py check "Open weight models are free speech" \\
      --sentence "Gene peed while the professor came" --spaces
  python3 anagram_check.py slang "Open weight models are free speech"
  python3 anagram_check.py say "Open weight models are free speech"
  python3 anagram_check.py say "Open weight models are free speech" --diction plain
  python3 anagram_check.py say "Open weight models are free speech" --count 1
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SLANG = DATA / "bawdy-candidates.txt"
AZ = "abcdefghijklmnopqrstuvwxyz"


def program_version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def letters(text: str) -> Counter:
    return Counter(ch.lower() for ch in text if ch.isalpha())


def other_chars(text: str) -> list[str]:
    found = []
    for ch in text:
        if ch.isalpha() or ch == " ":
            continue
        if ch not in found:
            found.append(ch)
    return found


def exact_letters(phrase: str, sentence: str) -> bool:
    """True when `sentence` is an exact letter anagram of `phrase`.

    Same test as `check`, without the optional space-count rule: the a-z
    multiset matches, and the sentence contains nothing but letters and spaces.
    """
    pool = letters(phrase)
    got = letters(sentence)
    if other_chars(sentence):
        return False
    return not (pool - got) and not (got - pool)


def missing_and_extra(word: str, pool: Counter) -> tuple[Counter, Counter]:
    got = letters(word)
    return pool - got, got - pool


def load_slang(path: Path) -> list[str]:
    words = []
    seen = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip().lower()
        if not line or line in seen:
            continue
        if not line.isalpha():
            continue
        seen.add(line)
        words.append(line)
    return words


def cmd_inventory(phrase: str) -> int:
    pool = letters(phrase)
    print(f"letters {sum(pool.values())}")
    print(f"spaces {phrase.count(' ')}")
    print(f"other {other_chars(phrase) or '-'}")
    for ch in AZ:
        if pool[ch]:
            print(f"  {ch} {pool[ch]}")
    absent = "".join(ch for ch in AZ if pool[ch] == 0)
    print(f"absent {absent}")
    return 0


def cmd_check(phrase: str, sentence: str, same_spaces: bool) -> int:
    pool = letters(phrase)
    got = letters(sentence)
    extra_chars = other_chars(sentence)
    missing = pool - got
    extra = got - pool
    spaces_phrase = phrase.count(" ")
    spaces_sentence = sentence.count(" ")
    ok = exact_letters(phrase, sentence)
    if same_spaces:
        ok = ok and spaces_phrase == spaces_sentence
    print("exact" if ok else "not exact")
    print(f"letters phrase {sum(pool.values())} sentence {sum(got.values())}")
    print(f"spaces phrase {spaces_phrase} sentence {spaces_sentence}")
    if extra_chars:
        print("added characters: " + " ".join(repr(ch) for ch in extra_chars))
    if missing:
        print("missing " + " ".join(f"{ch}:{n}" for ch, n in sorted(missing.items())))
    if extra:
        print("extra " + " ".join(f"{ch}:{n}" for ch, n in sorted(extra.items())))
    return 0 if ok else 1


def cmd_slang(phrase: str, path: Path) -> int:
    pool = letters(phrase)
    fit = []
    miss = []
    for word in load_slang(path):
        missing, extra = missing_and_extra(word, pool)
        if not extra:
            fit.append(word)
        else:
            why = ",".join(f"{ch}+{n}" for ch, n in sorted(extra.items()))
            miss.append(f"{word} ({why})")
    print(f"fit {len(fit)}")
    print(" ".join(fit))
    print(f"miss {len(miss)}")
    for line in miss:
        print(line)
    return 0


def main(argv: list[str]) -> int:
    if argv == ["--version"]:
        print(f"Mondogram {program_version()}")
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    inv = sub.add_parser("inventory", help="count letters and spaces")
    inv.add_argument("phrase")

    chk = sub.add_parser("check", help="test one sentence against a phrase")
    chk.add_argument("phrase")
    chk.add_argument("--sentence", required=True)
    chk.add_argument(
        "--spaces",
        action="store_true",
        help="also require the same number of spaces as the phrase",
    )

    sl = sub.add_parser("slang", help="which candidate slang words fit")
    sl.add_argument("phrase")
    sl.add_argument("--list", type=Path, default=SLANG)

    say = sub.add_parser("say", help="generate finite sentences")
    say.add_argument("phrase")
    say.add_argument(
        "--diction",
        choices=("plain", "uncommon", "cameo"),
        default="cameo",
        help="plain, uncommon, or cameo (default: cameo)",
    )
    say.add_argument(
        "--count",
        type=int,
        default=None,
        help="how many sentences to print, best first. Omit to print every sentence",
    )

    args = parser.parse_args(argv)
    if args.cmd == "inventory":
        return cmd_inventory(args.phrase)
    if args.cmd == "check":
        return cmd_check(args.phrase, args.sentence, args.spaces)
    if args.cmd == "say":
        if args.count is not None and args.count < 1:
            print("count must be at least 1", file=sys.stderr)
            return 1
        from anagram_say import cmd_say
        return cmd_say(args.phrase, args.diction, args.count)
    return cmd_slang(args.phrase, args.list)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
