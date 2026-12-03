---
name: rental-house-search
description: "Find and verify whole-unit rentals (studios, one-bedrooms, apartments) inside the user's budget and commute limits: search landlord-direct, tenant-transfer and platform listings, open every original listing page, reject stale, rented, shared, duplicate and unverifiable ones, compare the real cost (rent, agency and service fees, utilities, deposit) and the walk to the company shuttle stop and metro, return 3–5 listings with direct links, and keep the record in the user's Notion workspace 「租房」. Current profile: Shanghai internship, Songjiang factory shuttle routes A–G, rent strictly below CNY 2,200. Use for 租房, 找房, 整租, 一室户, 独立厨卫, 免中介费, 房东直租, 转租, 班车附近的房子, 小区推荐, 筛掉过期房源, 租掉了, 更新租房资料库, 租房 Notion."
---

# Rental house search / 租房找房

Deliver a short shortlist of current, evidence-backed whole-unit rentals. A generic community page, a search-result
snippet or an old ad is a lead, not a listing.

## 1. Load the profile

1. Take the latest explicit constraints from the user and carry them into follow-ups without asking again. A new city,
   budget, area, housing type or commute replaces the defaults; the Shanghai profile is not hard-coded into other searches.
2. For the current Shanghai internship read [references/shanghai-shuttle-profile.md](references/shanghai-shuttle-profile.md):
   preferences, the A–G shuttle timetable snapshot, starting areas and the rejection seed. Its sources are the user's
   Notion page [租房资料库](https://app.notion.com/p/42ab1de635fb80b1a1f0e3042817313f) and the original spreadsheet
   `C:\Users\ASUS\Desktop\上海实习\松江工厂班车路线-202610.xlsx`. Re-read the original before relying on a time.
3. Hard constraints of that profile:
   - regular monthly rent strictly below CNY 2,200;
   - whole unit only: no shared room, kitchen or bathroom;
   - all seven routes A–G searched unless the user narrows them.
4. Preferences, in this order after the hard constraints:
   - tenant-side agency fee 0 (a preference, not an exclusion; name every paid agent and unknown fee);
   - independent studio or one-bedroom with private bathroom and cooking;
   - 10–15 min walk to an eligible shuttle stop (go further only when needed, and state the real or unverified distance);
   - a lease that covers the requested dates. If the dates are unknown, report them as unknown; short-lease and
     transfer restrictions matter.

## 2. Search, sources in priority order

| Priority | Sources | Good for |
|---|---|---|
| 1 | Wellcee, landlord-direct posts, genuine tenant transfers; 豆瓣租房小组, 闲鱼, 小红书 when accessible | independent flats, no tenant agency fee, short leases |
| 2 | 房天下, 安居客, 58同城 | wide coverage, exact unit and price, personal-listing filters |
| 3 | operator official pages, brand apartments, 自如 | independent studios, live availability, promotions; check service and management fees |

- Query pattern: route or stop + nearby community or metro + 整租/一室户/独立厨卫 + budget + 房东直租/免中介费/转租.
  Cover every eligible route area and alternate spellings of community names.
- Newest listings first. Then widen radius or time window; never relax rent or housing type.
- A "personal listing" label proves neither owner identity nor zero commission. A tenant transfer needs the landlord's or
  operator's consent to assign the lease.
- Respect site access rules, logins and rate limits. A blocked page is skipped and recorded as a coverage gap, never
  described as checked.

## 3. Evidence gate

For every candidate open the original single-listing permalink.

1. Match the unit name or address, rent, type, area and availability text to the page.
2. Record the check time (Asia/Shanghai for this profile), publication and update dates, earliest move-in, lease or
   transfer end with its year, and any available/rented/removed label. Keep posting date, last edit and the publisher's
   last login apart; a recent login is not availability.
3. Freshness: prefer listings published or updated within 7 days. An older one stays only with fresh positive evidence
   of availability, and the exception is stated. Cached snippets are not current.
4. Exclude at once: 已出租/已租/下架/失效/过期/withdrawn, an expired availability window, or transfer terms that conflict
   with the requested dates. A recent update can still be rented.
5. Link opens to a category page, homepage, block page, or contradicts the snippet → UNVERIFIABLE, out of the shortlist.
   A blocked page is not proof of expiry. Category pages may be listed separately as leads.
6. Exclude 合租, 主卧, 次卧, 床位, 隔断 and unclear shared facilities. A title saying 整租 under a 合租 category fails until
   clarified; an independent studio differs from a room carved out of a shared flat.
7. Deduplicate by normalised URL or listing ID, then community + room/area + floor + price + photos/publisher. Copied ads
   are one vacancy. A new unit in the same building qualifies only with its own evidence.
8. Never invent links, distances, dates, fees, publisher identity or status. An open page is not vacancy confirmation.
   Contact a landlord or agent, or give out the user's contact details, only on the user's explicit request.

| Status | Meaning | Shortlist |
|---|---|---|
| CONFIRMED_AVAILABLE | Owner/operator confirmed current availability for the requested lease | yes |
| RECENT_LISTING | Original page open, recent dated post or update, nothing contradictory; vacancy not confirmed | yes, labelled |
| STALE | Old or undated, no fresh positive evidence | no |
| RENTED_OR_REMOVED | Rented, withdrawn, expired or unavailable, including the user's report | no |
| UNVERIFIABLE | Original link or key data cannot be checked | no |
| INELIGIBLE | Budget, type or lease conflict, or an unusable commute | no |
| DUPLICATE | Same unit as another record | no |

When nothing passes, say so and show the coverage and the separated leads. Never pad the list with failed candidates.

## 4. Cost and commute

- **Rent** is the regular payable monthly rent, not a first-month coupon, deposit, per-person rate, prorated or "from"
  price. Known regular rent at or above the cap → reject; uncertain → outside the ranking until clarified.
- **Fees** are listed separately: tenant agency fee, service fee, management/property fee, deposit, utilities
  (residential or commercial rate), payment schedule, lease length. Fee evidence tiers: explicit 0 / direct but fee
  unconfirmed / paid (amount) / unknown. Zero agency fee does not mean zero service fee.
- **Comparison cost** = rent × months + agency/service/management fees + estimated utilities (assumptions stated).
  Refundable deposit and first cash outlay are reported apart. Use the known lease length; six months is only an
  illustration when it is unknown.
- **Commute**: locate the exact building entrance and the official stop independently from a map or source document.
  Being near a metro station is not being near the shuttle. Prefer a mapped walking route; label a straight-line
  estimate as such; say "not checked" when unknown. A tram or commuter rail is not a metro.
- **Shuttle**: check route, direction, stop time, eligibility, shift-only notes (two F-line stops are 翻班) and the
  return trip. Only the C-line return is in the timetable. Do not imply every employee may ride every bus.

## 5. Rank and report

Rank by: availability evidence, true cost and fee transparency, walk to the stop, independent facilities and lease
fit, convenience. A paid-agent listing that is better overall and inside budget stays, with its fees. An unverified
commute never outranks a verified comparable one on price alone.

Return 3–5 listings (fewer when evidence is thin), in Chinese, each with:
- community or building and exact listing title; rent, area, layout, facilities;
- clickable original link, platform, publication/update date and check time;
- status and what is still unconfirmed;
- agency, service and management fees, deposit and payment, lease limits;
- route letter, stop and pickup time, walking distance/time or labelled uncertainty, nearest metro;
- the main risk and the next action.

Add a compact table, and a map when it helps. Say why the top 1–2 fit, which routes and platforms were searched, and why
the others were dropped. Cite original pages; no unrelated community photos.

## 6. Records and Notion

- The rental workspace is a separate Notion workspace 「租房」 (user, 2026-12-02: "你建一个租房的notion仓库，在新工作空间里，把班车表发进去，以及你查的相关信息，我之后找房子都用这个工作空间").
  Its root page holds the original timetable spreadsheet, all 29 stops of routes A–G and the
  [D 线站点地图](https://app.notion.com/p/42ab1de635fb8191815ac6e20ec571c3) (approximate stops, not a walking-time source).
- Read and write it through the Notion connector, not the browser (user, 2026-12-02: "你为什么不能从插件的方式连notion呢？这样省token啊").
  The browser is only for what the connector cannot do, such as creating a new workspace.
- Record each unit with [references/listing-record.md](references/listing-record.md): upsert by listing ID or canonical
  URL, keep the verification history, keep rejected and expired units in an archive section, never revive a rented
  unit without fresh unit-specific evidence. The user's budget and criteria change only when the user changes them.
- When the user reports 租掉了: identify the unit from context, mark it RENTED_OR_REMOVED, refresh alternatives. If several
  units could be meant, mark the report ambiguous instead of guessing, and ask only when it matters.
- No scheduled monitor exists because this skill exists. Set one up only when the user asks.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| An ad says 独厨独卫 but the platform files it as 合租 (方舟园四村, 2026-12-01) | Agents post shared-flat rooms with whole-unit wording | Treat as shared until the landlord confirms a whole unit (gate 6) |
| A cheap 10 m² 合租 room reached the list (松乐苑 CNY 900, 2026-12-01) | Price ranked ahead of the housing-type rule | Apply the hard constraints before any ranking |
| A CNY 3,000 two-bedroom was suggested "split with a colleague" | Budget relaxed by per-person rent | Regular rent of the whole unit counts; it must be below the cap |
| Only D-line stops were searched | The first search fixed on the 08:10 and 08:25 D-line stops | Search all seven routes A–G |
| A rented unit came back (Wellcee 1795268740574168, 派米雷·乐都) | Re-found by a new search | Check the rejection ledger before reporting |
| Walking time quoted from a metro exit | Metro station confused with the shuttle stop | Measure to the official shuttle stop |

## Done means

- Every listed unit is a whole unit with regular rent below the current cap.
- Each has an open, exact original link and dated freshness evidence.
- Rented, expired, duplicate and unverifiable units are out.
- All eligible routes were searched; shift-only stops and coverage gaps are stated.
- Fees and extra costs are stated; vacancy and listing freshness are kept apart.
- Walking estimates say whether they are mapped or straight-line; nothing is invented.
- The Notion record is updated when the user asked for it.
