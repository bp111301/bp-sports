# Unified matchup analysis — review build

Summary, Stats and Story are replaced by one continuous Game analysis dialog shared by all five sports. This change is prepared for review and is not deployed.

## Reading experience

The matchup, score/status, saved pick/probability and grade remain at the top. Existing NFL availability, CFB confidence, NHL audit and NBA baseline disclosures are retained. A verified final-game recap appears before the explicitly labeled pregame analysis. The full storyline and comparison table are visible together; recent-game logs, sources and probability explanations remain expandable below.

The storyline now describes the season scoring-margin contrast, how each side’s scoring meets the other’s allowance, recent scored results and their margin change versus the season, latest games, close finishes, shared recent opponents, checked previous meetings, scoring ranges and benchmarks to follow. Sections adapt to the available evidence; sparse data stays explicit. No player news, rankings, motivation or tactical claims are invented.

## Evidence boundaries

The new pure presentation helper never loads a model, generates probabilities or writes any data. Recent samples are capped at five earlier-date games. Future/target/cutoff-day rows, invalid scores, duplicate identities and team mismatches are excluded. Outcomes are recomputed from verified score pairs for narrative and table consistency. Previous meetings are checked against the same cutoff and target teams, limited to the available three-game window. NFL/CFB close finishes use an explicit margin of eight points or fewer; NBA/CBB use five; NHL uses one goal. Those are descriptive groupings, not model inputs or clutch ratings.

Recent-versus-season comparisons share overlapping samples and face different opponents. They are described as observed result patterns, not new predictions. Postgame fields do not change the pregame storyline. Saved pick/probability and grading behavior are unchanged. All sections reuse one context read; no new source/API/dependency or workflow schedule is introduced.

## Validation

259 tests passed, including new arithmetic, reversal/equality wording, close-margin boundaries for all five sports, shared-opponent scores/dates, score/identity/cutoff validation, sparse samples, table consistency and immutable inputs. Existing model and grading safeguards remain covered. Chromium checks cover all five unified dialogs at 360/390/768/1024/1280px, including narrative/table scrolling and absence of old tabs, clipping and horizontal overflow. Separate labeled synthetic scenarios exercise upcoming/live/won/lost/final-awaiting-grading behavior and recap boundaries.

Screenshots, text samples and logs: `/workspace/bp-analysis-evidence/`. Review uses read-only source snapshots; screenshot source ages are not live refresh measurements. Physical iOS Safari is unverified. Frozen weights, saved forecasts, historical evaluations, grading rules and workflow schedules are unchanged. Release marker: `dashboard-unified-analysis-20261129`.
