| Symbol | Meaning | Defined in |
|---|---|---|
| $A$, $B$ | two gesture recordings being compared | @eq:dtw |
| $\mathbf a_i$, $\mathbf b_j$ | frame $i$ of $A$ and frame $j$ of $B$, each a vector of 63 landmark coordinates | @eq:dtw |
| $c_A$ | anatomy (hand-shape) confidence | @eq:anthro-match |
| $c_F$ | face confidence mapped from the cosine similarity | @eq:face-tiers |
| $c_K$; $c_R$, $c_J$, $c_D$ | kinematic confidence; its rhythm, jerk and dwell sub-scores | @sec:kinematics |
| $D_{\mathrm{DTW}}$ | dynamic time warping (DTW) distance between two gestures | @eq:dtw |
| $D_i$, $D^{\mathrm{path}}_i$ | DTW distance and wrist-path distance to template $i$ | @eq:macro-rule |
| $D_{\mathrm{best}}$ | DTW distance of the best-matching template | @eq:aging |
| $d_k$ | DTW distance between the $k$-th pair of enrolment samples | @eq:theta |
| $\bar d_{\mathrm{new}}$, $\tilde d$ | mean distance of a new sample to the accepted ones; their median pairwise distance | @eq:quality-gate |
| $E$, $e_{t,f}$ | finger-state matrix; state of finger $f$ in frame $t$ (1 extended, 0 folded) | @eq:finger-mismatch |
| $\mathbf h$, $\bar{\mathbf h}$, $\mathbf h^{(k)}$ | rhythm (10-bin speed profile) of an attempt, its enrolment mean, rhythm of enrolment sample $k$ | @eq:kin-match |
| $J$, $\bar J$ | jerk of an attempt; enrolment mean | @eq:velocity-jerk |
| $L$ | palm length, wrist to middle-finger knuckle | @eq:ratios |
| $\operatorname{Lev}$ | Levenshtein edit distance | @eq:transition |
| $m$, $\mathrm{MAD}$, $P_{90}$ | median, median absolute deviation and 90th percentile of the pairwise distances $d_k$ | @eq:theta |
| $M_{\mathrm{avg}}$, $M_{\mathrm{seg}}$ | mean finger-state mismatch; mismatch of the worst segment | @eq:finger-mismatch |
| $N$, $M$ | number of frames of a recording (of $A$ and $B$ in DTW) | @eq:dtw |
| $n$ | number of frames compared by gates G2 and G4 | @eq:finger-mismatch |
| $n_F$ | number of camera frames with a detected face | @eq:face-attempt |
| $p_k$, $p_0$ | 3-D position of hand landmark $k$; the wrist | @eq:spatial-norm |
| $\hat p_k$, $\tilde p$ | normalised landmark position; resampled sequence | @eq:temporal-norm |
| $p_a$, $p_b$, $p_c$ | three consecutive landmarks of a finger | @eq:joint-angle |
| $p_{\mathrm{tip}}$, $p_{\mathrm{ref}}$ | fingertip; reference joint of a finger | @eq:extended |
| $\mathbf P_t$ | normalised wrist path in frame $t$ | @eq:wrist-path |
| $\mathbf r$, $r_i$ | vector of the five hand ratios; ratio $i$ | @eq:ratios |
| $\bar{\mathbf r}$, $\mathbf r^{(k)}$ | enrolment mean of the ratios; ratios of enrolment sample $k$ | @eq:anthro-tol |
| $S_{\mathrm{macro}}$ | fused gesture score | @eq:smacro |
| $S_{\mathrm{bio}}$ | hand-biometric score, $0.60\,c_A + 0.40\,c_K$ | @sec:decision-rule |
| $\mathcal S_k$ | segment $k$ of the six temporal segments of gate G4 | @eq:finger-mismatch |
| $s$, $s_j$, $\tilde s$ | face cosine similarity; similarity of frame $j$; median over frames | @eq:face-attempt |
| $T$ | number of frames after resampling (60) | @eq:temporal-norm |
| $\mathcal T_A$, $\mathcal T_B$ | finger-transition sequences of gestures $A$ and $B$ | @eq:transition |
| $t$ | frame index | @eq:finger-mismatch |
| $u_q$ | normalised time of resampled frame $q$ | @eq:temporal-norm |
| $v_t$, $\bar v$ | mean fingertip speed in frame $t$; mean speed | @eq:velocity-jerk |
| $\mathbf w_t$, $\bar{\mathbf w}$ | wrist position in frame $t$; its mean | @eq:wrist-path |
| $w$ | window length of the Savitzky-Golay filter | @eq:sg-window |
| $x_k$ | pairwise value of a gate's measure among the enrolment samples | @eq:tau |
| $\gamma(i,j)$ | accumulated DTW cost of aligning the first $i$ and $j$ frames | @eq:dtw |
| $\delta$, $\delta_i$ | finger-transition dissimilarity; to template $i$ | @eq:transition |
| $\Delta^2 v_t$ | second difference of the speed | @eq:velocity-jerk |
| $\varepsilon_i$, $\bar\varepsilon$ | relative deviation of hand ratio $i$; mean deviation | @eq:anthro-match |
| $\theta$, $\theta_{\min}$ | per-user DTW threshold; its floor | @eq:theta |
| $\theta_F$ | face match threshold (0.530) | @eq:face-tiers |
| $\theta_P$ | wrist-path threshold | @eq:macro-rule |
| $\mu$ | margin added to the largest enrolment value | @eq:tau |
| $\tau_2$, $\tau_3$, $\tau_4$ | thresholds of gates G2, G3 and G4 | @eq:tau |
| $\tau_{\mathrm{floor}}$, $\tau_{\mathrm{cap}}$ | lower and upper bound of a gate threshold | @eq:tau |
| $\tau_A$ | anatomy tolerance | @eq:anthro-tol |
| $\tau_K$ | rhythm tolerance | @eq:kin-match |
| $\varphi$ | finger joint angle | @eq:joint-angle |
| $\psi$, $\bar\psi$ | peak phase (relative time of maximum speed); enrolment mean | @eq:kin-match |
| $\omega$, $\omega_{\max}$, $\omega_{\mathrm{allow}}$ | dwell (longest pause); longest enrolment dwell; allowed dwell | @eq:kin-match |
