# 0003. eDeng is MPL-2.0

- Status: Accepted, in progress (eDeng PR #146)
- Date: 2026-12-19
- Applies to: eDeng, and repositories that ship eDeng

## Decision

eDeng's engine, normalizer, test kit and English crates move from GPL-3.0-or-later to MPL-2.0 only, with no GPL dual
licence. `edeng-kmr` stays GPL-3.0-or-later until the clean Kurmanji pack replaces its data (eDeng#78). This
replaces the earlier plan in .github#42 and .github#15 of GPL-3.0-or-later with a GPL section 7 App Store permission.

## Why

MPL-2.0 is file-level copyleft: changes to eDeng's own files stay open, and an app can link eDeng and ship through the
App Store without a special permission. A GPL section 7 permission was the alternative. It needs every contributor's
agreement and a lawyer's wording, and other GPL code linked into the same app would still block the App Store. Only
the maintainer and Renovate have committed to eDeng, so the change can be made now.

## Rules

- New eDeng crates are MPL-2.0 unless a decision record says otherwise.
- Crates that ship in an App Store build depend only on permissive or MPL-2.0 crates. Checked by `org-policy.yaml`
  with `permissive-only: true`.
- eDeng's CLA must name the new licence before outside contributions are merged (CLA.md still says GPL).

## Open questions

- Wording of the new CLA version, and whether it needs an AI-disclosure line (.github#47).
- dengjen itself is GPL-3.0-or-later. Whether its App Store build is relicensed or gets a permission is still open
  (.github#15, .github#28, .github#44).
