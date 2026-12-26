# Methodology {#sec:ch-methodology}

This chapter first examines two existing designs from the literature in more detail and then presents the architecture, the detailed design and the complete flow of WaveLock as implemented in the project code.

## Design / Methodology 1 of Existing Work {#sec:existing-1}

AirAuth [@aumi2014airauth] is a representative trajectory-based in-air gesture authentication system. @fig:existing-1 redraws its pipeline from the paper's description.
- **Sensing.** A short-range depth camera (Creative Senz3D) on a tablet observes the hand, and the Intel Perceptual Computing SDK returns the 3-D positions of the five fingertips and the hand centre in every frame. The authors treat the spatial arrangement of these six points as a biometric of the hand.
- **Pre-processing.** The point trajectories are normalised and mean-shifted. A gesture is delimited automatically: recording starts when the hand passes a threshold distance from the screen and stops when it is withdrawn or stops moving.
- **Enrolment.** The user performs a self-chosen gesture three times, and the result is stored as the user's template.
- **Authentication.** A new gesture is compared with the template by DTW. The user is authenticated if the distance is below a threshold ε and rejected otherwise. The conceptual diagram also shows a template update after authentication.


In a 15-participant study the authors reported per-gesture accuracy between about 0.95 and 1.00, and 100% for user-defined gestures. The design is simple and effective at telling gestures apart, but the paper evaluates no attacker who knows the gesture. Its decision rests on one trajectory distance against one threshold.

![Pipeline of AirAuth as described by Aumi and Kratz [@aumi2014airauth]: six tracked hand points from a depth camera, three-sample enrolment, and acceptance when the DTW distance to the template is below a threshold.](../figures/fig_existing_method_1.png){#fig:existing-1 width=15.8cm}

WaveLock keeps DTW as its first gate and the idea of a small enrolment set, but differs in four ways:
- it uses all 21 MediaPipe landmarks (63 coordinates) from an ordinary webcam instead of six points from a depth camera;
- it calibrates the threshold per user from five samples with robust statistics instead of a single ε;
- it adds finger-state, finger-order, segment and path gates that a time-warped trajectory distance cannot provide;
- it adds identity checks that an observer cannot copy by watching.

## Design / Methodology 2 of Existing Work {#sec:existing-2}

Leap Password [@chahar2015leap] is the closest existing design to WaveLock, because it fuses a gesture secret with physiological and behavioural hand features. @fig:existing-2 redraws its pipeline (called aLPhabet in the paper).

The password is a string of six finger-tap gestures captured by a Leap Motion controller at 120 frames per second. Three kinds of feature are extracted:
- **Physiological:** the lengths of ten fingers and the widths of two palms.
- **Behavioural:** the five time intervals between successive taps.
- **Knowledge:** the Levenshtein edit distance between the tapped finger sequence and the enrolled sequence. Substitutions are penalised more than insertions and deletions, because the sensor sometimes registers one tap as several.

Conditional Mutual Information Maximisation selects a feature subset. Naive Bayes, neural-network and random-decision-forest classifiers are trained, and their match scores are fused by a weighted sum.

![Pipeline of Leap Password (aLPhabet) as described by Chahar et al. [@chahar2015leap]: hand geometry, tap timing and the edit distance of the tapped sequence are selected by CMIM, classified by three classifiers and fused at score level.](../figures/fig_existing_method_2.png){#fig:existing-2 width=14.4cm}

On 150 subjects, the weighted fusion of the random forest and the neural network reached a genuine accept rate of 81.17% at 1% FAR. The dataset also contains 450 spoofing attempts by three trained impostors who were shown each password. 8% of them were accepted, which the authors attribute to sensor noise and to the impostors knowing the password.

WaveLock takes over two ideas: an edit distance over a finger sequence (its gate G3) and the combination of hand geometry with timing. It differs in five ways:
- **Sensor.** It uses a webcam instead of a Leap Motion controller.
- **Hand geometry.** It uses palm-plate *ratios* instead of absolute lengths, because a webcam gives no metric scale.
- **Movement.** It models the smoothness of the whole movement (jerk, rhythm, pauses) instead of tap intervals only.
- **Face.** It adds a face anchor.
- **Decision rule.** It combines the modalities by a conjunction of per-user calibrated decisions instead of a fused score from trained classifiers, which would need data from many users.

## Proposed Architecture {#sec:architecture}

WaveLock is a single-machine desktop application written in Python. It is organised as two interactive programs and a shared matching library (@fig:architecture):

- **Registration** (`gesture_capture.py`) records a new user's face and gesture and writes the user profile.
- **Authentication** (`gesture_auth.py`) loads a profile, records one attempt and decides whether to grant access.
- **Shared library** (`gesture_compare.py`, with the helper modules in `utils/`) implements every comparison, calibration and decision step for both programs.

A stand-alone tool (`enroll_face.py`) adds or replaces the face of an existing profile. The repository also contains two synthetic benchmark scripts and a camera-free self-test suite (`test_wavelock.py`).

![System architecture of WaveLock. Colours mark the three modalities (face, gesture, hand biometrics); dashed arrows show reads from and writes to the user profile. Access is granted only if at least one template passes every gesture gate and the anatomy, kinematic and face checks all pass (`gesture_compare.py:authenticate_with_details`).](../figures/fig_architecture.png){#fig:architecture width=15.8cm}

The architecture has five layers, from camera to decision:

1. **Capture.** Frames come from a webcam opened through OpenCV at a requested resolution of 640 × 480 (`utils/camera_utils.py:open_camera`). Each frame feeds two detectors: MediaPipe Hands [@zhang2020mediapipe], which returns 21 three-dimensional hand landmarks for at most one hand (`gesture_capture.py:setup_mediapipe`), and the YuNet face detector with the SFace recogniser, which returns a 128-dimensional face embedding (`utils/face_auth.py`).
2. **Pre-processing.** One recording produces three derived sequences: the pose-normalised gesture, the wrist trajectory and the smoothed kinematic sequence (@sec:preprocessing).
3. **Matching.** Four independent checks compare the attempt with the stored profile:
   - the gesture gates, which test what the user performs (@sec:proposed-design);
   - hand anthropometrics, which test the shape of the hand;
   - kinematics, which test how the hand moves;
   - face verification, which tests who is in front of the camera.

   The hand checks are labelled "Anti-Shoulder-Surfing" in the code (`gesture_compare.py:authenticate_with_details`). The face anchor was added for "closing the hand-geometry collision vulnerability among twins/similar-build individuals" (module docstring of `utils/face_auth.py`).
4. **Decision.** `gesture_compare.py:authenticate_with_details` combines the four results with a logical AND, with one documented exception, the soft-consensus rule (@sec:decision-rule).
5. **Storage and adaptation.** Each user's profile is a directory of NumPy arrays and a JSON file (@tbl:profile-files). After a successful attempt, template aging may update the profile (@sec:template-aging).

@tbl:modules maps each module to its source file.

| Module | Source file | Responsibility |
|---|---|---|
| Camera handling | `utils/camera_utils.py` | camera discovery, DirectShow backend on Windows, sensor warm-up |
| Landmark extraction | `utils/landmarks.py` | MediaPipe result → $21 \times 3$ array |
| Pre-processing | `utils/normalize.py`, `utils/kinematics.py` | spatial and temporal normalisation, wrist path, kinematic sequence |
| Gesture gates and decision | `gesture_compare.py` | DTW, finger-state, transition and path gates; calibration; fusion; final decision; template aging; profile storage |
| Hand anthropometrics | `utils/anthropometrics.py` | five bone-length ratios, calibration, comparison |
| Kinematics | `utils/kinematics.py` | velocity rhythm, jerk, peak phase, dwell |
| Face verification | `utils/face_auth.py` | YuNet detection, SFace embedding, score tiers, multi-frame verification |
| Registration program | `gesture_capture.py` | face enrolment, five gesture samples, quality gate, saving |
| Authentication program | `gesture_auth.py` | recording, evaluation of one attempt, dashboard, template aging trigger |
| Face enrolment tool | `enroll_face.py` | add or replace the face of an existing profile |
| Synthetic negatives | `cohort_library.py` | six synthetic impostor gestures for the registration uniqueness check |
| Evaluation and tests | `evaluate_biometric_security.py`, `evaluate_multimodal_security.py`, `test_wavelock.py` | preliminary synthetic benchmarks; camera-free self-tests |

: Modules of WaveLock and their source files. {#tbl:modules}
