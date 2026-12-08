# Modern Warfare Remastered mobile mapping

Ports the mobile routing guard and offline regressions from Achievement-Labs/achievement-labs PR #22, revision 955e708c9ef3827203ed808105ea74584e375924, into the standalone mobile repository. Since iOS 0.14.0 / Android 0.8.0 the reviewed mapping signatures live in the catalog repository's `mobile/rules.json` (`editions`), and the catalog build applies the route when it publishes `mobile/v2/`. The rules below are unchanged.

The generator accepts the complete legacy or corrected achievement ID set and checks ordered event signatures, service identity, properties and measurements. All 50 Xbox achievements become available only when every mapping passes. Changed or missing IDs, changed payload semantics and duplicate requests disable the whole title. Author-disabled titles and other edition guards remain blocked.

The source catalog, event templates, versions and official update endpoints are unchanged. The catalog repository's unit tests cover the routing rules. The iOS core tests check the published MWR title (50 recipes keyed by Xbox ID, rendered payload identity) against the release key. Tests use synthetic data and never submit Xbox telemetry.
