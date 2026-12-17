# Data quality findings

All coverage denominators refer to declared source cohorts. No next-game outcomes were used to select features, drop losses, fit models or report accuracy gains. Input distributions, missingness and correlations are development diagnostics only.

| Dataset | Validated size | Main limitations |
| --- | ---: | --- |
| NHL all-team UTC prefix | 591 games / 1,182 team rows | 32 initial-history rows missing (2.71%); no historical publication or starter announcements; prefix only |
| NBA player archives | 96,689 player-game rows / 3,692 games | Prior-minute missingness 5.61–6.06%; original minutes missing 17.9–19.3%; actual participant index is not a pregame roster |
| NFL QB/line features | 544 rows / 272 regular-season games | QB EPA missing 19.49%, prior line retention missing 11.76%; current source/metric vintages unverified |
| NFL injury archive | 6,215 rows / 1,459 GSIS players | 54.48% missing report status means unknown; provider modification/release dates are not original publication receipts |
| CFB team QB histories | 1,528 rows / 764 games | 4.91% initial missingness; no stable individual passer IDs; EPA/CPOE training vintage unverified |
| CBB efficiency | 12,480 rows / 6,240 games | 5.75% prior-efficiency missingness; 717 provider IDs are not verified historical D1 membership |
| CBB venue sample | 500 games | Venue IDs present, but 100% strict classifications unknown without dated authoritative affiliations |

All acquired historical publication completeness is zero. Event clocks are a separate dimension: aware starts are available for NHL, NBA, CBB and the new CFB join; the older CFB source is date-only. NFL trailing tables use source calendar days, while raw schedule date/time components allow explicitly documented aware joins. `timestamp_completeness.json` does not turn dates, report labels, release creation or HTTP Last-Modified into publication time.

Within validated cohorts, known duplicate/ordered-identity/pair/clock conflicts are rejected or explicitly quarantined. This is not independent proof of every upstream field's historical ownership. Indiana/UCLA and the two old CBB cases remain unresolved. Corrections in newly engineered features were material: NBA UTC timing, NHL attacking-net geometry and sparse rest, legitimate CFB sack-only appearances, and CBB fail-closed pair checks. Old versions and correction annotations remain available.

CFB targets include 753 provider-labeled regular FBS matchups and 11 playoff rows. These are separate scope strata; the 11 rows do not expand frozen V1 or justify a bowl model. CBB full archives include provider regular/postseason labels and lower-division opponents; missing historical division/venue evidence must be resolved before a scoped formal comparison.

Per-season/team/month/provider-venue/game-type/cutoff evidence and feature distributions are in `consolidated_v3/` and sport folders. Cold starts, sparse opponent histories, new players, DNP/missing-minute distinctions and unknown venue scope create systematic missingness. Source revision frequency is unknown from single captures; two injury documents are not a verified transition panel. Three-IQR flags do not automatically remove records, and input correlations are not predictive-value evidence.
