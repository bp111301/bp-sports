# Data provider registry

Each entry is a bounded provider/sport evaluation, not an endorsement or commercial license. All standard fields and original evidence paths are retained in evidence/consolidated_v3/provider_inventory.json/CSV. “Not established” means unverified; HTTP 200 and code licenses alone do not authorize data redistribution.

| Provider | Sports | Access/classification | Features / actual scope |
| --- | --- | --- | --- |
| Official NHL | ['NHL'] | Accepted with limitations | Official shot geometry/unblocked attempts/manpower counts; canonicalgoalieperformance; prefixschedule rest / 2024–25 UTCseasonprefix 591 games across 32 teams; plus 82 SEAfull seasonpilot with 38 overlap =>635 unique 2 Bsourcegames |
| Money Puck | ['NHL'] | Requires approval or paid access | x G,shotquality,GSAx / not acquired |
| Natural Stat Trick | ['NHL'] | Rejected | x G,scoringchances,5 v 5 / not acquired |
| Hockey Reference | ['NHL'] | Rejected | historical team/playerstats / not acquired |
| hockey R independent x G project | ['NHL'] | Research only | Published independentx G model documentation; estimatedshotx G advertised / Documentation example loads 2011:2022; no new datasetvalidated |
| Sports Dataverse hoop R ESPN player archives | ['NBA'] | Accepted with limitations | Past player minutes/shots/points/turnovers, prior-day profiles / 2022–23 through 2024–25 sampled player archive; current 2026-12-16 injury reports where applicable |
| ESPN public summary and team catalog | ['NBA'] | Accepted with limitations | Authoritative provider athlete/team IDs and past box scores / 2022–23 through 2024–25 sampled player archive; current 2026-12-16 injury reports where applicable |
| Official NBA injury reports | ['NBA'] | Research only | Two timestamp-labeled injury-report PDF observations / 2022–23 through 2024–25 sampled player archive; current 2026-12-16 injury reports where applicable |
| NBA Stats | ['NBA'] | Unavailable | Player minutes/rotation/impact endpoint candidate / 2022–23 through 2024–25 sampled player archive; current 2026-12-16 injury reports where applicable |
| PBP Stats | ['NBA'] | Unavailable | Public lineup/on-off candidate / 2022–23 through 2024–25 sampled player archive; current 2026-12-16 injury reports where applicable |
| Basketball Reference | ['NBA'] | Rejected | Historical player/lineup archive candidate / 2022–23 through 2024–25 sampled player archive; current 2026-12-16 injury reports where applicable |
| nflverse/nflfast R | ['NFL'] | Research only | QB passing/rushing EPA, completion/sack rates; stable GSIS player identifiers; PFR OL snap identities; schedules/rest/venue/weather observations;2024 injury/practice statuses 6215 rows with GSISIDs / 2024 acquired; schedule 1999 onward observed |
| sportsdataverse/cfbfast R archive | ['CFB'] | Research only | Schedule/venue/ordered IDs/classification; aggregate efficiency/roster fields unverified and excluded from pregame model inputs; NEW 2951 passing rows with EPA/CPOE/counts,3801 aware-schedule rows, validated 764 targetgames / 2024 passing/schedules sampled and engineered; prior cached 2015–25 research unchanged |
| ESPN college football official event API | ['CFB'] | Research only | Authoritative event-team orientation and event state; no resolution of old feature ownership / one disputed event current snapshot |
| College Football Data | ['CFB'] | Requires approval or paid access | Potential play-by-play/QB/recruiting/roster; not acquired without required authorized API key / not established through authorized access |
| ESPN public event API | ['CBB'] | Research only | schedule/event IDs/venue IDs/neutral flag/conference flag/final scores/player box IDs / 2024-11 and 2025-11 sampled dates |
| NCAA scoreboard via Henry GD open-source mirror | ['CBB'] | Research only | official-NCAA-derived scoreboard sample / 2024-11-25 sample |
| Bart Torvik | ['CBB'] | Rejected | opponent-adjusted efficiencies/time-machine/roster potential / not established |
| Sports Reference CBB | ['CBB'] | Unavailable | historical schedules/boxes/player histories potential / not established |
| Official NCAA direct | ['CBB'] | Research only | official schedules/boxes potential / not established |
| Sports Dataverse ESPN CBB team-box archives | ['CBB'] | Accepted with limitations | Full 2024 season archived team-game scores/FGA/FTA/OREB/TOV/opponent IDs, inferred possessions and earlier-day efficiency / 2023-11-06 through 2024-04-09,6240 games/12480 teamrows,717 providerteam IDs |

Official URL s, formats, requirements, free/paid status, licensing/redistribution, rate limits, update cadence, publication/revision behavior, identity mapping, reliability, complexity and live suitability are machine-readable. Source access probes and payload hashes identify what was actually inspected or downloaded. A provider’s advertised full archive is not counted as acquired coverage.
