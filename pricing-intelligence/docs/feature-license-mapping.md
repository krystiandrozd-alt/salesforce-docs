# Feature → Entitlement → Offer → SKU: executable bounded pilot

**As of:** 2026-12-30. **Status:** bounded public-source pilot, not a Salesforce orderable SKU database, full license graph, or contract reconciliation service.

This implements the attached `FEATURE_LICENSE_MAPPING.md` pattern inside `pricing-intelligence/`, using canonical JSON, evidence-linked paths, deterministic CLI, JSON Schema and unit tests. Existing pricing blueprint and Flex Credit estimator remain unchanged.

## Supported relationships

- Business capability, aliases and feature context map to zero or more **typed entitlement paths**.
- `NOT_AVAILABLE_IN_EDITION` records that the official comparison table shows a feature or add-on as not available in an edition. It is separate from missing evidence, and a customer's own contract may still differ.
- `INCLUDED_IN_EDITION` differs from `AVAILABLE_AS_ADDON`; optional add-ons explicitly record eligible editions.
- Commercial offer and billing unit remain distinct from technical UserLicense / PSL / FeatureLicense / permission sets.
- Historical EU prices are referenced by ID in `seed-eu-2026-11-22.yaml`, not presented as new prices. Current US marketing observations retain their USD currency.
- `sku_records = []`: marketing names and prices cannot prove an orderable SKU.
- B2B EPC → B2B BSS Suite is a purchasable add-on for Advanced, not for Growth. Industries CPQ is included in Advanced, not in Growth.
- Differing public prices are kept side by side in `price_conflicts` and returned with each affected path; none is selected as correct.
- If the product filter hides a match, the result is `MATCHES_ONLY_IN_OTHER_PRODUCTS` and `matches_in_other_products` names where it is.
- Validation rejects a `SOURCE_VERIFIED` path without an https source and any price reference that does not exist in the seed file.
- Feature search matches names and aliases from the start of a word, with at least 3 characters unless the match is exact.
- `skills` is a currently empty, first-class per-feature reference list. Populate only after verifying exact skill identifiers in `forcedotcom/sf-skills` or the local skill inventory.

## Run from repository root

```bash
python pricing-intelligence/feature_license_resolver.py --list-features
python pricing-intelligence/feature_license_resolver.py --feature "TMF APIs" --product communications --edition "Communications Cloud Advanced" --json
python pricing-intelligence/feature_license_resolver.py --feature "CPQ" --product sales
python pricing-intelligence/feature_license_resolver.py --feature "CPQ" --product communications
python pricing-intelligence/feature_license_resolver.py --feature "Web Services API" --product ai-app-dev --edition Professional
python pricing-intelligence/feature_license_resolver.py --graph
python -m unittest discover -s pricing-intelligence/tests -v
```

Customer holdings are **local and private**, never checked in. Example local file outside this repository:

```json
{"holdings":[{"offer_id":"offer-comms-advanced","verification":"SELF_REPORTED"}]}
```

Pass `--inventory /private/path/customer-inventory.json`. A `CONTRACT_VERIFIED` holding requires a local private `evidence_ref`, but even a confirmed purchase does **not** prove that the Salesforce org has the necessary technical license or permission.

## Output contract

Paths return feature, offer, relation, eligibility, billing metadata, source URL + source section, verification, conditions, `sku_code: null`, `sku_status: UNVERIFIED`. Decision status separates edition availability from actual customer-held rights and technical configuration.

`decision_status` describes the customer: holdings are checked against every path, even those the edition filter hides, and contract evidence outranks self-reported holdings. `edition_status` describes only the edition asked about. `held_path_ids` lists the paths that involve held offers.

| Decision status | Meaning |
|---|---|
| `NOT_AVAILABLE_IN_EDITION_PER_PUBLIC_SOURCE` | The edition asked about does not offer the feature |
| `NOT_AVAILABLE_IN_HELD_EDITION_PER_PUBLIC_SOURCE` | The customer's edition does not offer it and no eligible edition is held |
| `SELF_REPORTED_ADDON_TECHNICAL_CHECK_REQUIRED` | The customer says they own the add-on; not confirmed by contract |
| `NO_EVIDENCE_NOT_PROOF_OF_ABSENCE` | Nothing recorded either way |

**Implemented:** 5 normalized features, 10 offers, 11 source-verified path records, 6 sources, 2 price conflicts, 0 verified orderable SKUs, 30 unit tests.

**Not implemented:** source crawler, exhaustive products and hub coverage, certifiable SKU/Order Form import, permission-set licenses or org inventory automation, TMF API volume limits, customer invoicing, full skill-to-feature mapping, MCP server, interactive UI, or production integration. `NO_EVIDENCE_NOT_PROOF_OF_ABSENCE` is not a license denial.

### Official pages verified on 2026-12-30 (API help article: 2026-11-23)

- TMF APIs, Industries CPQ, B2B BSS Suite and USD prices: https://www.salesforce.com/communications/pricing/
- EUR prices: https://www.salesforce.com/eu/communications/pricing/
- Base editions for Revenue Cloud: https://www.salesforce.com/sales/pricing/add-ons/
- Revenue Cloud Growth/Advanced CPQ: https://www.salesforce.com/sales/revenue-lifecycle-management/pricing/
- Web Services API add-on vs included editions: https://www.salesforce.com/platform/pricing-add-ons/
- Technical API access background: https://help.salesforce.com/s/articleView?id=000005140&language=en_US&type=1

Marketing price information is not a contractual quote.
