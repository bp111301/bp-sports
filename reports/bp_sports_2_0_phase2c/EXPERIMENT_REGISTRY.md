# Finite experiment registry

Every meaningful experiment, including unfavorable results, is retained in the sport result files and evidence/consolidated_v1/model_comparisons.json. Modes raw/calibrated are reported separately; they are not independent datasets. Protocol snapshots record hypotheses/splits before fitting. NHL additionally retains event-level constant/logistic/nonlinear shot comparisons.

Canonical attempts: NHL v4; NBA v3; NFL/CFB run_v2; CBB physical v2 with unchanged logical protocol v1; capture normalized store v2 and final_validation_v3. Earlier failed/partial attempts and integrity corrections are retained and annotated. These corrections are development reruns, not untouched qualification.

NHL retained pandas helper failures and then added a source-age guard across learner boundaries. NBA interrupted preprocessing before fits, strengthened embargo and population shrinkage, and retained source/protocol versions. Football corrected a canceled 0–0 source event entering rating history as a draw. CBB fixed an output helper after its first fits; model settings/splits were unchanged. Capture corrected raw provider ID representation in a new store using cached payloads. No unfavorable scientific experiment was deleted or tuned away.
