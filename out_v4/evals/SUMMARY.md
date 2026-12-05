# v4 invariants and metrics

## Invariants

- Result: **PASS**
- Mapping rows: 59368
- Unique source codes: 59368
- Master canonicals: 49719
- Master cluster_size total: 59368
- Missing master canonicals: 0
- Cluster size mismatches: 0
- Mixed-category canonicals: 0
- Searchable cleaning/food rows: 0
- Failed checks: 0

## Scope metrics

- Searchable by category: cosmetic=1991, device=70, drug=27910, radiopharmaceutical=12, supplement=2149, vaccine_biologic=940
- Cleaning/food searchable: 0
- Softener-brand searchable: 45

## Registry metrics

- Mapping rows with registry code: 8691/59368 (14.64%)
- Master concepts with registry code: 1385/49719 (2.79%)

## Pair audit

- Hard gates passed: **False**
- Hard failures: 1
- Review queue rows: 500 (cap 500)
- Queue: `out_v4/evals/pair_review_queue.csv`
  - same registry_generic_code split across canonicals: 3 group(s)
