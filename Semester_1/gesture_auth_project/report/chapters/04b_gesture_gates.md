## Proposed Design / Methodology {#sec:proposed-design}

This section first describes the gesture gates, their calibration and score fusion; the face anchor, hand biometrics, decision rule and template aging follow. Behaviour, constants and formulas were taken from the source code and are cited as `file.py:function`.

### Gesture representation {#sec:gesture-representation}

A registered gesture is stored as five templates (`gesture_compare.py`, `NUM_REGISTRATION_SAMPLES = 5`). Five samples were chosen because they give ten intra-user comparisons, "which makes threshold calibration more stable than the previous 3-sample setup" (source comment). Each template is one recording after pose normalisation (@sec:preprocessing): 60 frames of the 21 MediaPipe hand landmarks in three coordinates, an array of shape $60 \times 21 \times 3$ (`utils/normalize.py:normalize_gesture`). A live gesture is normalised in the same way and compared with each template independently. At the gesture level, access requires at least one template that passes every gate (`gesture_compare.py:authenticate_with_details`).

### Gate G1: dynamic time warping distance {#sec:gate-dtw}

Gate G1 compares the overall motion. Each frame is flattened to a vector in $\mathbb{R}^{63}$, and the sequences $A = (\mathbf{a}_1, \dots, \mathbf{a}_N)$ and $B = (\mathbf{b}_1, \dots, \mathbf{b}_M)$ are compared with multi-dimensional dynamic time warping (DTW) (`gesture_compare.py:compute_dtw_distance`). The code calls `dtaidistance.dtw_ndim.distance` with default settings. According to the library documentation, this computes *dependent* DTW, in which all 63 coordinates share one warping path, with squared Euclidean local cost and no warping window [@meert2020dtaidistance; @shokoohi2017mdtw]:

$$
\gamma(i,j) = \lVert \mathbf{a}_i - \mathbf{b}_j \rVert_2^2 + \min\{\gamma(i-1,j),\ \gamma(i,j-1),\ \gamma(i-1,j-1)\}, \qquad
D_{\mathrm{DTW}}(A,B) = \sqrt{\gamma(N,M)}
$$ {#eq:dtw}

where $\gamma(i,j)$ is the accumulated cost of the best alignment of the first $i$ frames of $A$ with the first $j$ frames of $B$, $\lVert\cdot\rVert_2$ is the Euclidean norm and $D_{\mathrm{DTW}}$ is the DTW distance; $\gamma(0,0) = 0$ and $\gamma(i,0) = \gamma(0,j) = \infty$ for $i, j > 0$. G1 passes when $D_{\mathrm{DTW}} \le \theta$, the per-user threshold of @sec:dtw-calibration. DTW suits this task because a user never repeats a gesture at exactly the same speed: the alignment stretches time locally, so a slower or faster repetition of the same gesture still yields a small distance, whereas a different gesture does not. It needs no training data beyond the five enrolment samples of the user, and it is the matcher of the closest earlier systems [@aumi2014airauth; @shin2022dtwknn]. The dtaidistance library provides a compiled implementation of multi-dimensional DTW [@meert2020dtaidistance], fast enough to compare a live attempt with five templates at login.

@fig:dtw-alignment shows the alignment for two enrolment samples of the development profile `res`. The path stays near the diagonal, departing from it only where one recording is briefly faster.

![Dynamic time warping between enrolment samples 1 and 2 of profile res. (a) Frame correspondences of the warping path, computed on all 63 coordinates and drawn on the middle-fingertip $y$-coordinate (sample 2 shifted vertically). (b) Local Euclidean cost matrix with the warping path. The distance (1.1847) equals the stored pairwise value; the user's threshold $\theta = 2.0$ is the `MIN_THRESHOLD` floor.](../figures/fig_dtw_alignment.png){#fig:dtw-alignment width=15.8cm}

### Per-user threshold calibration {#sec:dtw-calibration}

At registration, the DTW distances $d_1, \dots, d_{10}$ between all pairs of the five samples are computed, and $\theta$ is derived from them (`gesture_compare.py:compute_threshold_details`). With median $m$, $\mathrm{MAD} = \operatorname{median}_k |d_k - m|$ and 90th percentile $P_{90}$:

$$
\theta = \max\Bigl(\theta_{\min},\ \min\bigl(\max(m + 2.5 \cdot 1.4826\,\mathrm{MAD},\ 1.15\,P_{90}),\ 1.25\max_k d_k,\ 1.5\max_k d_k\bigr)\Bigr)
$$ {#eq:theta}

Here $\theta$ is the user's DTW threshold, $d_k$ ($k = 1,\dots,10$) are the pairwise distances, the factor 1.4826 turns the MAD into an estimate of the standard deviation, and $\max_k d_k$ is the largest pairwise distance. The floor $\theta_{\min}$ is 2.0 for the pose gate (`MIN_THRESHOLD`) and 3.0 for the wrist path (`MIN_TRAJECTORY_THRESHOLD`). The term $1.5\max_k d_k$ never binds for positive distances, so the effective cap is $1.25\max_k d_k$. A single-sample profile uses $\theta = 5.0$. @lst:theta shows the selection step.

```{#lst:theta .python caption="Threshold selection in gesture_compare.py:compute_threshold_details"}
    # Primary candidate: the robust (MAD-based) threshold, but at least
    # as high as the percentile-based estimate so genuine variation is
    # always covered.  Then cap with max_margin to prevent runaway.
    candidate_threshold = min(
        max(robust_threshold, percentile_threshold),
        max_margin_threshold,
        legacy_threshold,
    )
    threshold = max(min_threshold, candidate_threshold)
```

The code documents the reason for each element:
- **MAD:** with only ten distances, "a single anomalous distance cannot skew the threshold"; the factor 1.4826 turns the MAD into a consistent estimate of the standard deviation for normally distributed data.
- **Percentile term:** covers genuine variation.
- **Cap:** "one inconsistent sample cannot make the account overly easy to unlock".
- **Floor:** "prevents unreasonably strict thresholds when a user is very consistent".

The values 2.5, 90, 1.15, 1.25 and 2.0 were set during development and are not derived in the code. Their roles can be explained as follows. A limit of 2.5 robust standard deviations above the median is the moderately conservative cut-off recommended for MAD-based outlier detection [@leys2013outliers]. The 90th percentile with a 15% margin keeps the threshold above almost all genuine enrolment distances. The cap of 1.25 times the largest genuine distance stops one inconsistent sample from loosening the threshold far beyond the observed genuine range, and the floor of 2.0 prevents a very consistent user from being rejected for small day-to-day variation. Whether these values are well placed for real users is to be measured in the second semester.

For profile `res` (distances 0.7136-1.1847, median 0.8519), the calibrated value is 1.2983, the larger of the robust (1.2473) and percentile (1.2983) estimates and below the cap (1.4809). The floor raises the stored threshold to 2.0.

### Gates G2 and G4: finger-state mismatch {#sec:gate-finger}

"DTW checks whether the motion is similar; this gate checks whether the same fingers are extended over time" (source comment). Each finger is classified per frame (`gesture_compare.py:_is_finger_extended`) using the joints in `FINGER_JOINTS` (thumb 1-4, index 5-8, middle 9-12, ring 13-16, pinky 17-20). For three consecutive landmarks $p_a$, $p_b$ and $p_c$ of a finger, the joint angle $\varphi$ at $p_b$ is

$$
\varphi = \arccos \frac{(p_a - p_b)\cdot(p_c - p_b)}{\lVert p_a - p_b\rVert\,\lVert p_c - p_b\rVert}
$$ {#eq:joint-angle}

For index to pinky, $\varphi$ is taken at the second joint (base, second joint, tip), which is also the reference joint $p_{\mathrm{ref}}$. For the thumb it is taken at the third joint, which is also the thumb's reference joint. A finger counts as extended when

$$
\varphi \ge 150^\circ \text{ and } \lVert p_{\mathrm{tip}} - p_0\rVert \ge 1.02\,\lVert p_{\mathrm{ref}} - p_0\rVert
$$ {#eq:extended}

where $p_{\mathrm{tip}}$ is the fingertip, $p_{\mathrm{ref}}$ the reference joint and $p_0$ the wrist. Combining straightness with fingertip distance "makes it more stable than a simple y-coordinate comparison when the hand rotates" (docstring). The values 150° and 1.02 were set during development and are not derived. A fully straight finger forms an angle close to 180° at the measured joint; accepting angles down to 150° tolerates slight flexion and landmark jitter while still rejecting a clearly bent finger. The distance condition requires the tip to lie at least 2% farther from the wrist than the reference joint, so a finger folded towards the palm at the knuckle, whose joints can still appear almost straight in the image, is not counted as extended; the 2% margin absorbs small tracking noise.

The result is a state matrix $E \in \{0,1\}^{n \times 5}$ whose entry $e_{t,f}$ is 1 if finger $f$ is extended in frame $t$ and 0 if it is folded, compared frame by frame over $n = \min(N_A, N_B)$ frames (60 after normalisation). Gate G2 uses the mean mismatch. Gate G4 splits the frames into six segments $\mathcal{S}_k$ of $\lfloor n/6 \rfloor$ frames, the last taking any remainder, and uses the worst one (`compute_finger_state_mismatch`, `compute_segment_max_mismatch`):

$$
\begin{array}{rl}
M_{\mathrm{avg}} & = \frac{1}{5n}\sum_{t=1}^{n}\sum_{f=1}^{5}\left|e^{A}_{t,f}-e^{B}_{t,f}\right| \\
M_{\mathrm{seg}} & = \max_{k}\ \frac{1}{5\,|\mathcal{S}_k|}\sum_{t\in \mathcal{S}_k}\sum_{f=1}^{5}\left|e^{A}_{t,f}-e^{B}_{t,f}\right|
\end{array}
$$ {#eq:finger-mismatch}

Here $e^{A}_{t,f}$ and $e^{B}_{t,f}$ are the states of finger $f$ in frame $t$ of the two gestures $A$ and $B$, $N_A$ and $N_B$ their frame counts, and $|\mathcal{S}_k|$ the number of frames in segment $k$. $M_{\mathrm{avg}}$ is the mean finger mismatch and $M_{\mathrm{seg}}$ the mismatch of the worst segment. G4 "catches cases where the overall average finger mismatch is low but one critical section of the gesture uses wrong fingers" (source comment). Because both gates measure the same states, the decision rule requires only one of them to pass (@sec:fusion). @fig:finger-timeline shows the states of the five `res` samples.

### Gate G3: finger-transition order {#sec:gate-transition}

G2 and G4 ignore the *order* in which fingers change. Gate G3 targets gestures "where the motion path is similar but the finger order defines the password" (source comment). States are first smoothed by a centred five-frame majority vote, so that "only sustained state changes are counted" (`smooth_finger_states`). Each change between consecutive frames is then recorded as (finger, up/down), and repeated identical entries are removed (`extract_finger_transitions`, @lst:transitions). The thumb is skipped because its detection "is inherently noisy across hand orientations and adds spurious transitions". Two transition sequences are compared with the Levenshtein edit distance [@levenshtein1966] normalised by the longer one (`compute_transition_dissimilarity`):

$$
\delta(A,B) = \min\left(1,\ \frac{\operatorname{Lev}(\mathcal{T}_A,\mathcal{T}_B)}{\max(|\mathcal{T}_A|,|\mathcal{T}_B|)}\right), \qquad \delta = 0 \ \text{if}\ \mathcal{T}_A = \mathcal{T}_B = \varnothing
$$ {#eq:transition}

where $\mathcal{T}_A$ and $\mathcal{T}_B$ are the transition sequences of the two gestures, $|\mathcal{T}|$ is the number of transitions in a sequence, $\operatorname{Lev}$ is the smallest number of insertions, deletions and substitutions that turn one sequence into the other, and $\delta$ is the transition dissimilarity.

![Finger states of the five enrolment samples of profile res after 5-frame majority smoothing, as used by gate G3; gates G2 and G4 compare the unsmoothed per-frame states. Dashed lines mark the six segments of gate G4. Every sample yields the same 7 transitions of fingers 1-4 (the thumb is excluded from G3).](../figures/fig_finger_state_timeline.png){#fig:finger-timeline width=13cm}

```{#lst:transitions .python caption="gesture_compare.py:extract_finger_transitions (abridged: source comments removed)"}
    finger_range = range(1, 5)
    transitions = []
    for frame_idx in range(1, states.shape[0]):
        for finger_idx in finger_range:
            prev = states[frame_idx - 1, finger_idx]
            curr = states[frame_idx, finger_idx]
            if prev == 0.0 and curr == 1.0:
                transitions.append((finger_idx, 'up'))
            elif prev == 1.0 and curr == 0.0:
                transitions.append((finger_idx, 'down'))
    deduped = []
    for t in transitions:
        if not deduped or deduped[-1] != t:
            deduped.append(t)
```

A gesture in which no finger changes state gives $\delta = 0$ against any other such gesture, so G3 adds nothing for it. Registration only warns that "the finger-order gate cannot add security for it" (`gesture_capture.py:main`). All five `res` samples give the same seven transitions, so their stored pairwise dissimilarities are all 0.0.

### Wrist-path gate {#sec:gate-path}

Pose normalisation "discards where the hand travels" (`utils/normalize.py:extract_wrist_trajectory`), so two gestures with the same hand shape but different paths, such as in-air signatures, look alike to G1-G4. The wrist-path gate recovers the path from the raw landmarks. The $x$ coordinate is first scaled by the frame aspect ratio "to make the two axes comparable". The wrist positions $\mathbf{w}_t$ are then centred and divided by the median palm length:

$$
\mathbf{P}_t = \frac{\mathbf{w}_t - \bar{\mathbf{w}}}{\operatorname{median}_t \lVert p_{9,t} - p_{0,t}\rVert}
$$ {#eq:wrist-path}

Here $\mathbf{w}_t$ is the aspect-corrected wrist position in frame $t$, $\bar{\mathbf{w}}$ its mean over the recording, and $p_{9,t}$ and $p_{0,t}$ are the middle-finger knuckle (landmark 9) and the wrist in frame $t$, so the denominator is the median palm length. The path is resampled to 60 frames and compared by DTW (@eq:dtw), with a threshold from @eq:theta using the floor 3.0. The code explains the floor: a still hand and a hand moving about one palm length differ by "several units, so 3.0 still separates them while tolerating small drift. Retune with real registrations." The gate applies only to profiles with raw recordings and a stored path threshold; otherwise it counts as passed (`gesture_compare.py:load_user_profile`, `authenticate_with_details`). For `res` (path distances 0.1259-0.2353) the threshold is the floor.

### Calibration of gates G2 to G4 {#sec:gate-calibration}

Gates G2-G4 use a simpler rule than G1: the largest genuine pairwise value $x_k$ plus a margin $\mu$, bounded by a floor and a cap (`compute_finger_state_threshold_details` and the corresponding transition and segment functions):

$$
\tau = \min\bigl(\tau_{\mathrm{cap}},\ \max(\tau_{\mathrm{floor}},\ \max_k x_k + \mu)\bigr)
$$ {#eq:tau}

Here $x_k$ are the pairwise values of the gate's measure among the five enrolment samples, and $\tau$ is the gate's threshold, written $\tau_2$, $\tau_3$ and $\tau_4$ for G2, G3 and G4. @tbl:gate-thresholds lists the floor $\tau_{\mathrm{floor}}$, margin $\mu$ and cap $\tau_{\mathrm{cap}}$ of each gate and the values stored for `res`. The margins, floors and caps were set during development and are not derived in the code. The margin leaves headroom above the largest mismatch among the five genuine samples, because a later attempt is expected to vary slightly more than samples recorded in one session; it is largest for G4 (0.10) because a single segment covers only a sixth of the frames and is noisier than an average over all frames. The floor prevents a perfectly consistent enrolment, such as the all-zero transition dissimilarities of `res`, from producing a gate with no tolerance at all. The cap limits how far an inconsistent enrolment can loosen a gate: at most 30% of the finger states, 40% of the transition sequence or 50% of the worst segment may differ.

| Gate | Compared quantity | Default | Floor | Margin | Cap | Profile `res` |
|---|---|---|---|---|---|---|
| G1 DTW | $D_{\mathrm{DTW}}$ | 5.0 | 2.0 | @eq:theta | $1.25\max d$ | 2.0 (floor) |
| G2 finger state | $M_{\mathrm{avg}}$ | 0.28 | 0.12 | +0.08 | 0.30 | 0.1967 |
| G3 transition order | $\delta$ | 0.30 | 0.10 | +0.08 | 0.40 | 0.10 (floor) |
| G4 segment maximum | $M_{\mathrm{seg}}$ | 0.35 | 0.12 | +0.10 | 0.50 | 0.48 |
| Wrist path | $D_{\mathrm{DTW}}$ of $\mathbf{P}$ | inactive | 3.0 | @eq:theta | $1.25\max d$ | 3.0 (floor) |

: Gesture-gate thresholds: code defaults and limits (`gesture_compare.py` constants) and the values stored in `templates/res/config.json`. {#tbl:gate-thresholds}

### Gesture score fusion and the macro decision rule {#sec:fusion}

Each template comparison also yields a fused score (`authenticate_with_details`):

$$
S_{\mathrm{macro}} = 0.45\,\max\Bigl(0,\,1-\frac{D_{\mathrm{DTW}}}{\theta}\Bigr) + 0.30\,\max(0,\,1-M_{\mathrm{avg}}) + 0.25\,\max(0,\,1-M_{\mathrm{seg}})
$$ {#eq:smacro}

Each term maps a distance or mismatch to a score between 0 (at or beyond the limit) and 1 (perfect agreement). Template $i$ passes the gesture gates only if

$$
\delta_i \le \tau_3 \ \wedge\ D_i \le \theta \ \wedge\ \bigl(M_{\mathrm{avg},i} \le \tau_2 \ \vee\ M_{\mathrm{seg},i} \le \tau_4\bigr) \ \wedge\ D^{\mathrm{path}}_i \le \theta_P \ \wedge\ S_{\mathrm{macro},i} \ge 0.55
$$ {#eq:macro-rule}

Here the subscript $i$ marks the comparison with template $i$: $\delta_i$ is its transition dissimilarity (@eq:transition), $D_i$ its DTW distance, $M_{\mathrm{avg},i}$ and $M_{\mathrm{seg},i}$ its finger mismatches (@eq:finger-mismatch), $D^{\mathrm{path}}_i$ its wrist-path distance and $S_{\mathrm{macro},i}$ its fused score; $\tau_2$, $\tau_3$, $\tau_4$ and $\theta_P$ are the thresholds of G2, G3, G4 and the wrist-path gate. The path term is omitted when that gate is inactive. Among passing templates, the one with the highest $S_{\mathrm{macro}}$ is reported. If none passes, the closest template by DTW is used to list every failed condition in the failure reason.

G1 became a hard requirement because previously "a template could fail Gate 1 outright and still pass on finger scores alone (0.30 + 0.25 = 0.55)" (docstring). The self-test `test_wavelock.py:test_dtw_gate_is_enforced` covers that case. The weights and the value 0.55 were set during development and are not derived in the code. The largest weight goes to the DTW score, which compares all 63 coordinates; the two finger-state scores are derived from the same per-frame finger states and partly overlap, so they share the remaining weight. The weights sum to 1, so $S_{\mathrm{macro}}$ lies between 0 and 1, and a value of at least 0.55 requires the attempt, on a weighted average, to stay clearly inside the gate limits rather than just below them. Since G1 became a hard gate, $S_{\mathrm{macro}}$ acts as an additional margin check.

@fig:fusion-weights places these weights beside the system's other scores. Passing the gesture gates is necessary but not sufficient for access (@sec:decision-rule).

![Weights of the four fused scores, coloured by modality. Only the gesture score $S_{macro}$ (≥ 0.55 per template) and the hand-biometric score $S_{\mathrm{bio}}$ (≥ 0.50, used only by the soft-consensus rule) enter decisions; the two multimodal scores are computed and reported but do not affect the grant.](../figures/fig_score_fusion_weights.png){#fig:fusion-weights width=15.8cm}

### Limitations of the gesture gates {#sec:gesture-limitations}

For the development profile, three of the five thresholds come from floors rather than from calibration (@tbl:gate-thresholds); the DTW threshold of 2.0 lies 54% above the calibrated 1.2983. In the preliminary benchmark, every accepted "photo plus copied gesture" attack had a DTW distance of 1.47-1.84 and would have failed at the calibrated value. That result is SIMULATED (@sec:benchmark-results), and the effect of a lower floor on genuine users is unmeasured. Gates G2 and G4 compare frames by position rather than along the DTW path, so timing differences raise the mismatch. This choice is simple and fast, and because both sequences are resampled to 60 frames it already compensates for the overall speed. It also keeps the finger-state gates independent of the DTW alignment, so an alignment that pairs wrong poses cannot hide a finger mismatch. The margins of @sec:gate-calibration absorb part of the local timing differences. G3 excludes the thumb and adds nothing for gestures without finger transitions. The wrist path ignores depth, because MediaPipe's $z$ is relative to the wrist, and the synthetic benchmarks do not exercise it. All five samples come from one registration session (`gesture_capture.py:main`), so the limits reflect within-session variation only. Measuring these effects with real users is planned for the second semester (@sec:future-directions).
