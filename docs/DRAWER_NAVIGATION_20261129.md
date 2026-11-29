# Slide-out navigation — review build

Implements the supplied screenshot direction while retaining B.P. Sports branding, the glass theme and existing forecast/data paths. Not deployed; prepared for visual review.

## Navigation

- Overview is removed from the sport navigation and application route. New sessions start on CFB; existing selections for any of the five sports remain selected. Legacy Overview sessions migrate to CFB, preserving bookmarked favorite teams.
- A three-line button at the top left opens a full-height drawer over the current page. Native Streamlit dialog behavior provides a backdrop, focus trap, Escape/outside/close-button dismissal. The panel slides from the left and honors reduced-motion settings.
- Season records, Results, Confidence and Research are separate menu destinations. Their previous tab row is absent. Reports render independently; selecting a sport or Back to games returns to the selected sport board. Sport links in record cards also return to game boards correctly.
- About and model information plus prediction/score-update explanations move into the drawer. My teams stays directly accessible. There is no duplicate About & help menu.
- Saved picks, scores, compact/detailed views, date controls, favorites and matchup Summary/Stats/Story dialogs remain available. Internal shared report/data helpers retain compatibility for regression checks; no Overview page is exposed to users.

## Validation

245 tests passed, including routing to each report, preservation of selected sport and favorites, migration of old sessions, daily/weekly results, all five sport boards and existing model/data safeguards. Browser checks cover 360/390px phones, 768/1024px iPads and 1280px desktop, including keyboard opening, Escape/outside dismissal, report navigation, board return and each sport’s Stats/Story dialogs. Layout checks include clipped cards/records and horizontal page overflow. A separate reduced-motion/focus-return check uses a short phone viewport.

Review uses read-only source snapshots under `/workspace/bp-drawer-evidence/`; screenshot freshness ages refer to those snapshots. Physical iOS Safari has not been independently tested. Model weights, saved forecasts, historical evaluations, grading and workflow schedules are unchanged. UI release marker: `dashboard-drawer-navigation-20261129`.
