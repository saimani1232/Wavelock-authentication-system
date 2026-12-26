### Face anchor {#sec:face-anchor}

The face check confirms that the person performing the gesture is the enrolled user. Faces are found by the OpenCV YuNet detector [@wu2023yunet] with a score threshold of 0.70, a non-maximum-suppression threshold of 0.30 and the CPU back-end (`utils/face_auth.py:get_face_detector`). The largest detected face with a confidence of at least 0.70 is selected (`detect_primary_face`). It is aligned and cropped by the SFace recogniser [@zhong2021sface] (a 112 × 112 chip according to the source comment) and mapped to a 128-dimensional embedding (`extract_face_embedding`). At registration, five embeddings are averaged and normalised to unit length (`gesture_capture.py:capture_face_enrollment_phase`).

A live face is compared with the enrolled embedding by cosine similarity $s$, computed by SFace's `match` function. The score is mapped to a decision and a confidence in three tiers (`utils/face_auth.py:classify_face_score`), with $\theta_F = 0.530$:

$$
c_F(s) = \begin{cases}
0.60 + 0.40\,\operatorname{clip}\!\left(\dfrac{s-\theta_F}{0.78-\theta_F},0,1\right) & s \ge \theta_F \quad\text{(match)}\\
0.35 + 0.15\,\dfrac{s-0.400}{\theta_F-0.400} & 0.400 \le s < \theta_F \quad\text{(look-alike)}\\
\min\!\left(0.35,\ 0.35\,\dfrac{\max(0,s)}{0.400}\right) & s < 0.400 \quad\text{(stranger)}
\end{cases}
$$ {#eq:face-tiers}

Here $c_F$ is the face confidence, $\theta_F = 0.530$ the match threshold, and $\operatorname{clip}(x, 0, 1)$ limits $x$ to the interval from 0 to 1. Only the first tier is a match; look-alike and stranger faces are rejected. The source comments explain the thresholds. 0.363 is the "OpenCV Model Zoo baseline for unrelated strangers"; the code defines it but does not use it. 0.530 is the "enforced operational threshold to reject sibling presentation attacks". 0.400 is a "floor for detecting familial/lookalike facial correlations". The upper anchor 0.78 has no stated reason. @fig:face-zones shows the mapping.

![Mapping from SFace cosine similarity to face decision and confidence (`utils/face_auth.py:classify_face_score`). Below 0.400: stranger zone, rejected; 0.400 to 0.530: look-alike zone, rejected; from 0.530: match zone, accepted; mapped confidence reaches 1.0 at 0.78. Also marked: the soft-consensus minimum raw cosine (0.70) and the template-aging guard (confidence 0.70, cosine ≈ 0.59).](../figures/fig_face_score_zones.png){#fig:face-zones width=15.8cm}

During an attempt the face is not judged from a single frame. Up to six frames are taken at even spacing from the 3 s recording, and each frame with a detected face is scored. With $n_F$ such frames and median score $\tilde s$, the attempt matches if

$$
\tilde s \ge \theta_F \text{ and } \bigl|\{j : s_j \ge \theta_F\}\bigr| \ge \lceil n_F/2 \rceil
$$ {#eq:face-attempt}

where $s_j$ is the cosine similarity of frame $j$ (`utils/face_auth.py:verify_face_over_frames`). The docstring gives the reason: "one lucky frame cannot unlock and one occluded frame cannot lock out". Failures are reported as `impostor_face_identity`, `lookalike_sibling_detected`, `no_face_detected` or, when the median passes but the majority does not, `unstable_face_match`. In idle mode a face box is also drawn every 0.25 s, but only for display. The check is throttled because it "runs two DNNs; doing it every frame starves the camera loop" (`gesture_auth.py`).

### Hand anthropometrics {#sec:anthropometrics}

The gesture gates accept anyone who reproduces the motion. The anthropometric check compares the *shape* of the hand instead. Five ratios are computed per frame, all relative to the palm length $L = \lVert p_9 - p_0 \rVert$ (`utils/anthropometrics.py:extract_frame_bone_ratios`, @fig:hand-ratios):

$$
\mathbf r = \frac{1}{L}\Bigl(\lVert p_{17}-p_5\rVert,\ \lVert p_5-p_0\rVert,\ \lVert p_{17}-p_0\rVert,\ \lVert p_8-p_5\rVert,\ \lVert p_5-p_2\rVert\Bigr)
$$ {#eq:ratios}

Here $p_i$ is landmark $i$ (@fig:landmark-map) and $\mathbf r$ the vector of the five ratios. The five ratios are palm width, index diagonal, pinky diagonal, index length and thumb-to-index span. Per the module docstring, they were chosen from "the rigid metacarpal palm plate (which does not bend or curl)", to stay stable across open hands, fists and in-air writing. Because they are ratios, they are unaffected by the scaling of pose normalisation. The signature of a gesture is the per-ratio median over all frames.

![The five anthropometric ratios on a schematic hand (idealised landmark positions from `cohort_library.py`): each coloured segment is divided by the palm length $L$ (dotted).](../figures/fig_hand_ratios.png){#fig:hand-ratios width=11cm}

At registration, the baseline $\bar{\mathbf r}$ is the mean of the five template signatures $\mathbf r^{(1)}, \dots, \mathbf r^{(5)}$. The tolerance follows from their largest relative deviation (`calibrate_anthropometric_profile`):

$$
\tau_A = \min\Bigl(0.25,\ \max\bigl(0.12,\ 1.6\,\max_{k,i} \tfrac{|r^{(k)}_i - \bar r_i|}{\bar r_i}\bigr)\Bigr)
$$ {#eq:anthro-tol}

Here $i = 1,\dots,5$ indexes the ratios and $\tau_A$ is the anatomy tolerance. A live signature $\mathbf r$ with relative deviations $\varepsilon_i = |r_i - \bar r_i| / \bar r_i$ matches if both the mean deviation and the per-feature count pass (`compare_anthropometric_signatures`):

$$
\bar\varepsilon \le \tau_A \ \ \wedge\ \ \bigl|\{i : \varepsilon_i \le 2.2\,\tau_A\}\bigr| \ge 4,
\qquad c_A = \max\Bigl(0,\ 1 - \frac{\bar\varepsilon}{1.6\,\tau_A}\Bigr)
$$ {#eq:anthro-match}

Here $\bar\varepsilon$ is the mean of the five deviations and $c_A$ the anatomy confidence. The 4-of-5 rule "prevents a single momentary tracking glitch on one landmark from killing authentic sessions" (source comment). The floor of 0.12 is a "safe floor for dynamic gestures". The values 1.6 and 2.2 were set during development and have no recorded derivation. The factor 1.6 widens the largest deviation of an enrolment ratio from the enrolment mean to leave room for live variation, since the hand's angle and distance change the projected 2-D lengths slightly; the same factor sets the deviation at which the confidence reaches zero. The per-feature allowance of $2.2\,\tau_A$ lets a single ratio deviate more than the mean limit, consistent with the 4-of-5 rule. The synthetic audit showed that the rule as a whole is too lenient (@sec:benchmark-results).

For profile `res`, the baseline is (0.4825, 0.9931, 0.7951, 0.8974, 0.5138) and $\tau_A$ is the floor, 0.12. In a leave-one-out check on its five real enrolment samples, no ratio deviated by more than 4.9% from the mean of the other four (MEASURED; notes/results/far_audit_2026-10-02.md).

### Kinematics {#sec:kinematics}

The kinematic check compares *how* the hand moves. The design rests on the minimum-jerk model of human motor control cited in the module docstring [@flash1985coordination]. In that model, well-practised movements show smooth, bell-shaped velocity profiles, while an observer imitating a gesture "hesitates and makes subconscious micro-corrections". The input is the smoothed kinematic sequence (@sec:preprocessing). Older profiles without a `method` tag instead use the 60-frame pose template; this is the legacy path (`gesture_compare.py:authenticate_with_details`).

From the mean speed of the four fingertips (landmarks 8, 12, 16, 20),

$$
v_t = \frac14 \sum_{f\in\{8,12,16,20\}} \lVert p_{f,t+1} - p_{f,t}\rVert, \qquad
J = \operatorname{mean}_t \bigl|\Delta^2 v_t\bigr|
$$ {#eq:velocity-jerk}

where $p_{f,t}$ is the position of fingertip $f$ in frame $t$, $v_t$ the mean fingertip speed, $\Delta^2 v_t$ its second difference and $J$ the jerk. Four features are derived (`utils/kinematics.py:extract_kinematic_signature`):

- **Rhythm** $\mathbf h$: the speed profile split into ten bins and normalised to sum 1.
- **Jerk** $J$: the mean absolute second difference of the speed.
- **Peak phase** $\psi$: the relative time of maximum speed.
- **Dwell** $\omega$: the longest run of speed samples below $0.2\,\bar v$, where $\bar v$ is the mean speed, inside samples 10-49. The dwell targets "pause-to-recall" hesitations "not caught by jerk alone" (docstring of `extract_mid_gesture_dwell`).

At registration, the rhythm tolerance is $\tau_K = \min(0.55, \max(0.35, 1.6\,\max_k \lVert \mathbf h^{(k)} - \bar{\mathbf h} \rVert))$, where $\mathbf h^{(k)}$ is the rhythm of enrolment sample $k$ and $\bar{\mathbf h}$ the mean rhythm. The allowed dwell is $\omega_{\mathrm{allow}} = \max(5, \omega_{\max} + 3)$ frames, where $\omega_{\max}$ is the longest dwell among the enrolment samples (`calibrate_kinematic_profile`). A live attempt matches if all four conditions hold (`compare_kinematic_signatures`):

$$
\lVert \mathbf{h} - \bar{\mathbf h}\rVert \le \tau_K \ \wedge\ \frac{J}{\bar J} \le 1.75 \ \wedge\ |\psi - \bar\psi| \le 0.40 \ \wedge\ \omega \le \omega_{\mathrm{allow}}
$$ {#eq:kin-match}

Here $\mathbf h$, $J$, $\psi$ and $\omega$ belong to the live attempt, $\bar{\mathbf h}$, $\bar J$ and $\bar\psi$ are the means over the enrolment samples, and $\tau_K$ is the rhythm tolerance. The kinematic confidence is $c_K = \operatorname{clip}(0.45\,c_R + 0.30\,c_J + 0.25\,c_D, 0, 1)$, built from linear sub-scores for rhythm ($c_R$), jerk ($c_J$) and dwell ($c_D$). The phase condition affects only the decision, not $c_K$. The limits 1.75 and 0.40 were set during development and have no recorded derivation. A live attempt may be up to 75% jerkier than the enrolment mean, which tolerates ordinary variation while rejecting the start-stop motion of someone imitating an unfamiliar gesture, as simulated by the jerky cohort (@tbl:bench-hand). The phase limit allows the speed peak to move by up to 40% of the gesture duration, so only attempts whose fastest part falls in a clearly different place are rejected. For profile `res`, $\tau_K = 0.35$ (floor) and the allowed dwell is 24 frames.

@fig:velocity-profile contrasts a genuine `res` sample with a synthetic "jerky" impostor from the benchmark generator. The impostor's jerk ratio of 2.01 exceeds the limit, so the kinematic check rejects it.

![Mean fingertip speed of enrolment sample 1 of profile res (genuine) and of a benchmark "jerky" impostor generated from the same sample (SIMULATED: `evaluate_biometric_security.generate_jerky_kinematic_impostors`, seed 303, which also rescales the hand and inserts frame freezes). Both are scored with the kinematic profile calibrated from the pose templates, as in the benchmark. The impostor's jerk ratio of 2.01 exceeds the 1.75 limit and fails the kinematic check; the genuine sample's ratio is 0.87.](../figures/fig_velocity_profile.png){#fig:velocity-profile width=15.8cm}

### Decision rule, soft consensus and the legacy path {#sec:decision-rule}

The final decision combines the gesture gates of @eq:macro-rule with the identity checks (`gesture_compare.py:authenticate_with_details`). @lst:decision shows the core of this step.

```{#lst:decision .python caption="Identity decision in gesture_compare.py:authenticate_with_details"}
    # Combined Biometric Identity Verification:
    passes_biometric = anthro_match and kin_match
    biometric_fused_score = 0.60 * anthro_conf + 0.40 * kin_conf

    # Multimodal Soft Consensus: a strongly verified face (RAW cosine, not
    # the mapped confidence) with fluent kinematics may admit borderline
    # hand anatomy, e.g. in-air signatures where posture inflates one ratio.
    face_cosine = (face_details or {}).get("score")
    soft_consensus_used = False
    if (not passes_biometric and kin_match
            and anthro_conf >= SOFT_CONSENSUS_MIN_ANTHRO_CONFIDENCE
            and face_match is True
            and face_cosine is not None
            and face_cosine >= SOFT_CONSENSUS_MIN_FACE_COSINE
            and biometric_fused_score >= SOFT_CONSENSUS_MIN_BIOMETRIC_SCORE):
        passes_biometric = True
        soft_consensus_used = True

    # Multimodal Identity Consensus:
    face_ok = True if face_match is None else bool(face_match)
    passes_multimodal = face_ok and passes_biometric
```

Access is granted if and only if

$$
\text{grant} = \bigl(\exists\, i:\ \text{template } i \text{ passes @eq:macro-rule}\bigr)\ \wedge\ \text{face}_{ok}\ \wedge\ \bigl(\text{anatomy} \wedge \text{kinematics}\ \vee\ \text{soft consensus}\bigr)
$$ {#eq:grant}

Here $	ext{face}_{ok}$ means that the face check of @sec:face-anchor passed or that no face is enrolled, and anatomy and kinematics stand for the checks of @eq:anthro-match and @eq:kin-match.

**Soft consensus.** A failed anatomy check is overridden when all of the following hold:
- kinematics pass;
- anatomy confidence is at least 0.35;
- the face matched with a *raw* cosine of at least 0.70;
- the hand-biometric score $S_{\mathrm{bio}} = 0.60\,c_A + 0.40\,c_K$ is at least 0.50.

A failed kinematic check is never overridden. The reason given in @lst:decision is in-air signatures, "where posture inflates one ratio". The self-test `test_wavelock.py:test_face_reasons_and_soft_consensus` confirms that a cosine of 0.62 cannot trigger it and 0.75 can.

**Legacy path.** When no face is enrolled, `face_match` is `None` and the face is treated as passed; soft consensus can then never apply.

**Multimodal score.** The code also computes a multimodal score: $0.40\,c_F + 0.35\,S_{\mathrm{macro}} + 0.25\,B$ with a face, and $0.60\,S_{\mathrm{macro}} + 0.40\,B$ without (@fig:fusion-weights). It is returned for display but does not affect @eq:grant.

The failure reason joins every failed condition with `_and_` (@tbl:failure-reasons). Gate names appear only when no template passed; identity reasons are always appended.

| Reason string | Produced by | Condition |
|---|---|---|
| `too_few_frames` | `gesture_auth.py:evaluate_attempt` | fewer than 10 hand frames recorded |
| `distance` | `authenticate_with_details` | G1 fails on the closest template |
| `finger_state`, `segment_mismatch` | `authenticate_with_details` | G2 and G4 both fail |
| `transition_order` | `authenticate_with_details` | G3 fails |
| `trajectory` | `authenticate_with_details` | wrist-path gate fails |
| `low_confidence` | `authenticate_with_details` | $S_{\mathrm{macro}} < 0.55$ |
| `impostor_face_identity` | `utils/face_auth.py` | face cosine below 0.400 |
| `lookalike_sibling_detected` | `utils/face_auth.py` | face cosine in [0.400, 0.530) |
| `no_face_detected` | `utils/face_auth.py` | no face in the sampled frames |
| `unstable_face_match` | `utils/face_auth.py` | median passes, majority of frames does not |
| `impostor_hand_morphology` | `authenticate_with_details` | anatomy fails without soft consensus |
| `impostor_kinematic_dynamics` | `authenticate_with_details` | kinematics fail |

: Failure-reason strings reported by WaveLock and the conditions that produce them. {#tbl:failure-reasons}

### Adaptive template aging {#sec:template-aging}

Template aging addresses "temporal drift in biomechanics": a user's gesture changes slowly over time (docstring of `gesture_compare.py:update_templates_if_high_confidence`). It runs only after a granted attempt (`gesture_auth.py:main`) and only if every guard holds. The guards are strict because they prevent "impostor template poisoning attacks" (docstring):

$$
\text{face}_{ok}^{A} \ \wedge\ \text{anatomy} \wedge c_A \ge 0.85 \ \wedge\ \text{kinematics} \wedge c_K \ge 0.65 \ \wedge\ D_{\mathrm{best}} \le 0.70\,\theta
$$ {#eq:aging}

where $\text{face}_{ok}^{A}$ requires a face match with mapped confidence at least 0.70, or no enrolled face, $c_A$ and $c_K$ are the anatomy and kinematic confidences, and $D_{\mathrm{best}}$ is the DTW distance of the best-matching template. In addition:
- at least two templates must exist;
- a profile with raw recordings must also receive the live raw recording.

The template with the largest mean DTW distance to the others is then replaced, but only if the live gesture lies closer to the remaining templates than that template did. All thresholds are recalibrated with the same function used at registration, and the profile is reloaded. The self-test `test_wavelock.py:test_template_aging_keeps_everything_aligned` checks that templates, raw recordings and configuration stay consistent.

### Storage and registration safeguards {#sec:storage}

Usernames are lower-cased and checked against `^[a-z0-9][a-z0-9_.-]{0,63}$` (no `..`), because they become directory names (`gesture_compare.py:normalize_username`).

A registration is first written to a hidden staging folder `.<user>.partial`. It then replaces the previous profile through a backup `.<user>.old` (`save_registration`), so that "a crash or error can never leave a half-written profile". An existing face embedding is kept when a re-registration skips the face step. A corrupted `config.json` raises an error instead of being silently overwritten (`_read_config`).

Template aging replaces the changed files one at a time, each atomically (`_atomic_save_npy`, `_atomic_write_json`): raw recording first, then template, then configuration. The three replacements are therefore not one indivisible step.

### User interface {#sec:user-interface}

Both programs use OpenCV windows controlled by the keyboard. Registration guides the user through the face step (SPACE to capture, S to skip) and five gesture samples (R to record). Authentication shows a 980 × 560 dashboard: the mirrored camera view on the left and five status cards on the right (target profile, face, gesture, hand biometrics, multimodal consensus) (`gesture_auth.py:build_dashboard`). R records an attempt, T retries and Q quits.

Two labels on the dashboard do not match the computation behind them:
- **"Fused Multi-Score"** shows the gesture score $S_{\mathrm{macro}}$, not the multimodal score.
- **"Weights: 40% Face | 35% Gesture | 25% Hand"** is static text, although that weighting does not decide access (notes/discrepancies.md).

Screenshots of real sessions are shown in @sec:qualitative-results.

### Limitations of the identity checks {#sec:identity-limitations}

**Face.** There is no liveness detection, so a printed photo or a screen that reaches the 0.530 threshold passes the face check; this was observed when a photograph of the registered user, shown on a phone screen, received the green box of a verified face (the score was not recorded). The 0.530 threshold and the look-alike band are supported in the repository only by source comments and a single screenshot, not by a measured dataset.

**Anatomy.** The tolerance floor of 0.12, the mean-of-five rule and the per-feature allowance of $2.2\,\tau_A$ together let a single ratio differ by about 25-33% while genuine variation of the development profile stays below 5%. In the preliminary synthetic benchmark, this let copied gestures with a differently shaped hand through (SIMULATED; @sec:benchmark-results). The index-length ratio $r_4$ also depends on finger flexion.

**Kinematics.** The benchmarks evaluate a legacy kinematic profile, not the smoothed profile used live. Their synthetic "copied gesture" impostors replay the user's own motion, so kinematics cannot reject them by design.

**Soft consensus.** The override relaxes the anatomy check exactly in the case of a strong face match, which is also the case a photo attack produces.

**Template aging.** It is guarded but has not been evaluated with real users over time.

These points are inputs to the second-semester evaluation (@sec:future-directions).
