# Pharmacist spot-check: out_v4

This workbook is a stratified clinical sign-off sample from `out_v4`. It does not
change `mapping.csv` or `master.csv`. Use the `stratum` column to filter.

## Files

- `pharmacist_spotcheck.csv` — UTF-8 CSV; codes are strings and keep leading zeros.
- `pharmacist_spotcheck.xlsx` — same rows for Excel review.

## How to review

1. Review each row against the Tamin name and the assigned canonical/category.
2. Set `reviewer_ok` to **Y** if the row is acceptable as-is.
3. Set `reviewer_ok` to **N** if it needs correction, and explain in
   `reviewer_notes`. State whether it is a wrong merge or a wrong category.
4. Leave `reviewer_ok` blank if the row has not been reviewed yet.
5. Do not edit the source CSV/XLSX columns; add notes only in the reviewer fields.

## Definitions

**Wrong merge** — two different clinical concepts share one `canonical_id`, or one
concept is split when it should be together. Examples: different active
ingredients, strengths, routes, release forms, or unrelated brands merged; a
plain tablet and an ODT/ER product merged when the registry does not treat them as
the same concept.

**Wrong category** — the identity may be fine, but `category` or
`is_searchable` is wrong for clinical use. Examples: a cosmetic or cleaning
product left searchable; a genuine drug hidden as non-clinical; a supplement or
device assigned the wrong category.

## Intentional cases

- **Ondansetron registry 2093:** plain tablets and orally disintegrating tablets
  share registry code 2093. Keeping them in one canonical is intentional for this
  review. Do not mark this as a wrong merge unless the registry assignment itself
  is clinically wrong.
- **Chlorhexidine 00270:** included in `registry_hit_drug` as requested, but its
  `registry_generic_code` is blank. It was promoted by the explicit chlorhexidine
  clinical rule, not by a 26.pdf name/signature hit. Do not treat the blank code
  as a data error.

## Sample strata

| Stratum | Rows |
| --- | ---: |
| same_name_collapsed | 40 |
| odt_split | 28 |
| registry_hit_drug | 41 (40 non-empty registry hits + 00270 exception) |
| promoted_clinical | 40 |
| hidden_nonclinical | 40 |
| bucket_review_or_U | 40 |
| large_cluster | 20 |
| random_searchable_drug | 40 |
| **Total** | **289** |

No coverage fields are included on this sheet.
