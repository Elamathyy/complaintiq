# ComplaintIQ

[Open the live dashboard](https://complaintiq-elamathy.onrender.com) · [API documentation](https://complaintiq-elamathy.onrender.com/docs)

The free Render service may take a minute to wake up. Use fictional complaints only.

Which product queue should handle this complaint? ComplaintIQ suggests a route, highlights uncertain predictions, extracts two sentences and lets analysts explore complaint patterns.

[Two-minute silent screen tour](demo.mp4) · [Five findings](INSIGHTS.md) · [Evaluation](results.json) · [Error review](ERRORS.md)

![Dashboard with product filters and monthly coverage](overview.png)

## Coverage check

The sample covers January 2024 through December 2025. In Q4 2024 versus Q4 2025 the [official CFPB export](https://files.consumerfinance.gov/ccdb/complaints.csv.zip) shows credit reporting complaints rising from 780,751 to 1,372,694. Sampled narratives declined from 7,969 to 5,581. Interpret the dashboard as a description of the training population and holdout combined. It cannot measure industry trends.

The [monthly audit](credit_audit.csv) matched 61,227 of 61,229 sampled credit reporting records by ID, product and date received. Both unmatched records were in July 2025. All sampled Q4 credit reporting records matched. Matching verifies records, not representativeness. See [methods and limitations](INSIGHTS.md).

## Evidence

| Model | Macro F1 | Evaluation |
| --- | ---: | --- |
| Most common training product | 0.071 | 19,936 later complaints |
| Weighted logistic regression | 0.729 | Same 19,936 cases |

Accuracy was 82.48%. Training used 79,689 earlier records. Testing starts July 31, 2025. No date is split. Word unigrams and bigrams are fitted on training narratives only. The model uses up to 50,000 TF-IDF features. Review scores below 0.60 manually. This heuristic does not guarantee accuracy. Near-duplicate complaint templates may inflate performance.

## Run the dashboard

Use Python 3.11 in a virtual environment from this folder. Restore only the bundled model from a trusted copy of the repository. Joblib files can execute code.

~~~sh
python -m pip install -r requirements.txt pytest
python -m src.restore
python -m pytest -q
python -m uvicorn src.main:app --port 8095
~~~

[Open the local dashboard](http://127.0.0.1:8095) · [API docs](http://127.0.0.1:8095/docs)

On this Windows workstation, double-click start.cmd. Try the fictional card complaint, compare the model scores and inspect the product chart. The dashboard works with the packaged classifier and grouped counts. Raw complaints and local vectors are excluded from distribution.

## System

~~~text
CFPB shards → cleaning → 99,625 records → SQL database → Streamlit
                          │                  └→ grouped statistics → web dashboard
                          ├→ temporal split → TF-IDF + classifier → /predict
                          └→ MiniLM vectors → cosine retrieval → /similar
Fictional input → local extraction or optional Groq → /summarize
~~~

The three POST routes take a JSON object with a text field of 20–5,000 characters. Check GET /health for local index availability. Search returns up to three cases. The Docker build uses TF-IDF and shows issue labels. Local MiniLM search can display narrative excerpts, so keep that server on loopback. The default summary selects the first sentence and a second sentence prioritizing requests and disputed actions. With GROQ_API_KEY and GROQ_MODEL configured in .env, explicit POST /summarize?external=true sends up to 4,000 characters to Groq. Use synthetic examples only.

## Rebuild the research pipeline

~~~sh
python -m pip install -r requirements-local.txt
python -m src.prepare
python -m src.load
python -m src.stats
python -m src.verify_cfpb
python -m src.train
python -m src.package
python -m src.compare
python -m src.retrieval_eval
python -m streamlit run dashboard/app.py
~~~

The loader uses SQLite by default. To use PostgreSQL 16, copy .env.example to .env, set matching credentials, run docker compose up -d db and wait for readiness before loading. Loading replaces the complaints table. Use a dedicated database. See sql/analysis.sql for monthly changes, response rates and issue ranking.

The [CFPB database](https://www.consumerfinance.gov/data-research/consumer-complaints/) is sampled via [Mouwiya's Parquet mirror](https://huggingface.co/datasets/Mouwiya/cfpb-consumer-complaints). The direct ZIP retrieved during development lacked narratives. The [manifest](checksums.txt) covers 67 files. Four have Parquet date maxima before 2024 and are skipped by pinned hash. The other 63 are verified locally. We normalize whitespace, require IDs, products and at least 20 narrative characters, deduplicate by ID and text, retain the lowest 100,000 narrative hashes and exclude products below 500 cases. The [coverage report](coverage.csv) includes all 24 months from January 2024 through December 2025, with at least 2,825 cases per month across ten products. Sampling and publication patterns limit comparisons.

## Search and summaries

For [150 later queries](retrieval.json) against 1,000 earlier cases, at least one of the top three matches shared the product 84.0% of the time for MiniLM and 82.0% for TF-IDF. Issue matches were 59.3% and 50.0%. Both use the first 600 characters. Label agreement is a proxy for relevance. No human reviewer assessed the matches.

On the same 25 examples used to refine extraction, the [AI-assisted review](evaluation.csv) flagged 15 material omissions, previously 17. Read the source before acting. Independent human scores and a Groq comparison remain pending. See the [review guide](REVIEW.md).

## Delivery

Build with docker build -t complaintiq . and run docker run --rm -p 8095:8000 complaintiq. The Render blueprint specifies a free web service with /health. CI installs the serving dependencies, restores the model, tests API behavior and builds the image. Keep secrets and data directories out of version control.
