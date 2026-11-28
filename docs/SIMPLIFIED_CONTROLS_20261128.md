# Simplified dashboard controls — November 28, 2026

- Removed the manual Refresh button; the existing five-second fragment and 60-second score cache continue checking automatically and rerun the app when the saved score timestamp changes. Kept score freshness and delayed/partial-source warnings.
- Removed the sports-desk banner and administrative totals from Season records. The sport records now lead that section.
- Split the duplicate menu into My teams and About & help. Favorites retain their existing query-string persistence and filtering. Sport navigation appears once in the main row.
- Moved weekly results into Overview → Results, alongside Daily. The existing weekly renderer and original/latest pick views are preserved; weekly data is only requested when selected.
- On phones, the score indicator has its own row so both popover labels remain readable. Retained model explanations and automatic-update timing under help.

Verification: full suite 240 passed, including the automatic score-rerun/cache regression and the moved weekly-results navigation. Chromium phone/iPad checks cover Overview, both popovers, records and Daily/Weekly results. Frozen model weights, saved forecasts, historical evaluations, grading and workflow schedules are unchanged.
