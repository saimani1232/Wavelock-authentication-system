# Conclusion and Future Directions {#sec:ch-conclusion}

## Conclusion {#sec:conclusion}

This report has presented WaveLock, a multimodal authentication system that runs on a standard RGB webcam. A user enrols a self-chosen hand gesture five times, optionally with their face. To log in, the user performs the gesture once for 3 s.

From that single recording, WaveLock checks:
- **The gesture itself.** Four gesture gates and a wrist-path gate test the overall motion (multi-dimensional DTW over 63 landmark coordinates), which fingers are extended, the order in which they change, the worst temporal segment, and the path of the hand through the air.
- **The hand that performs it.** Five palm-plate bone-length ratios and a kinematic profile of rhythm, jerk, peak phase and pauses bind the gesture to the user's hand and movement.
- **The person in front of the camera.** A face anchor with look-alike tiers and multi-frame median voting.

Every threshold is calibrated per user from the five enrolment samples with robust statistics. The profile adapts through guarded template aging, and all storage is atomic.

The first-semester objectives (@sec:objectives) were met as summarised in @tbl:objectives-outcome. The complete system was implemented and passes its 18 self-tests. Real attempts on the dashboard behaved as designed: a genuine attempt was accepted, a wrong gesture was rejected despite a verified face, and a second person's face fell into the look-alike band. In an informal three-user test, all 15 impostor attempts by observers who had watched the gesture were rejected, while 4 of 6 genuine attempts were accepted.

The preliminary synthetic evaluation, reported per attack type with confidence intervals, showed which layers carry the security. Against synthetic attackers:
- the gesture gates rejected every zero-effort attempt;
- the face anchor stopped stranger and look-alike faces;
- the kinematic check stopped hesitant imitations;
- the anatomy check, in its current form, added no protection.

The only accepted attacks combined a face that passes the face check (as a photograph would, since there is no liveness detection) with a perfect replay of the user's motion. An audit of the benchmark traced these acceptances to its attacker model and to two permissive operating points, the DTW threshold floor and the anatomy rule, rather than to an error in the decision logic.

The work therefore delivers a complete, tested system and an honest map of what remains to be proven. No real-world FAR or FRR is claimed.

| Objective (@sec:objectives) | Outcome in semester 1 |
|---|---|
| 1. Webcam capture of hand landmarks and face embeddings | Achieved: MediaPipe Hands, YuNet and SFace run in real time in both programs |
| 2. Normalisation independent of position, distance and speed | Achieved: wrist-centred unit-scale frames, 60-frame resampling, separate wrist path and smoothed kinematic sequence |
| 3. Gesture verification beyond the trajectory | Achieved: gates G1-G4 and the wrist-path gate; finger order verified by a self-test |
| 4. Binding to hand anatomy, movement and face | Implemented; face and kinematic layers effective in synthetic tests, anatomy layer too lenient (to be revised) |
| 5. Per-user calibration and guarded aging | Implemented; for the development profile most thresholds sit at their floors |
| 6. Tests and preliminary evaluation | Achieved: 18/18 self-tests; two synthetic benchmarks with per-attack intervals and an audit; real-user evaluation deferred to semester 2 |

: First-semester objectives and their outcome. {#tbl:objectives-outcome}

## Future Directions {#sec:future-directions}

The second semester is planned around the limitations identified in @sec:discussion.

**1. Liveness and presentation-attack detection.** The face stage currently accepts a photograph of the user, and a replayed video of the gesture has not been tested. Countermeasures are to be studied and evaluated for both modalities, following the attack-presentation testing terminology of ISO/IEC 30107-3 [@iso30107-3]. Candidate directions include:
- challenge-response, for example asking for a randomly chosen extra finger movement or head motion at login, so that a recording cannot match;
- motion and depth cues that a flat image lacks.

The final choice among these directions is part of the second-semester work.

**2. Real-user evaluation protocol.** Attempts will be recorded to disk (raw landmarks and camera frames) and replayed offline through the production function `gesture_auth.py:evaluate_attempt`. This exercises the real face models, the wrist-path gate and the smoothed kinematics, unlike the synthetic benchmarks. The planned protocol:
- **Participants:** several enrolled users, each also acting as an impostor against the others.
- **Attack types, reported separately:** zero-effort attempts, imitation after a verbal description, imitation after watching the user, and photo-plus-imitation attacks.
- **Genuine attempts:** recorded on a different day from enrolment.
- **Reporting:** acceptance rates per attack type with 95% Clopper-Pearson intervals [@clopper1934].
- **Thresholds:** fixed before testing and never tuned on the test attempts.

**3. Operating-point review on real data.** With real genuine and impostor attempts, the following will be re-examined against their effect on genuine users:
- the DTW threshold floor;
- the anatomy rule (per-ratio limits instead of the mean-of-five rule);
- the soft-consensus override;
- the margins and weights whose reasons are not recorded.

The synthetic sensitivity results (@tbl:sensitivity) indicate which changes to examine first.

**4. Benchmark corrections.** The synthetic benchmarks will be kept as regression tests with four changes:
- report per-attack rates only;
- fix the similar-hand generator so that its simulated pause survives the added noise;
- build genuine probes from held-out recordings;
- label the copied-gesture cohorts explicitly as a perfect-replay attacker.

**5. Further improvements.** Further candidate improvements include:
- including the thumb in the transition-order gate once its tracking is reliable;
- using depth in the wrist path;
- deciding whether the reported multimodal score should influence the decision or be removed;
- encrypting stored templates;
- limiting the number of attempts;
- handling the edge artefact of the kinematic smoothing.

The second semester spans about four months, within which the work items of @tbl:semester2 are planned.

| Work item | Method | Success measure |
|---|---|---|
| Liveness / presentation-attack detection | challenge-response and motion cues for face and gesture | photo and video replay attacks rejected in recorded tests |
| Real-user data collection | attempt recorder; offline replay through `evaluate_attempt` | multi-user dataset with genuine and informed-attack attempts |
| Per-attack evaluation | per-attack acceptance with 95% intervals | reported FRR and per-attack FAR with intervals |
| Operating-point review | DTW floor, anatomy rule, soft consensus on real data | lower attack acceptance without higher FRR |
| Benchmark corrections | per-attack output, generator fix, held-out genuine probes | regression benchmark matching the live pipeline |

: Planned second-semester work. {#tbl:semester2}
