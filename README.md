# licencesort

Software comes with legal small print, and an unusual licence is hard to place. licencesort reads one, says what kind it seems to be, and shows the sentences that led there.

**This is a first sorting, not legal advice.**

![Made-up licences with the telling lines marked, each with a tag that says open use, share back or limits on use](demo/screenshot.png)

## Quick start

```sh
uv sync
uv run licencesort demo                          # made-up licences, writes demo/index.html
uv run licencesort sort examples/lantern.txt
```

```
LIMITS ON USE: what you may do is limited, for example no business use, no changes, no passing on, or a payment
kind: non-commercial 62%, commercial 22%, free with limits on use 6%
```

## How it works

1. The text is cut into words, word pairs and sentences.
2. 31 patterns look for things such as "no reverse engineering" or "changed versions must carry the same licence".
3. Weights for 4,000 words and word pairs, plus the patterns, give each of ten kinds a chance. They were fitted on 1,881 licences.
4. The sentences that push most toward the answer are shown.
5. It compares runs of five words with 2,501 known licences. If about 80% are shared, it uses that licence's kind.

No language model runs. It is plain Python with no packages.

The kinds come from [ScanCode LicenseDB](https://scancode-licensedb.aboutcode.org/): permissive and public domain (**open use**); copyleft and limited copyleft (**share back**); non-commercial, commercial, proprietary free, source-available and free with limits (**limits on use**); contributor and patent agreements (**other**).

## Results

620 licences from 313 families were set aside before any design, and scored once with the finished weights. A family is every licence from one owner, plus near copies from anyone.

| | Broad answer right (4) | Exact kind right (10) |
|---|---|---|
| Always the most common answer | 55.3% | 29.8% |
| Copy the most similar licence | 73.9% | 46.0% |
| **licencesort** | **81.1%** | **62.7%** |
| **licencesort, when it is sure** | **94.8%** | |

- It is sure about 56.0% of the licences. The rest get "not sure".
- The right kind is in its top two 79.0% of the time.
- The likely range of the lead over the most similar licence, drawing whole families, is 3.5 to 13.2 points on the broad answer and 6.8 to 23.7 on the exact kind.
- While choosing this dataset, a quick trial with another method and another split touched all the licences, including these.
- After scoring I changed only which reason labels are shown. The scores came out the same.

## Limits

- **The mistake to watch for:** it called 224 licences open, and 42 of them had limits on use. Among the 61 open ones it was sure about, this happened 6 times. One short line can forbid business use, so always read the text.
- It almost never names two kinds correctly: source-available (1 of 28) and free with limits on use (1 of 19). The broad answer is the one to use.
- The right answers are the ScanCode maintainers' categories. Some are a matter of judgment.
- For well-known licences, use [ScanCode](https://github.com/aboutcode-org/scancode-toolkit) itself. It is built to recognise them.
- English only, and at least 20 words.

## Data

ScanCode LicenseDB, copyright nexB Inc. and others, CC BY 4.0. No licence text from it is in this repo, apart from the MIT licence in one test. The word weights, and the list of licence names, kinds and number marks, are made from it. See [DATA_LICENSES.md](DATA_LICENSES.md). To repeat the measurements: `uv run python scripts/fetch.py`, `scripts/fit.py`, `scripts/final.py`.

MIT licence for the code.
