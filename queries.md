# OpenAlex queries used in the review (run 13 December 2026)

All counts came from the OpenAlex query language (OQL) through the OpenAlex API. Each query below can be re-run at https://api.openalex.org/?oql=<query>. Results may change slightly over time as OpenAlex adds records.

## Base set (identification, 1,274 records)

```
get works where published since 2019 and title-abstract-keywords has ((5G OR 6G OR IIoT OR stemmed "edge computing" OR stemmed "edge network" OR stemmed "fog computing" OR stemmed "industrial internet of things" OR stemmed "mobile edge" OR stemmed "multi-access edge" OR stemmed "network slicing") AND (DDoS OR stemmed "denial of service" OR stemmed "denial-of-service" OR stemmed "distributed denial of service") AND (stemmed "artificial intelligence" OR stemmed "deep learning" OR stemmed "federated learning" OR stemmed "machine learning" OR stemmed "neural network" OR stemmed "reinforcement learning"))
```

## Screening (1,096) and bibliometric corpus (565)

Add to the base set:

```
and type is ([article](article) or [conference-paper](conference-paper) or [review](review)) and language is [English](en)
```

and, for the corpus:

```
and it's in a CWTS core source
```

## Term counts

Each term count is the corpus followed by `; then, compare title-abstract has (<term>) versus ... using count by year`. The terms were:

- CNN: "convolutional neural network" OR CNN
- LSTM/GRU: LSTM OR "recurrent neural network" OR GRU
- Autoencoder: autoencoder OR "auto-encoder"
- Deep RL: "reinforcement learning"
- Federated: "federated learning"
- Transformer: transformer OR "attention mechanism"
- GNN: "graph neural network" OR GNN
- Tree ensemble: "random forest" OR XGBoost OR "decision tree" OR ensemble
- SVM: "support vector" OR SVM
- Explainable AI: explainable OR SHAP OR interpretable
- Adversarial: adversarial
- LLM: "large language model" OR LLM
- Blockchain: blockchain
- Digital twin: "digital twin"
- SDN: "software-defined" OR SDN
- NFV/VNF: "network function virtualization" OR NFV OR VNF
- Network slicing: "network slicing" OR slice
- Edge/fog: "edge computing" OR MEC OR "fog computing"
- IIoT: IIoT OR "industrial internet"
- IoT: IoT OR "internet of things"
- Vehicular/UAV: vehicular OR V2X OR VANET OR UAV OR drone
- 6G: 6G
- O-RAN/RAN: "O-RAN" OR "open RAN" OR "radio access network"
- Core network: "core network" OR "5G core"
- Mitigation: mitigation OR mitigate
- Migration/placement/offloading: migration OR placement OR offloading
- Moving target defence: "moving target"
- Privacy: privacy
- Datasets: CICDDoS2019 OR "CIC-DDoS2019" OR "CICDDoS 2019"; CICIDS2017 OR "CIC-IDS2017" OR "CICIDS 2017" OR "CIC-IDS-2017"; "BoT-IoT" OR BoTIoT; "TON_IoT" OR "ToN-IoT" OR TONIoT; "UNSW-NB15" OR "UNSW NB15"; "Edge-IIoTset" OR "Edge-IIoT" OR EdgeIIoT; "5G-NIDD" OR 5GNIDD; InSDN; "NSL-KDD" OR "KDD Cup" OR KDD99; CICIoT2023 OR "CIC-IoT2023" OR "CIC IoT 2023" OR "CICIoT 2023"; "X-IIoTID"
- Zero-day/unseen: "zero-day" OR "unseen attack" OR "unknown attack"
- Testbed/real-world: testbed OR "real-world" OR "real network" OR emulation
- Simulation: simulation OR simulated
- Reporting terms: accuracy; "inference time" OR "training time" OR runtime OR "computational cost" OR "computational overhead"; "detection delay" OR "detection latency" OR "time to detect" OR "detection time" OR "early detection"; "5G-NIDD" OR "real 5G" OR "5G testbed" OR Open5GS OR free5GC OR OpenAirInterface OR UERANSIM; "statistical significance" OR "t-test" OR "Wilcoxon" OR "confidence interval" OR "statistically significant"

Method-setting pairs used `title-abstract has ((<method>) AND (<setting>))` for the 10 methods and 8 settings listed in `openalex_counts.json`.

Countries and sources were counted on the 565-paper corpus, grouped `by country` and `by source` (re-checked 13 December 2026: India 173, China 83, Saudi Arabia 66; 74 countries).

Fig. 4b uses the same corpus: `; then, group those works by year; finally, summarize using count, mean cited by count, and median cited by count`.

## Cited works inside the corpus (40 of 117)

The corpus query above with `and DOI is (<the 116 cited DOIs>)` added returned 40 works (run in two batches of 58 DOIs: 19 + 21). The other 76 DOIs and one reference without a DOI were added by citation tracking.

## Sensitivity to the core-source filter (Appendix A, Table)

The reporting-term comparison and the by-year count were repeated on the 1,096 screened records (the corpus query without `and it's in a CWTS core source`). Counts are stored under `sensitivity_screened_1096` in `openalex_counts.json`.

## Relevance check (Section III-D)

Two random samples of 25 corpus records were drawn with OpenAlex's random sample (`; then, sample 25 of those works`) on 13 December 2026. Two records appeared in both, leaving 48 unique records. Each title was judged on topic if it concerns AI-based detection or mitigation of DoS/DDoS or of intrusions that include DoS, in a 5G, 6G, edge, fog or IoT setting. The records and judgments are in `precision_check.csv`. Because the sample is random, a re-run draws different records.

## Second-index coverage check (Section III-B)

SciSpace search, 13 December 2026: "How are machine learning, deep learning, federated learning and reinforcement learning used to detect or mitigate DDoS attacks in 5G, edge computing and Industrial IoT networks? year:2019-2026 limit:60". Duplicates, arXiv copies and undated records were removed (48 distinct peer-reviewed works). Each was looked up in OpenAlex by title, and the found DOIs were run through the base query with `and DOI is (...)`. Results in `recall_check.csv`: 47 indexed in OpenAlex (one only as its arXiv preprint), 38 of 47 match the query.

## Term-validity check (Section III-D)

Random samples of 20 corpus records matching `title-abstract has "reinforcement learning"` and 20 matching `title-abstract has "federated learning"` (OpenAlex random sample). Each title was judged: method is the paper's own approach / survey or other role / unclear. Results in `term_validity_check.csv`.

## Targeted search for recent reviews

`works since 2024 about (<three term groups, with SDN added to the setting group>) with (survey OR review OR systematic OR bibliometric OR "state of the art" OR overview) in the title`, English articles, reviews and conference papers, sorted by citations. Six systematic reviews close to the topic (2025-2026) were added to Table I; the four whose methods could be checked are compared in Table II.

## Independent second screening (to be done by a co-author)

`second_screener_sheet.csv` holds the 48 relevance-check records in shuffled order without our judgments. After a co-author fills it in, `python scripts/kappa.py` reports agreement and Cohen's kappa.
