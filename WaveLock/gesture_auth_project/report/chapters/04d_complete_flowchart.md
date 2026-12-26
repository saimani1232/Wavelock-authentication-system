## Proposed Complete Flowchart {#sec:flowchart}

@fig:end-to-end-flowchart combines registration (`gesture_capture.py`, left) and authentication (`gesture_auth.py`, right). The two programs share only the profile stored under `templates/<user>/`.

**Registration** (`gesture_capture.py:main`) runs in five steps:

1. **Username.** The name is normalised (`gesture_compare.py:normalize_username`).
2. **Face.** Five SFace embeddings are averaged and L2-normalised; the user may skip this step (`capture_face_enrollment_phase`).
3. **Gesture samples.** Five 3 s recordings are taken, each repeated if it has fewer than 10 hand frames (`record_one_sample`). From the third sample, a quality gate rejects samples whose mean DTW to the accepted ones exceeds 1.4 times their median pairwise distance. After three rejections a sample is accepted anyway, "to avoid blocking" (`validate_sample_quality`).
4. **Calibration.** The thresholds of @sec:proposed-design are calibrated, with warnings only for gestures without finger transitions or too close to a synthetic cohort gesture.
5. **Save.** All files are written to a staging folder that replaces the old profile in one step, so an interrupted save never corrupts a profile (`gesture_compare.py:save_registration`).

**Authentication** (`gesture_auth.py:evaluate_attempt`) records 3 s, keeping every frame for the face and the hand landmarks whenever a hand is visible:

1. **Frame check.** Fewer than 10 hand frames give `too_few_frames`.
2. **Face.** If a face is enrolled, it is verified over up to six frames of the same recording: the median cosine must reach 0.530 and a majority of frames must pass (`utils/face_auth.py:verify_face_over_frames`).
3. **Decision.** `gesture_compare.py:authenticate_with_details` evaluates the gesture gates (@eq:macro-rule) together with the anatomy, kinematic and face checks (@sec:decision-rule).
4. **Template aging.** After a grant, one template may be replaced under the guards of @sec:template-aging.

All checks are computed for every attempt and combined by a logical AND rather than as an early-exit cascade. The decision is the same, but the failure reason can name several failed checks at once.

![End-to-end flow of registration (`gesture_capture.py`) and authentication (`gesture_auth.py`), including the registration quality gate, the denial paths and the template-aging guards.](../figures/fig_end_to_end_flowchart.png){#fig:end-to-end-flowchart width=15.8cm}
