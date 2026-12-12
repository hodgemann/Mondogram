# Changelog

All notable changes to Mondogram are recorded here. Versions follow [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-12

First public release.

- `inventory` counts the letters and spaces in a phrase.
- `check` tests one sentence against a phrase. The letters must match, and the sentence may contain only letters and spaces. `--spaces` also requires the same space count.
- `say` writes grammatical sentences that use exactly those letters. `--diction` is `plain`, `uncommon`, or `cameo` (the default). `--count` prints that many, best first. Omit `--count` to print every sentence the search accepts.
- `slang` reports which words in `data/bawdy-candidates.txt` fit the phrase.
- `--version` prints the version.

The programs are Apache-2.0. The word lists keep their own notices. See the README.

[1.0.0]: https://github.com/hodgemann/Mondogram/releases/tag/v1.0.0
