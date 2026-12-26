## Proposed Complete Flowchart {#sec:flowchart-s2}

@fig:s2-sign-in-flow shows the complete sign-in as implemented in `gesture_auth.py:main` (desktop) and `web_backend/service.py` (web application, and the mobile application through `mobile/py/mobile_core.py`). The three front ends follow the same order and the same rules.

![Complete sign-in flow after the second semester: lockout check, liveness challenge bound to the enrolled face, start-when-ready recording, trim and normalisation, face check, the decision rule of @fig:s2-decision-logic, and the consequences of the decision for the attempt limit, the owner window and template aging.](../figures_s2/fig_s2_sign_in_flow.png){#fig:s2-sign-in-flow width=15.8cm}

The flow has seven steps.

1. **Profile and lockout.** The user chooses the profile. If the account is locked (@eq:lockout), the remaining time is shown and nothing else happens.
2. **Liveness challenge.** The random challenge of @tbl:s2-challenge runs for at most 12 s. A timeout, a missing face or a face that is not the enrolled face ends the attempt as a failure, which counts towards the lockout.
3. **Ready to record.** The user starts the recording within 20 s. If they do not, the challenge expires without counting as a failure.
4. **Recording.** The gesture is recorded for 3 s. With fewer than 10 hand frames, the recording is not evaluated, not counted, and the user records again.
5. **Preparation.** The recording is trimmed by the profile's trim method, normalised by its pose method and resampled to 60 frames. The wrist path and the kinematic sequence are derived from the same trimmed recording.
6. **Face and decision.** If a face is enrolled, the face check of @eq:face-majority runs over six frames of the recording. The decision rule of @fig:s2-decision-logic then combines the gesture gates with the anatomy, kinematic (Standard profiles) and face results.
7. **Consequences.** A granted attempt resets the failure counter, opens the 600 s owner window and may update one template under the conditions of @sec:template-aging-s2. A denied attempt increases the failure counter, and the fifth failure in a row locks the account. Only the decision and the attempt count are shown unless developer mode is on.

Registration follows @fig:s2-registration-flow. Its result, the profile of @fig:s2-profile-storage, is the only input that the sign-in flow reads apart from the camera. The aging and attempt files are the only outputs it writes.

The automated tests run this flow with simulated input, including granted and denied attempts, the lockout, failed and passed liveness challenges and the owner check (@sec:experimental-setup). Only the genuine-acceptance and zero-effort branches have been measured with real recordings (@sec:quantitative-results-s2). The branches that a presentation attack would take, such as a photograph held up during the challenge, have not been tested with real artefacts.
