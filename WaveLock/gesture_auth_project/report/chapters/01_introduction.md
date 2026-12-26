# Introduction {#sec:ch-introduction}

## Introduction (Background) {#sec:introduction}

Most computer systems still authenticate users with something they know: a password, a PIN or a graphical pattern. These secrets are entered in plain view and leave traces. In a laboratory study with 20 participants, observers watching a victim log in recovered on average 3.65 of the five characters of a strong, non-dictionary password [@tari2006shoulder]. Touch-screen patterns are exposed even when nobody is watching. Photographs of the oily residue left on smartphone screens revealed the Android unlock pattern partially in 92% and completely in 68% of the tested lighting and camera setups [@aviv2010smudge].

Biometric traits such as the face or the shape of the hand avoid memorised secrets. Once copied, however, they cannot be changed, and a single static trait can be presented by a photograph or shared by close relatives.

In-air hand gestures lie between these two approaches. A gesture is a secret that the user can change. It is performed without touching any surface, and the manner in which it is performed carries behavioural and physiological information about the person. Earlier systems demonstrated this idea with dedicated sensors. AirAuth tracked five fingertips and the hand centre with a short-range depth camera and matched them by dynamic time warping (DTW) [@aumi2014airauth]. Leap Password combined a finger-tap sequence with finger lengths and tap timing captured by a Leap Motion controller [@chahar2015leap]. In-air signatures recorded with a Leap Motion controller reached equal error rates of 0.25% against zero-effort impostors and 1.20% against skilled forgers [@guerrasegura2021inair], and another system combined finger motion with EEG responses to resist shoulder surfing [@behera2021robust].

All of these systems require hardware that ordinary laptops do not have. Several also show that an observer who learns the gesture can still succeed; in the Leap Password study, 8% of the spoofing attempts by trained impostors who had seen the password were accepted [@chahar2015leap].

MediaPipe Hands changed the hardware requirement. It estimates 21 hand landmarks with relative depth from a single RGB camera in real time [@zhang2020mediapipe], so gesture-based authentication becomes possible with the webcam already built into most laptops.

This project, WaveLock, builds such a system and asks how far a webcam-only design can go in resisting an observer who copies the gesture. WaveLock combines three kinds of evidence from a single 3 s recording (@fig:concept). The secret gesture itself is checked by four gesture gates and a wrist-path gate (@sec:proposed-design). To check whose hand performs the gesture and how it moves, five bone-length ratios and kinematic features are compared with the enrolled values (@sec:anthropometrics, @sec:kinematics). The person in front of the camera is verified by face, with the YuNet detector and the SFace recogniser [@wu2023yunet; @zhong2021sface] (@sec:face-anchor).

![The WaveLock concept: one webcam recording is checked for the person's face, the secret gesture and the hand's anatomy and motion; access requires all checks to pass, with one documented override (the soft-consensus rule).](../figures/fig_wavelock_concept.png){#fig:concept width=15.8cm}

The project spans two semesters. This report covers the first: the design and implementation of the complete system and a preliminary evaluation on synthetic data. A rigorous evaluation with real users is planned for the second semester, together with liveness detection (@sec:future-directions).

## Problem Statement {#sec:problem-statement}

Gesture authentication systems that compare only the overall hand trajectory, such as DTW on fingertip positions [@aumi2014airauth], have three weaknesses:
1. They ignore the order of finger changes. Time warping lets a trajectory with a missing, extra or reordered finger movement still align closely, so an imitation with the right overall motion is not separated from the genuine gesture.
2. They do not check whose hand performs the gesture. After normalisation, an observer's hand performing the same motion cannot be distinguished from the user's. Hand geometry has been a biometric trait for decades, but classical systems measure it on a contact platform with guiding pegs [@sanchezreillo2000hand].
3. They ignore how the movement is executed. Practised movements are smooth, with bell-shaped speed profiles that minimise jerk [@flash1985coordination], whereas an observer reproducing an unfamiliar gesture may hesitate.

Tracking with a webcam is also less precise than with dedicated sensors. In addition, a webcam-only system must calibrate per-user thresholds from a handful of enrolment samples and be evaluated honestly against attackers who know the gesture.

The problem addressed in this project is therefore:

> to design and implement an authentication system that runs on a standard RGB webcam, verifies a user-chosen hand gesture including its finger semantics and order, binds it to the user's hand anatomy, movement and face, calibrates its thresholds per user, and reports its security properties without overstating them.

## Objectives {#sec:objectives}

The objectives of the first semester were:
1. To capture hand landmarks and face embeddings from a standard webcam in real time, using MediaPipe Hands and OpenCV YuNet/SFace (`gesture_capture.py`, `utils/face_auth.py`).
2. To normalise gesture recordings so that they can be compared independently of position, distance from the camera and speed (`utils/normalize.py`).
3. To verify the secret gesture with complementary gates: motion (DTW), finger states, finger-transition order, worst segment and wrist path (`gesture_compare.py`).
4. To bind the gesture to the user with hand anthropometrics, movement kinematics and a face anchor (`utils/anthropometrics.py`, `utils/kinematics.py`, `utils/face_auth.py`).
5. To calibrate every threshold per user from five enrolment samples, and to keep the profile current with guarded template aging (`gesture_compare.py:build_profile_config`, `update_templates_if_high_confidence`).
6. To verify the implementation with automated tests and to carry out a preliminary, clearly labelled evaluation of its behaviour against synthetic attackers (`test_wavelock.py`, `evaluate_biometric_security.py`, `evaluate_multimodal_security.py`).

## Contributions {#sec:contributions}

The contributions of the work are listed below; @tbl:contributions maps each one to the code that implements it.
- A webcam-only multimodal gesture authentication system: registration and authentication run on an ordinary laptop camera, and a real-time dashboard explains every decision.
- Gesture gates that go beyond trajectory matching. Multi-dimensional DTW over all 63 landmark coordinates is complemented by per-frame finger-state comparison, a hard finger-transition-order gate based on edit distance, a worst-segment gate and a wrist-path gate for in-air movements.
- Robust per-user calibration, with thresholds set from the median and median absolute deviation of the ten pairwise distances between five enrolment samples and bounded by floors and caps, and a quality gate that rejects outlier samples during registration.
- Identity binding through five palm-plate bone-length ratios, a kinematic profile (rhythm, jerk, peak phase and mid-gesture pauses) and a face anchor with look-alike tiers and multi-frame median voting.
- Guarded template aging and safe storage: profiles adapt only under strict confidence guards, and every write is atomic.
- A clearly labelled preliminary evaluation, in which synthetic benchmarks are reported per attack type with confidence intervals. A forensic audit of the benchmark identified why it produces the false acceptances it does (@sec:discussion), and its findings feed the second-semester evaluation plan.

| Contribution | Implemented in |
|---|---|
| Webcam capture, registration and authentication programs | `gesture_capture.py:main`, `gesture_auth.py:main`, `utils/camera_utils.py` |
| Spatial / temporal normalisation, wrist path, kinematic smoothing | `utils/normalize.py`, `utils/kinematics.py:prepare_kinematic_sequence` |
| DTW gate and robust threshold calibration | `gesture_compare.py:compute_dtw_distance`, `compute_threshold_details` |
| Finger-state, transition-order and segment gates | `gesture_compare.py:compute_finger_state_mismatch`, `compute_transition_dissimilarity`, `compute_segment_max_mismatch` |
| Hand anthropometrics | `utils/anthropometrics.py` |
| Kinematic profile | `utils/kinematics.py:compare_kinematic_signatures` |
| Face anchor with look-alike tiers | `utils/face_auth.py:classify_face_score`, `verify_face_over_frames` |
| Decision rule, soft consensus, failure reasons | `gesture_compare.py:authenticate_with_details` |
| Template aging and atomic storage | `gesture_compare.py:update_templates_if_high_confidence`, `save_registration` |
| Self-tests and synthetic benchmarks | `test_wavelock.py`, `evaluate_biometric_security.py`, `evaluate_multimodal_security.py` |

: Contributions of the project and the source files that implement them. {#tbl:contributions}
