# Square corners and tighter mobile spacing — review build

Presentation-only follow-up to the phone screenshot. Not deployed; ready for visual review after validation.

- Square 90-degree corners on headers, sport/view selectors, game cards and badges, report tiles, buttons, dropdowns, expanders, dialogs and the slide-out menu. Native radio indicators remain recognizable controls.
- Compact/Detailed keeps the same native radio control and values, with the redundant visible View label collapsed. Touch targets remain at least 44px for menu/navigation/preferences controls.
- The compact board heading drops the eyebrow and repeated tagline. Mobile header padding, vertical stack gaps and caption spacing are reduced. Streamlit’s negative caption/markdown margins are reset where necessary so labels and cards do not overlap.
- Glass colors, team accents, the drawer, date/filter controls, saved-pick information and Summary/Stats/Story remain intact.

## Measurements and checks

With identical read-only NFL feed snapshots, the first game card moved from y=622.7 to 465.1 at 360px, from y=600.3 to 442.7 at 390px, and from y=622.0 to 550.8 at 768px: approximately 158px saved on phones and 71px on an iPad-width viewport. Sampled NFL card height is unchanged at 261.4px; no game information was removed. Menu, sport and My teams targets remain at least 44px tall.

The existing full suite passed: 245 tests. Chromium layout checks cover phone, iPad and desktop widths, all five boards and matchup dialogs, drawer/report navigation, square-corner computed styles, overlaps and horizontal overflow. Evidence is in `/workspace/bp-square-evidence/`. Screenshots use saved feed snapshots; their source-age indicators are not a measurement of today’s live feed. Physical iOS Safari remains unverified.

No model weights, saved forecasts, historical evaluations, grading rules, data paths or workflow schedules are changed. Release marker: `dashboard-square-layout-20261129`.
