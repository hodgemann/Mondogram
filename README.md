# Mondogram 1.0.0

Writes grammatical sentences using exactly the letters in a phrase. Checks a finished sentence against that phrase.

A sentence is exact when its letters match the phrase and the text contains nothing but letters and spaces. Spaces may be retied into different words. `--spaces` also requires the same space count as the phrase.

Python 3 and the standard library. From the checkout:

```bash
python3 anagram_check.py --version
python3 anagram_check.py inventory "Open weight models are free speech"
python3 anagram_check.py check "Open weight models are free speech" \
  --sentence "Gene peed while the professor came" --spaces
python3 anagram_check.py slang "Open weight models are free speech"
python3 anagram_check.py say "Open weight models are free speech"
```

## Diction

`say` writes every finite sentence for the diction, best first, and stops when the search has no more. `--count` sets how many to print. `--diction` is `plain`, `uncommon`, or `cameo`. Cameo is the default when the flag is omitted.

The vocabulary is SCOWL, `data/bawdy-candidates.txt`, the closed class, and a short list of learned spellings in `anagram_say.py`. The Google 10k list is the frequent core. A word outside it is one that is not in that list and not a closed-class word.

- `plain` uses the whole vocabulary.
- `uncommon` uses at least one word from outside the frequent core. A rarer word is not a penalty, and a line is not filled with rare words just to spend letters.
- `cameo` uses exactly one word from outside the frequent core. Every other word is legal in `plain`.

```bash
python3 anagram_check.py say "Open weight models are free speech" --diction plain
python3 anagram_check.py say "Open weight models are free speech" --diction uncommon
python3 anagram_check.py say "Open weight models are free speech" --diction cameo
```

The cameo command is the same run as `say` with no `--diction`. `--count 1` prints only the first sentence.

The report prints the diction once, then the space count, then the sentences. A later sentence with another space count gets that count above it. The report does not print which letters a word spent.

The generator tries a fixed set of finite-clause frames and finishes the set. Longer words are tried first inside a frame. Every word that fits the frame is kept, including a seven-word line. A sentence has a finite verb and agreement, and it adds no punctuation, apostrophe, or digit. The same surface form is not repeated. These words stay out of every mode: incest, rape, raped, rapes, shemale, shemales, pedant, pedantic. A printed line has already passed the same letter test as `check`. Five spaces are preferred when a grammatical line of that length exists. For the example phrase, plain ranks "Gene peed while the professor came" ahead of the other grammatical orders of those words.

Two bounds make the command return. The frame list is finite. Verbs are the hand past-tense list in `anagram_say.py`: the word list does not mark transitivity, an animate subject, or a person or body object. A verb is kept when its past form or its lemma is in the vocabulary. There is no word cap, no frequency cutoff, and no length cutoff. SCOWL's own level numbers are not a filter.

The search folds a long slot into an index while that index stays under 8,000,000 combinations, and it skips a once-only-letter bit test when a phrase has more than 12 such letters. Those two figures choose a search shape. They do not drop words.

## Slang

`slang` reads `data/bawdy-candidates.txt` and prints which words fit the phrase. Words that need a letter the phrase does not have are misses. Edit that file to test more words. It does not invent a sentence.

## Data

- `data/en_US-scowl-50.txt` — SCOWL 2020.12.07 by Kevin Atkinson, 71,104 case-folded a–z spellings. Copyright and the permission notice are in `data/SCOWL-COPYRIGHT.txt`.
- `data/scowl-pos.tsv` — one part-of-speech tag per spelling, tagged with spaCy `en_core_web_sm`. The model is not included. A tag alone does not decide the slot. The verb paradigm and the closed class still apply.
- `data/google-10000-english-usa.txt` — the frequent core, from the US list in [first20hours/google-10000-english](https://github.com/first20hours/google-10000-english). Josh Kaufman's notice is in `data/GOOGLE-10K-NOTICE.txt`. The Apache license does not cover this file.
- `data/english-nouns.txt` and `data/english-adjectives.txt` — the lists in [hugsy/stuff](https://github.com/hugsy/stuff) `random-word/`. The MIT notice is in `data/NOUNS-ADJECTIVES-NOTICE.txt`.
- `data/bawdy-candidates.txt` — the slang inventory for `slang`.

## License

The programs are Copyright 2026 Hodge Mann, under the Apache License 2.0. See `LICENSE`.

Each word list keeps the notice named above.
