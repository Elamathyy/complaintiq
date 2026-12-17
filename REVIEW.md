# ComplaintIQ interview guide

## What caused the gaps?

The first pipeline read only 15 out of 67 files. Files in this mirror span unequal date ranges. Some cover weeks and others span years. Whole months could disappear before sampling. Plotting only the observed months made the gaps harder to see.

The rebuild checks 67 files, skipping four by date metadata, and limits the calendar to January 2024 through December 2025 to compare two complete calendar years. Every normalized narrative gets a stable 128-bit hash. Keeping the lowest 100,000 hashes gives a reproducible sample without forcing equal monthly totals. Small products with fewer than 500 sampled cases are dropped. The code refuses to train from a rebuild with duplicates or fewer than 100 observations in any included month. This is a completeness check, not proof of representativeness.

## Why compare the fourth quarters?

The earlier chart included a sharp fall in credit reporting narratives in early 2026. The cause remains unresolved. We excluded 2026 before retraining and use the same three months in both years. The official export covers all complaints, while the model needs published narratives. Follow credit_audit.csv from the full count through the eligible mirror rows to the deduplicated sample. The final column checks IDs, receipt dates and products. A high match rate does not establish that excluded cases resemble those retained.

## Why split by date?

Real complaints arrive after the training data. Sorting first and holding out the final dates tests that situation. One date belongs to exactly one split. Similar templates can still repeat. Fitting the vectorizer inside the training pipeline keeps future vocabulary and IDF statistics out of training.

## Why macro F1?

Accuracy gives each record one vote, so frequent products dominate it. F1 combines precision and recall for each product. Macro F1 gives every product equal weight. A majority-only classifier can have respectable accuracy while never recognizing the other categories.

## What does TF-IDF do?

The vectorizer counts single words and adjacent word pairs. Sublinear term frequency limits the influence of repetition. Inverse document frequency gives greater weight to distinctive terms. The normalized feature vector goes into class-weighted logistic regression. Its largest score selects the proposed queue. The review threshold is a heuristic. Scores have not been calibrated.

## Walk the implementation

- **src/prepare.py** handles the public data rebuild. Follow the checksum, date filter, narrative normalization, priority selection, class threshold and validation. **src/clean.py** is an alternate CSV importer.
- **src/train.py** chooses the cutoff, fits vocabulary and classifier, evaluates the held-out dates and saves a reproducible error sample. See results.json for per-class support.
- **src/main.py** validates text, loads one cached model, ranks candidate products and exposes summary and search. After replacing model files, restart the service to clear cached objects.
- **src/retrieval_eval.py** asks whether the retrieved examples share a known product or issue. Matching a label does not establish that the same resolution applies.

## Human scoring protocol

Open data/local_review.csv locally. Read the source first and mark the issue, denied claims, impact and requested action. Then read its summary and score supported facts, material omissions and newly invented facts separately. Keep the filled review private. Use the same IDs and criteria to compare providers. The 25 examples influenced the extraction rules, so future testing should use a fresh random sample.

For the optional Groq comparison, configure GROQ_API_KEY and GROQ_MODEL locally and run python -m src.audit --groq only if authorized to transfer those texts. This uses a separate review sheet. Never commit review sheets containing raw narratives.
