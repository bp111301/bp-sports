# Feature readiness matrix

A=readyforformalresearch;B=limitedresearchwithexplicitconstraints;C=futurecapture/evidenceneeded;D=ownerapproval/credential/licensing/paidaccess;E=rejected/unreliable/leakagerisk. Downloadabilityaloneisnoreadinessproof. **No new feature family receives unconditional historical PIT/Aqualification.**

| Sport | Family | Grade | Required constraints |
| --- | --- | --- | --- |
| NHL | complete prefix prior-game geometry/special-team exposure counts | B | Finite prefix coverage; proper attacking-net coordinates; no historical publication or x G claim |
| NHL | goalie ability/workload profiles with unknown/projected/confirmed API | B | Past-game raw goalie facts only; independent pre-cutoff receipt needed to select projected/confirmed, none empirically acquired |
| NHL | goalie projections/confirmations, current injury/scratch state | C | Future canonical timestamped announcements; never box-score actual starter proxy |
| NHL | third-party x G/GSAx and hockey R model/data use | D | Money Puck askslicense; independenthockey R dataset/model licenses/currentvintage unverified, no weights imported |
| NBA | prior-day player minute/shot/point/turnover history | B | Known canonical player-team roster at cutoff; full-day embargo; no original publication vintage proof; never select future actual participants |
| NBA | injury status and transitions | C | Future immutable reports with first-seen clocks and verified player-ID mapping; no fixed availability probabilities |
| NBA | replacement minute redistribution | B | Mechanical testable hypothesis using prior profiles and externally validated absent IDs; no causal impact/quality weights established |
| NBA | starting lineup / calibrated availability / replacement impact | C | Missing historical announcement clocks and same-cutoff source identity; actual minutes/starting status are not pregame observations |
| NFL | prior-game QB EPA/completion/sack/rush history | B | Earlier completed games and team QB aggregate, not known futurestarter; retrospective EPA model/vintage unknown |
| NFL | prior-two-game OL roster retention | B | PFR IDs linked within source only; trailing snapshots, not targetgame availability; underlying licensing rights unresolved |
| NFL | line injuries / confirmed QB / forecast weather | C | Timestamped pregame history absent; actualweather/actual starter fields excluded |
| CFB | schedule/classification/venue + prior observed-game gap/scoring history (known rest withheld) | B | Strict earlier-date construction; current retrospective schedule classification vintage incomplete; event dates only, exact kickoff completeness 0%; source-calendar reconstruction only; precise asof blocked |
| CFB | season aggregate EPA/roster/QB starters/weather in archive | E | No historical asof vintages; possible final-season/realized labels; excluded from feature builder |
| CFB | postseason optouts/portal/confirmed availability | C | No trustworthy pregame roster histories; bowls remain unsupported |
| CFB | CFBDauthenticated advanced acquisition | D | 401 authrequired; no key/paidauthorization |
| CFB | aware-schedule joined team QB prior 3 completion/dropback/sack counts | B | Exact team IDs joined, earlier UTC day only; publicationvintage absent; no stableindividualplayer ID/confirmedstarter |
| CFB | prior-game provider EPA/CPOE | B | Retrospective developmentdiagnostic only; provider expectationmodel trainingseason/version unknown, cannotclaim PIT estimate or formal independenttest |
| NFL | 2024 archived QB/OLinjuryreport/practice statuses with GSISIDs | B | 6215 rows,201 QB/1119 OL; date_modifiednotverifiedpublication; missingstatusunknown; noliveavailabilityprobabilitycalibration |
| CBB | prior-game team scoring/rest | B | sampled earlier-date reconstruction; incomplete schedules make rest a lower-information proxy, not exact official rest |
| CBB | venue consistency and neutral flag | B | provider IDs/flags retained; independent historical affiliation absent; strictclassunknown |
| CBB | player continuity | C | two incident box samples insufficient prior-player history or pregame roster evidence |
| CBB | opponent-adjusted efficiency | C | complete earlier opponent histories not acquired; do not call points mean adjusted efficiency |
| CBB | prior-day estimated possessions and unadjusted team efficiency | B | Full 2024 archive 6240 games; no historical publication clocks or confirmed full schedule/opponent histories; no adjusted-efficiency or player-roster claim |
| NHL | actual target box goalie as earlier confirmed starter | E | Explicitly forbidden; future announcement receipts needed |
| NBA | actual target minutes/participants as earlier roster or expected-minute inputs | E | Future participation may not define a pregame roster |
| NFL | postgame observed weather as an archived pregame forecast | E | 173 nonmissing actual temp/wind records have no forecast issuance receipts |
| CFB | final-season aggregates or future-starter labels as earlier feature evidence | E | Exclude future knowledge; EPA/CPOE version evidence remains unresolved |
| CBB | current arena affiliation as automatic historical true-neutral proof | E | Dated authoritative arena/event evidence required |

EPA/CPOEunknown-training-vintage and third-partyx G remain retrospective diagnostics, not approved historically PIT inputs. CFB frozen V 1 postseason scope staysunchanged. Unknownvenue/roster/confirmedstarter sources cannot be cleared by a new field name. Bfeatures can motivate separately approved development studies; formal validation requires a properly reserved cohort and verified source-time contract.
