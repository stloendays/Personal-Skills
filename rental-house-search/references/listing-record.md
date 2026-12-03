# Listing record and verification ledger

Use one row/object per distinct unit and keep a separate history of checks. Date/time values are ISO 8601 with offset where known. Use null for unknown data. Do not write guesses into factual fields.

| Field | Meaning |
|---|---|
| listing_id, canonical_url, platform | Stable unit identity and original single-listing permalink |
| title, community, address, area_m2, layout | Exact listing facts |
| whole_unit, private_bath, private_kitchen | True/false/unknown based on evidence |
| monthly_regular_rent_cny | Regular contractual rent, not promotional first-month rate |
| tenant_agency_fee_cny, service_fee_cny, property_fee_cny_per_month | Exact verified fees or unknown |
| fee_evidence | Explicit zero / direct claimed, unconfirmed / paid / unknown; source |
| deposit_cny, payment_terms, utility_type | Refundable deposit, payment schedule, residential/commercial |
| published_at, updated_at, checked_at, available_from, lease_end, minimum_lease | Distinct dated values; do not infer missing year or date |
| status | CONFIRMED_AVAILABLE / RECENT_LISTING / STALE / RENTED_OR_REMOVED / UNVERIFIABLE / INELIGIBLE / DUPLICATE |
| status_evidence | Brief observed label or direct confirmation; no invented statements |
| shuttle_route, shuttle_stop, shuttle_time, eligibility | Exact route from dated source; mark shift-only or unknown |
| walk_distance_m, walk_time_min, distance_basis | Walk route / straight-line / unknown; never convert automatically |
| nearest_metro, metro_line | Independently verified station details |
| source_note, next_action | Evidence limitations, question for landlord or next step |
| rejected_reason, last_verified | Rejection ledger, for failed/reported-rented units |

## Verification log

Each refresh: capture check time, status, observed evidence, URL, changed price/fees/date, and decision. Keep status history; do not erase rejected URLs or infer availability from duplicate ads.

## Suggested message to landlord (only draft unless user authorizes sending)

你好，请问这套房目前还在出租吗？我想租整套独立房源，需要独立厨卫。请问正常每月租金是多少、有没有由租客支付的中介费或服务费、物业费和水电怎么收、押付方式及最短租期是什么？我想确认可入住日期和能否按我的租期签合同，谢谢。
