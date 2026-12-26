# Conclusion and Future Directions {#sec:ch-conclusion}

## Conclusion {#sec:conclusion-s2}

The second semester extended WaveLock, the webcam-based multimodal gesture authentication system of the first semester, in three directions. A real-user study was not possible, which also shaped how the work was evaluated.

**Security of the system around the matcher.** The face stage, which had accepted a photograph, is now preceded by a randomised liveness challenge. The user shows a randomly chosen number of fingers, with the thumb counted by its sideways reach, and turns the head towards a randomly chosen side. The challenge is bound to the enrolled face through its most frontal frame. The weaknesses found in the code review were closed:

- the face check fails closed and requires a face in most sampled frames;
- registration no longer accepts inconsistent samples and enrols the face from spaced frames of one person;
- failed attempts are limited with a doubling lockout;
- profile changes require a recent sign-in by the owner;
- scores are shown only in developer mode;
- new template files are encrypted with Windows DPAPI;
- template aging is bound to a drift anchor and logged.

A temporal trim makes the frame-by-frame checks robust to when the gesture starts in the recording window, and a per-profile check level allows the kinematic check to be left out of the decision, at a stated cost against imitation.

**Reach.** The same Python decision code now serves the desktop programs, a local web application with a hardened local server, and a mobile web application that runs the unchanged Python modules, the hand model and the face models entirely on the phone. The mobile application's results agreed with the desktop within $10^{-9}$ in the team's parity tests.

**Evidence.** The stored enrolment recordings were turned into a reproducible leave-one-out evaluation with exact confidence intervals, a layer-by-layer ablation and two re-implemented baselines from the literature. On the nine users, WaveLock accepted 41 of 45 genuine trials (91.1%, 95% interval 78.8-97.5%) and none of 360 zero-effort impostor trials (0-1.0%) (MEASURED, single session, face stage off). The baselines accepted all 45 genuine trials and no impostor. On these data the extra layers therefore cost genuine acceptances, while their purpose, resisting an informed attacker, could only be shown in simulation. In simulation, the kinematic check stopped most hesitant replays and the face stopped replays presented with other faces. A photograph-level face combined with a perfect replay was still accepted in 56 of 150 trials, the attack that the liveness challenge now targets but that has not been tested with real artefacts. Eleven matcher variants were tested on the real recordings, and none was adopted. In simulated timing shifts, the temporal trim raised genuine acceptance from 43 to 85 of 150 shifted trials, and in live developer-mode sign-ins it turned one user's repeated failures into passes.

@tbl:s2-objectives-outcome summarises the outcome of each objective of @sec:objectives.

| Objective (@sec:objectives) | Outcome | Evidence |
|---|---|---|
| 1. Presentation-attack countermeasure | randomised two-step challenge bound to the enrolled face, on all front ends; thresholds from geometry and stored frames | tests with simulated users; real photo / video attacks NOT TESTED |
| 2. Close the code-review weaknesses | fail-closed and majority face rule; no forced acceptance; attempt limit; owner check; hidden scores; DPAPI encryption; anchored aging | automated tests |
| 3. Robustness to the start of the gesture | temporal trim; start-when-ready recording | MEASURED (one user live; stored recordings), SIMULATED shifts |
| 4. Evaluation without a new study | leave-one-out on stored recordings, ablation, two baselines, eleven matcher variants, corrected per-attack benchmarks | MEASURED (zero-effort only) and SIMULATED |
| 5. Web and mobile applications on the same code | local web application; on-device mobile application with parity to the desktop | tests; mobile NOT TESTED with real users |
| 6. Automated tests for every change | core self-tests grew from 18 to 35; 15 web-backend tests; browser and mobile tests | test runs (@tbl:s2-tests) |

: Second-semester objectives and their outcome. {#tbl:s2-objectives-outcome}

The work therefore delivers a more secure and more widely usable system, together with a precise account of what is and is not known about it. What is known rests on nine people recorded in one session and on synthetic attackers. No real-world FAR or FRR is claimed, and the effect of the liveness challenge against real photographs and videos, of imitation by people who watched the gesture and of use on phones remains to be measured.

## Future Directions {#sec:future-directions-s2}

The following work follows directly from the limitations found in the second semester.

**1. Real-user evaluation across sessions.** This remains the most important missing piece. The protocol planned in the first semester still applies. Several enrolled users, each also acting as impostor, would record genuine attempts on different days, imitation attempts after a verbal description and after watching the user, and photograph-plus-imitation attacks. The attempts would be stored and replayed offline through `gesture_auth.py:evaluate_attempt`, with thresholds fixed before testing and every attack type reported separately with Clopper-Pearson intervals [@clopper1934]. With the face frames stored as well, the face stage could be included in the replay, which the present recordings do not allow. Collecting such data needs the participants' informed consent and a decision on how the recordings are kept and deleted [TODO: consent and data-handling arrangements required by the institution for a user study].

**2. Testing the liveness challenge with real artefacts.** Printed photographs, photographs and videos on phone and tablet screens, and replays of the user's own recorded sign-in should be presented to the challenge and reported following ISO/IEC 30107-3 [@iso30107-3]. Genuine users should also be measured, to find how often a head turn or a finger count is not recognised and whether the 0.10 yaw and 0.40 thumb-reach thresholds need changing. A passive cue such as blink detection [@pan2007] could be added to the challenge and evaluated in the same way.

**3. Decisions left open.** Three decisions should be taken once real data exist:

- **DTW floor.** Lowering the floor to 1.5 removed simulated distinct-hand replays for three profiles but raised one profile's simulated genuine rejections.
- **Aspect-corrected pose method.** It is more principled but accepted fewer genuine trials on the stored recordings.
- **Relaxed check level.** Its cost against imitation needs to be measured.

The anatomy rule and the soft-consensus override, which the first semester identified as permissive, should be reviewed on the same data.

**4. Matcher improvements still to be shown.** The thumb in gate G3, depth in the wrist path and the kinematic smoothing edges were tested and gave no gain on single-session recordings. They should be re-tested on recordings from several sessions. The kinematic peak phase can jump between two similar speed peaks of a gesture (notes/results/semester2/README.md, "Open finding"), which rejected some simulated genuine attempts at low frame rates and should be examined.

**5. Stronger template protection.** DPAPI protects the stored files only. A template-protection scheme that allows comparison without exposing the template [@jain2008; @iso24745], and encryption of the mobile profiles with a key protected by the phone, would address the remaining exposure. The attempt-limit state should be protected by the operating system's access control.

**6. Mobile evaluation.** The mobile application should be evaluated with real users on several phone models, with phone profiles, before any claim about its accuracy is made. Developer mode and the liveness switch should be protected by a sign-in of the owner.

**7. Maintenance.** The NumPy version pinned in `requirements.txt` should be updated to the version actually used, and the benchmark's printed description of its genuine noise ("realistic C270 jitter") corrected, since no measurement supports it.
