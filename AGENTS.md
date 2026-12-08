# Project instructions

## Data.json ordering — explicit user requirement

- All game/title blocks must appear ABOVE `SupportedTitleIDs` in every working and live Events/Data.json file.
- Keep `SupportedTitleIDs` as the final top-level property. Never append a title below it.
- After every Data.json edit or generation, verify that `SupportedTitleIDs` is last and that zero numeric title keys occur below it before publishing.
- Reordering must preserve every title block, achievement mapping, metadata value, and supported ID. Back up the affected files and preserve unrelated user edits.
- Apply this rule to scripts that generate or update Data.json as well as direct edits. Existing preparation scripts may append keys; do not assume they satisfy this rule.

## Event testing templates — explicit user requirement

- Use a standalone Events/<titleId>.json template for every test title, following the existing ordinary replacement flow.
- Do not generate RawBody or TemplateReplacement operations or embed full templates in achievement recipes.
- Keep test patterns simple. Exclude randomized multi-stat patterns involving map IDs, kills, mission scores, time played, multipliers and LDAP timestamps.
- Preserve preexisting unrelated title recipes when enforcing these rules on new testing work.

## Repository routing

Android and iOS app updates come from `Achievement-Labs/achievement-labs-mobile`. From Android 0.8.0 / iOS 0.14.0 the apps ship no event data: they read only the signed per-title feed (`mobile/v2/`) from `Achievement-Labs/achievement-labs-catalog` Pages, verify it with the catalog's public key, and download a title's recipes when it is opened. Mobile-only rules (blocked editions, reviewed edition ID routes) live in that repository's `mobile/rules.json`. Never bundle event templates or recipes in an app again; `mobile/tools/prepare_catalogue.py` stages only packs, hubs and totals. Released 0.7.x / 0.13.x clients still read the catalog's `mobile/catalogue.json` additions feed; keep it published until they update. Existing released clients continue using the legacy `Achievement-Labs/achievement-labs` mobile-event-feed until they install a bridge release; keep that publisher running. Never point an official build's update feed at a fork.

Keep raw build inputs, personal profiles, custom keyvaults and account secrets excluded from Git/releases, and never print signing values.
