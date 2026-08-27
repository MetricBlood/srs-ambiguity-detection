# SRS Ambiguity Detection

Comparing a rule-based and an NLP-based approach to detecting ambiguity in Software Requirements Specification (SRS) documents.

Final Year Project, Bachelor of Computer Science (Honours) (Software Engineering), Multimedia University.

## The problem

Ambiguous requirements are a well-documented cause of software project failure. A requirement that says the system should be *fast*, *user-friendly* or *secure* cannot be tested, and two engineers will read it two different ways. Finding those statements by hand is slow and depends on who is reading.

This project asks a narrow, answerable version of that question: **how well do a simple rule-based detector and a dependency-parsing NLP detector each do at flagging ambiguous requirement statements, and where does each one fail?**

The goal was to evaluate, not to ship a tool.

## Approach

Two detectors, run over the same inputs and scored against the same ground truth.

**Rule-based** (`rule_based_detector.py`)
Matches each sentence against a list of vague terms commonly flagged in requirements engineering: *fast, efficient, secure, easy, user-friendly, as soon as possible, adequate, sufficient, robust, flexible, optimize, minimal, high performance* and similar. Reads `.docx` files, splits them into sentences, and writes every sentence to Excel alongside whichever vague terms were found, plus per-file timing.

**NLP-based** (`nlp_passive_detector.py`)
Uses spaCy's dependency parse to flag passive constructions, on the basis that passive voice in a requirement often hides who is responsible for an action ("the data shall be validated" — by what?). A sentence is flagged when any token carries the `auxpass` dependency label. Same `.docx` input, same Excel output shape, same per-file timing.

## Evaluation

- **Dataset:** 200 requirement statements drawn from real-world SRS documents
- **Ground truth:** every statement manually annotated for ambiguity during the first half of the project
- **Metrics:** precision, recall, F1, accuracy, and runtime per document

| Approach | Precision | Recall | F1 | Accuracy | Runtime |
|---|---|---|---|---|---|
| Rule-based | 73.7% | 48.9% | 58.7% | 68.5% | under 1s per document |
| NLP-based (spaCy) | 78.3% | 19.6% | 31.3% | 60.5% | 2 to 4s per document |

## What the results say

The two methods fail in opposite directions, which was the useful finding.

The **rule-based** detector catches roughly half of the ambiguous statements and is fast, but it fires often enough on non-ambiguous text that a quarter of its hits are wrong. It only knows the words on its list, so an ambiguity phrased in words nobody anticipated goes straight past it.

The **NLP** detector is more precise when it does fire, but its recall is poor — 19.6% — and the reason is a scoping decision rather than a modelling failure: it looks for **passive voice only**. Passive voice is one kind of ambiguity among many. Vague adjectives, missing constraints, contradictory statements and undefined pronouns are all invisible to it.

Neither is a replacement for review. Run together they cover more than either alone, which is the argument for a hybrid approach.

## Known limitations

Stated plainly, because they shape the numbers above.

1. **The rule-based matcher uses substring matching, not word matching.** `"support" in sentence.lower()` also matches *supported*, *supporting* and *unsupported*; *fast* matches *breakfast*. This inflates false positives and is very likely a real contributor to the 73.7% precision. Switching to word-boundary regex would raise precision, probably at some cost to recall.
2. **The NLP detector only detects passive voice.** This is the direct cause of the 19.6% recall and the clearest place to extend the work.
3. **The two scripts duplicate their sentence-splitting logic** rather than sharing it, and the splitter is a regex on `.!?` which will mis-split on abbreviations and decimals.
4. **spaCy is called once per sentence** rather than through `nlp.pipe()`, which is why the NLP runtime is several times the rule-based runtime. Batching would narrow that gap considerably.
5. **The evaluation set is small** at 200 statements and annotated by one person, so the ground truth carries one reader's judgement.

The code here is the version that produced the results above, left unchanged rather than tidied after the fact.

## Running it

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Put your `.docx` requirement documents in a folder named `SRS Docs` next to the script, then:

```bash

python rule_based_detector.py     # writes ambiguity_results.xlsx
python nlp_passive_detector.py    # writes nlp_ambiguity_report.xlsx
```

Both scripts expect to be run from the directory containing `SRS Docs`.

The documents used in the study are not included in this repository.

## Built with

Python, spaCy, pandas, python-docx, XlsxWriter
