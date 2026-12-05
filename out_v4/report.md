# v4 re-seed dry-run report

tamin_generic_code_registry_fallback: disabled

| Metric | Value |
| --- | ---: |
| input mapping rows | 43391 |
| input oos rows | 15977 |
| input total rows | 59368 |
| output mapping rows | 59368 |
| output master canonicals | 49719 |
| output variant rows | 59368 |
| output oos rows | 13655 |
| conservation delta | 0 |
| registry-matched mapping rows | 8691 |

## Identity and form invariants

| Metric | Value |
| --- | ---: |
| old exact-name split groups before | 264 |
| old exact-name split groups collapsed | 264 |
| old exact-name split groups still split | 0 |
| old ODT/plain mixed canonicals before | 14 |
| old ODT/plain mixed canonicals now split | 13 |
| old ODT/plain mixed canonicals still mixed | 1 |
| old mixed-category canonicals before | 11 |
| new mixed-category canonicals after | 0 |
| refused cross-registry-code merges | 17 |

## Spot checks

| Metric | Value |
| --- | ---: |
| permethrin registry code 1779 canonical count | 1 |
| code 00270 canonical id | C4_009038 |
| code 00270 category | drug |
| code 00270 is_searchable | TRUE |
| code 00270 rows in oos.csv | 0 |
| Anital fabric softner rows | 2 |
| Anital fabric softner category | cleaning_product |
| Anital fabric softner is_searchable | FALSE |
