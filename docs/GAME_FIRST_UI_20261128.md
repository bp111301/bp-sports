# Game-first interface — review build

This follow-up takes selected layout ideas from the public Real Sports experience while retaining B.P. Sports branding, the glass theme and existing data paths. It is not deployed.

- Overview has visible Yesterday, Today and Tomorrow buttons. They update the existing Central-time date and view controls. Custom dates, sport/search/My teams, status counts and bounded Show more remain intact.
- Shared cards are more compact across Overview and all five Compact sport boards. Scores, saved picks, probabilities and grading text remain present; the redundant probability bar is hidden. The entire card remains a native accessible button.
- Matchup details keep the score above Summary, Stats and Story tabs. Summary includes the saved pick, probability, relevant model/availability warnings and a short matchup introduction. Stats includes verified comparisons, recent games, sources and any saved goalie reports. Story includes the existing recap for finals and the pregame storyline. Original prediction timestamp and identity remain visible.
- Detail sections reuse a single read-only validated context. Standalone preview renderers keep their existing combined presentation. No new data provider or live momentum claims are introduced.

Validation: 240 tests passed, including Central-time date shortcuts, original controls/pagination, saved-pick grades, all detail sections and one context load per dialog. Browser review covers phone/iPad/desktop cards and dialogs, daily/weekly navigation, date shortcuts, plus labeled synthetic upcoming/live/won/lost/final-awaiting-grading states. Evidence is under `/workspace/bp-game-first-evidence/`.

Review uses read-only saved feeds; source-age indicators in screenshots describe those snapshots. Physical iOS Safari is not independently tested. Model weights, saved forecasts, historical evaluations, grading and workflow schedules are unchanged. Release marker: `dashboard-game-first-20261128`.
