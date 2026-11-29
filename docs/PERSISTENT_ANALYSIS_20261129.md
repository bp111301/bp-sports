# Keep game analysis open while reading

A new score-feed timestamp triggered a full application rerun. Matchup dialogs were rendered only in the card's transient button branch, so that rerun dismissed them.

The selected analysis now lives in session state and is restored at the end of full app runs. Both the shared cards and the CBB compact/results entry point use this path. A non-dismissible Streamlit dialog has an explicit X control; outside taps and Escape cannot dismiss it. The X clears the selection before rerunning the board.

Score polling continues while reading, but defers full board repaints until the dialog closes. It retains the old consumed score version so the next poll can repaint the board. This also preserves the reader's scroll position. Saved payloads, probability calculations, grading, data paths and workflow schedules are unchanged.

Regression coverage checks all five sport entry points across multiple full reruns, explicit close without reopening, and deferred score-version consumption. The initial broad test run passed 263 tests; one frozen-pipeline test could not load the absent local `model/v4/frozen_bundle.joblib`. A subsequent targeted run passed all 11 matchup tests, including the additional deferred-refresh regression. The blocked frozen-bundle test then passed with the exact checked-in bundle fragments decoded into a separate temporary test directory; no repository model artifact was created or modified. Running unrestricted pytest collection also finds pre-existing duplicate `test_safety.py` module names in research directories; the standard application suite is `pytest tests`.
