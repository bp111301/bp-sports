# Liquid-glass dashboard — review build

This presentation-only update retains the simplified controls from PR #26, the current Streamlit theme and existing data paths. It is prepared for visual review and is not deployed.

## Appearance

Static blue and violet ambient lighting sits behind translucent navigation, softly highlighted game cards and season record tiles. Native controls keep their semantics and labels. Team badges, pick accents, scores, grade labels and matchup storyline comparisons remain readable. Floating menus and matchup dialogs use a darker glass treatment for text contrast.

Blur is restricted to the header, sport navigation and floating panels; repeated game cards have no backdrop blur. Phones use an 8px navigation blur. Reduced-transparency preferences receive solid panels; reduced motion disables card transitions; forced-colors mode restores system surfaces and selected-state outlines. No external assets, animation loops or JavaScript effects are added.

## Validation

- Full test suite: 240 passed.
- Chromium checks cover Overview, season records, five sport boards and their matchup dialogs at phone, iPad and desktop widths; controls/results checks additionally include 360px phones and 1024px tablets.
- Keyboard focus, reduced transparency, reduced motion, forced colors and the absence of per-card backdrop blur checked through browser computed styles.
- Review uses read-only saved feed snapshots. Freshness ages in screenshots describe those snapshots, not the current live feed.
- Screenshots and logs: `/workspace/bp-glass-evidence/`. Physical iOS Safari and GPU performance on older devices have not been independently measured.

No frozen models, saved forecasts, historical evaluations, grading, source data or workflow schedules are changed. UI revision and release marker identify the review build as `dashboard-liquid-glass-20261128`.
