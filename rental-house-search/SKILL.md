---
name: rental-house-search
description: Find and verify whole-unit rental homes, apartments and studios within the user's budget and commuting constraints; prioritize direct landlords, personal transfers and zero tenant agency fees, reject stale or unverifiable listings, compare real costs and deliver direct listing links. Use for 租房、找房、整租、免中介费、房东直租、转租、小区推荐、班车通勤、筛掉过期房源、更新租房资料库.
---

# Rental House Search / 租房找房

Deliver a small actionable shortlist of current, evidence-backed whole-unit rentals, not a long collection of generic community pages or stale advertisements.

## 1. Resolve the search profile

- Follow the latest explicit user constraints. Carry them forward on follow-ups; do not ask again for already-known details.
- Read the relevant private workspace or prior search records when available. For the current Shanghai internship use [Shanghai shuttle profile](references/shanghai-shuttle-profile.md).
- Hard constraints for that profile: monthly rent strictly below CNY 2,200, whole-unit rental only, no shared rooms, no shared kitchen/bathroom; search all seven A–G shuttle routes unless the user narrows the scope.
- Prefer tenant-side agency fee = 0; it is a preference, not a hard exclusion. Clearly identify unknown fees and paid agents.
- Prefer an independent studio or one-bedroom unit, private bathroom and cooking facilities, within a reasonable walking route to an eligible shuttle stop. Aim for 10–15 minutes; expand only if necessary and disclose actual or unverified distance.
- Prefer a lease covering the requested move-in and move-out dates; if dates are unknown, report them as unknown rather than inventing them. Short lease/transfer restrictions matter.
- The user may change city, budget, location, housing type, or commute. Override defaults with the new constraints; do not hard-code this Shanghai profile into unrelated searches.

## 2. Search sources in priority order

Use live search and open actual original listing pages. Search across platforms, not just one aggregator.

| Priority | Sources | Use |
|---|---|---|
| 1 | Wellcee, landlord-direct postings, genuine tenant transfers; 豆瓣租房小组, 闲鱼, 小红书 when accessible | Independent apartments, no tenant agency fee, short leases |
| 2 | 房天下, 安居客, 58同城 | Wider coverage, exact unit/price checks, personal-listing filters |
| 3 | Verified operator official pages, brand apartments, 自如 | Independent studios, operating availability, promotions; check service/management fees |

A platform's personal-listing label does not prove owner identity or zero commission. A tenant transfer does not prove the lease can be assigned; check landlord/operator consent and contract terms. Respect website access rules, authentication and rate limits; if a page is blocked, use other accessible sources, and never pretend it was verified.

Search with route/stop + nearby community/metro + 整租/一室户/独立厨卫 + budget + 房东直租/免中介费/转租. Include all eligible route areas and alternate community spellings. Check newest listings first, then broaden location/radius or time window without relaxing the hard rent or housing-type constraints. Record coverage gaps honestly.

## 3. Evidence gate — reject stale, invalid and shared listings

For every candidate, open the original single-listing permalink, not just a search snippet or generic category page.

1. Match exact unit name/address, rent, housing type, area, and availability text to the listing.
2. Record local check timestamp, publication/update date, earliest move-in, transfer/lease-end date (including year), and any explicit available/rented/removed label. Distinguish posting date, last editor update and last publisher login. An active login alone is not availability evidence.
3. Use Asia/Shanghai local time for this profile. Prefer original listings published/updated within 7 days; if newer listings are scarce, allow older ones only with fresh positive evidence of availability, and explain the exception. Do not treat stale cached snippets as current.
4. Immediately exclude explicit 已出租/已租/下架/失效/过期/withdrawn, expired fixed availability windows or transfer terms incompatible with the requested dates. A recently updated listing can still be rented.
5. If a direct link cannot be opened, is blocked, redirects to a category/homepage, or conflicts with the snippet, mark UNVERIFIABLE and omit from the main shortlist. A blocked page is not proof of expiry. Generic lists may be separately presented as search leads, not individual valid listings.
6. Exclude 合租、主卧、次卧、床位、隔断 or unclear shared facilities. A listing titled 整租 but categorized as 合租 or showing shared facilities fails until independently clarified. Distinguish a legitimate independent studio from a room carved out of a shared unit.
7. Deduplicate using normalized URL/listing ID, community + room/area + floor + price + photos/publisher where available. Keep the best evidence; do not treat copied ads as multiple vacancies. Persist explicit user-reported rented/invalid records. New independent units at the same building are allowed only with their own evidence; recheck old records before any reappearance.
8. Never invent links, distances, dates, fees, publisher identity or active status. Open-page status is not actual vacancy confirmation. Do not contact landlords or agents or disclose user contact details without explicit authorization.

### Availability classification

| Status | Meaning | Main shortlist? |
|---|---|---|
| CONFIRMED_AVAILABLE | Direct current owner/operator confirmation or other authoritative current unit availability for the requested lease | Yes |
| RECENT_LISTING | Original unit page accessible, recent dated posting/update, no contradictory or expired availability; actual vacancy not confirmed | Yes, label clearly |
| STALE | Old/undated listing with no fresh positive availability evidence | No |
| RENTED_OR_REMOVED | Explicit rented, withdrawn, expired or unavailable status, including user report | No |
| UNVERIFIABLE | Original unit link or material data cannot be verified | No |
| INELIGIBLE | Budget/type/lease conflict or confirmed unusable commute | No |
| DUPLICATE | Same unit represented by another record | No |

If none pass, say so and show the search coverage or clearly segregated leads. Never pad the shortlist with failed candidates.

## 4. Cost, fee and commute verification

- Monthly rent must be the regular payable rent, not first-month coupon, deposit, per-person rate, prorated rate or "from" price. Reject if known regular rent is at or above the strict cap; if uncertain, keep outside the ranked shortlist until clarified.
- Separate rent, tenant agency fee, service fee, management/property fees, deposit, utilities (residential vs commercial rates), payment schedule, and lease duration. Never label zero commission from a mere "personal" category. Evidence tiers: explicit 0 tenant agency fee / direct claimed but fee unconfirmed / paid (amount) / unknown. A zero agency fee does not imply zero service fees.
- For comparison, use total nonrefundable cost = rent × months + agency/service/management fees + estimated utilities (state assumptions), and report refundable deposit and initial cash separately. Use known lease months only; six months is an illustrative scenario if duration is not established.
- Geolocate the exact building/entrance and official stop independently from maps or source documents. Do not conflate proximity to a metro station with proximity to the company shuttle.
- Prefer a map-based walking route and its distance/time; if only a coordinate/straight-line estimate is available, label it clearly; if unknown, say not checked. Check nearest metro and practical transfers; a tram or commuter railway is not a metro.
- Verify shuttle route, direction, stop time, pickup eligibility, shift-only notes and return-trip arrangements. Do not imply all employees can use every bus without evidence. Do not fabricate pins or schedules.
- Favor 10–15 minute walks to eligible stops, reliable metro access and realistic lease terms. Keep all user constraints ahead of price-only rankings.

## 5. Rank and report

Rank passed listings by: availability evidence, true cost and fee transparency, walking commute, independent facilities/lease fit, and convenience. Prefer no tenant agency fee; retain a better overall paid-agent option if within budget and disclose fees. Do not rank an unknown/unverified commute above a verified comparable commute solely on a cheap price.

Return 3–5 strongest results (fewer if evidence is scarce). For each provide:
- community/building and exact listing title; monthly rent, area, layout, facilities;
- direct clickable original listing link, platform, original publication/update date and check timestamp;
- availability status and what remains unconfirmed;
- tenant agency/service/management fees, deposit/payment and lease constraints;
- route letter, exact shuttle stop/time, walking distance/time or clearly labeled uncertainty, nearby metro;
- key risk and recommended next action.

Include a compact table and map when useful. Explain why the top 1–2 fit; list routes/platforms searched and why others were excluded. Cite original pages rather than copying unrelated community photos or search categories. Use Chinese as default for this profile; retain helpful English field names when needed.

## 6. Persist and reuse

Use [listing record format](references/listing-record.md) for reusable records and a rejection ledger. When asked to update the user's Notion, locate the existing rental knowledge base, preserve original route documents, upsert by listing ID/canonical URL, record verification history and status, never revive a known rented unit without fresh specific evidence. Keep expired records in an archived/rejected section, not active candidates. Do not silently change the user's budget or criteria.

After any new user correction (e.g. 租掉了), identify the exact unit from context where possible, mark it rejected, and refresh alternatives. If several candidates could be meant, do not guess which was rented; mark the ambiguous report and clarify only if essential. Do not claim a scheduled monitor has been created merely because this skill exists; use the available scheduling capability only when authorized.

## Quality checklist

- [ ] Every recommended item is whole-unit and regular rent within the strict current budget.
- [ ] Each item has an accessible, exact original listing link and dated freshness evidence.
- [ ] Known rented/expired/duplicate/unverifiable items excluded.
- [ ] All eligible routes searched; shift-specific restrictions and coverage gaps disclosed.
- [ ] Fee evidence and extra costs stated; vacancy vs listing freshness separated.
- [ ] Walking estimate distinguished from straight-line distance; no invented data.
- [ ] Output is concise, actionable and links work at time of check.
