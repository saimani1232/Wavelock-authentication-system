# Literature Survey {#sec:ch-literature}

This chapter reviews the work on which WaveLock builds. Fifteen publications from the project's reference collection were read in full (notes/papers_index.md); additional sources for specific techniques (face detection and recognition, DTW, smoothing, statistics) were verified individually. @fig:taxonomy groups the literature into five themes, which structure @sec:survey.

![Taxonomy of the literature surveyed for WaveLock, grouped by theme (first author and year).](../figures/fig_survey_taxonomy.png){#fig:taxonomy width=15.8cm}

## Comprehensive Survey {#sec:survey}

### Attacks on knowledge-based authentication {#sec:survey-attacks}

The case for gesture-based and biometric authentication starts from the weaknesses of memorised secrets.

**Shoulder surfing.** Tari et al. measured real and perceived shoulder-surfing risk in a laboratory experiment with 20 participants. The participants observed a "victim" entering a dictionary password, a non-dictionary password and the graphical Passfaces scheme with mouse or keyboard input [@tari2006shoulder]. Observers recalled on average 3.65 of five characters of the non-dictionary passwords and 3.1 of five faces when Passfaces was entered with the mouse, but only 0.55 when it was entered with the keyboard. The study shows that observation attacks are practical and that the *entry method*, not only the secret, determines how much an observer learns. This matters directly for in-air gestures, which are performed in the open.

**Smudge attacks.** Aviv et al. showed that touch screens leak secrets even without an observer [@aviv2010smudge]. Photographing the oily residue on a smartphone screen revealed the Android unlock pattern partially in 92% and completely in 68% of the tested lighting and camera setups. Even under deliberately poor conditions it was recovered partially in 37% and fully in 14%. Contactless input such as an in-air gesture leaves no such residue.

### In-air gesture authentication with dedicated sensors {#sec:survey-inair}

**AirAuth.** Aumi and Kratz presented one of the first in-air gesture authentication systems [@aumi2014airauth]. A short-range depth camera on a tablet tracks the 3-D positions of the five fingertips and the hand centre. The user enrols by performing a self-chosen gesture three times, and a later attempt is accepted when its DTW distance to the stored template falls below a threshold. In a 15-participant study, per-gesture accuracy ranged from about 0.95 to 1.00, with 100% for user-defined gestures. The paper motivates the approach with shoulder-surfing and smudge attacks and with the lower memory burden of a gesture. It does not, however, report a forgery experiment, and its decision rests on a single trajectory distance. Its design is examined in @sec:existing-1.

**Leap Password.** Chahar et al. combined three kinds of information captured by a Leap Motion controller [@chahar2015leap]: the lengths of ten fingers and widths of two palms (physiological), the five intervals between six finger-tap gestures (behavioural), and the tapped finger sequence itself, compared with the enrolled sequence by Levenshtein edit distance (knowledge). Features were selected with Conditional Mutual Information Maximisation and classified with naive Bayes, a neural network and a random decision forest, whose scores were fused. On 150 subjects the best fusion reached a genuine accept rate of 81.17% at 1% FAR.

Importantly, the authors also recorded 450 spoofing attempts by three trained impostors who had been shown each password. 8% of these attempts were accepted, which the authors attributed partly to sensor noise and partly to the assumption that the password had been observed. The thumbs were consistently mis-tracked by the sensor. This is the closest precedent to WaveLock: it combines a finger-sequence secret with hand geometry and timing, and it shows that such a combination still admits some observers (@sec:existing-2).

**DTW-KNN with feature selection.** Shin et al. extracted 246 hand features (positions, directions and velocities of finger bones) from a Leap Motion controller and kept the subset that individually exceeded 80% accuracy [@shin2022dtwknn]. A DTW-based k-nearest-neighbour classifier then authenticated the user. With 25 participants and 20 gestures each (500 samples), the system reached 96.73% accuracy with a FAR of 1.25% and an FRR of 3.62%. No attacker who had observed the gesture was tested.

**In-air signatures.** Guerra-Segura et al. built a 100-user database of in-air signatures captured with a Leap Motion controller [@guerrasegura2021inair]. Each user contributed ten genuine signatures, and the two most skilled users produced ten forgeries of each user's signature. A least-squares SVM on segment-based features achieved an equal error rate of 0.25% against zero-effort impostors and 1.20% against these active impostors. The study also reported practical costs: users needed about five minutes to learn to sign in the air, and four users could not enrol (failure-to-enrol rate 3.8%). Its separate reporting of zero-effort and active-impostor results is a model for WaveLock's own evaluation plan.

Guo and Sato used smartphone inertial sensors to record in-air signatures and applied DTW to tell a person's dominant-hand signatures from their non-dominant-hand ones [@guo2023traceable]. With four participants and 80 samples they reported 100% accuracy and 0% EER, a result limited by the very small dataset.

**Adding a trait an observer cannot copy.** Behera et al. addressed shoulder surfing directly by combining 3-D fingertip motion during an air signature with EEG responses recorded by a 14-electrode headband [@behera2021robust]. Signatures hidden within random scribbles were first spotted from geometric features (91.0% spotting accuracy) and then verified from the EEG signal, with 95.5% accuracy using hidden Markov models and 98.5% using random forests on 20 users. The idea of adding an uncopyable trait is shared with WaveLock, but the EEG headset is impractical for everyday login.

### Skeleton-based hand gesture recognition {#sec:survey-recognition}

Gesture *recognition* asks which gesture was performed, not who performed it. It nevertheless supplies the matching techniques used for authentication.

**DTW template matching.** Plouffe and Cretu segmented the hand in Kinect depth data, located fingertips with the k-curvature algorithm, and used DTW both to select candidate gestures and to recognise them against pre-recorded references [@plouffe2016static]. They reached an average recognition rate of 92.4% over 55 static and dynamic gestures. Their work shows that DTW on fingertip trajectories is effective for comparing gestures performed at different speeds, the property WaveLock's gate G1 relies on.

**Learned recognition.** Devineau et al. classified sequences of hand-skeleton joints with a convolutional neural network with parallel branches and residual connections, using no depth images [@devineau2018deep]. On the DHG dataset (2,800 sequences from 28 participants) they reached 91.28% accuracy for 14 gesture classes and 84.35% for 28.

Okano et al. released the DHGD dataset of nine dynamic gestures from 30 participants, with 3-D keypoints extracted by MediaPipe Hands, and reported 92.41% accuracy (94.35% with test-time augmentation) for an ST-GCN graph convolutional network [@okano2024dhgd].

These learned models need many labelled examples per class. An authentication system instead has five samples of one user's private gesture, which is why template matching with per-user thresholds, rather than a trained classifier, is the natural fit for WaveLock.

### Physiological and behavioural hand traits {#sec:survey-traits}

**Hand geometry.** Sanchez-Reillo et al. identified people from photographs of the hand placed on a platform with guiding pegs and a side mirror, using up to 25 measurements of finger widths and lengths, palm and inter-finger distances [@sanchezreillo2000hand]. On 20 people with ten photographs each, Gaussian mixture models classified up to 97% correctly, and verification error rates stayed well below 10%. The authors considered hand geometry suitable for medium-security applications. The method depends on contact and a fixed posture, which an in-air system cannot impose. WaveLock therefore uses ratios between landmarks of the rigid palm plate, which do not depend on scale and change less with finger posture (@sec:anthropometrics).

**Movement smoothness.** Flash and Hogan showed experimentally that unconstrained arm movements follow trajectories that minimise the integrated squared jerk (the rate of change of acceleration). The predicted smooth paths and bell-shaped speed profiles agreed with measurements within experimental error [@flash1985coordination]. This minimum-jerk model is the basis of WaveLock's kinematic check: a practised gesture should be smooth, while a hesitant imitation should show higher jerk or pauses.

### Fusion of multiple matchers {#sec:survey-fusion}

Kittler et al. derived the common rules for combining classifiers (product, sum, minimum, maximum, median and majority vote) from one theoretical framework [@kittler1998combining]. In a multimodal identity-verification experiment on 37 users, the sum rule reduced the equal error rate to 0.7%, against 1.4% for the best single modality (speech). Their sensitivity analysis showed that the sum rule is the most robust to estimation errors.

WaveLock uses a weighted sum only *within* the gesture modality (the fused gesture score $S_{\mathrm{macro}}$). Across modalities it uses a conjunction of decisions, which is stricter than any score-level rule. Its consequences are discussed in @sec:discussion.

### Enabling technology {#sec:survey-tools}

Three pre-trained models make a webcam-only system feasible:
- **MediaPipe Hands** detects the palm and then predicts 21 hand landmarks with x, y and relative depth from a single RGB frame, in real time on mobile hardware [@zhang2020mediapipe].
- **YuNet** is a face detector with 75,856 parameters that runs at millisecond speed on a CPU [@wu2023yunet].
- **SFace** trains face embeddings with a sigmoid-constrained hypersphere loss designed for robustness to noisy training labels [@zhong2021sface].

For matching, the dtaidistance library provides a fast multi-dimensional DTW implementation [@meert2020dtaidistance]; its dependent variant, in which all dimensions share one warping path, is discussed by Shokoohi-Yekta et al. [@shokoohi2017mdtw].

## Summary and Findings of 2.1 in Tabular Format {#sec:survey-table}

@tbl:survey summarises the surveyed systems that authenticate or recognise people or gestures. Reported results are copied from the papers. They come from different sensors, datasets and protocols, so they are not directly comparable with one another or with WaveLock.

| Work | Sensor / input | Method | Data | Reported result | Limitation for WaveLock's goal |
|---|---|---|---|---|---|
| Aumi and Kratz, 2014 [@aumi2014airauth] | Depth camera; 5 fingertips + hand centre | DTW to an enrolled template, threshold | 15 participants | per-gesture accuracy ≈ 0.95-1.00 | special sensor; trajectory only; no forgery test |
| Chahar et al., 2015 [@chahar2015leap] | Leap Motion | finger lengths, palm widths, tap timing, edit distance of tap sequence; CMIM + classifier fusion | 150 subjects; 450 spoof attempts | 81.17% GAR at 1% FAR; 8% of observed-password spoofs accepted | special sensor; observers still succeed |
| Shin et al., 2022 [@shin2022dtwknn] | Leap Motion | 246 features, selection, DTW-based KNN | 25 participants, 500 samples | 96.73% accuracy; FAR 1.25%, FRR 3.62% | special sensor; no observer attack |
| Guerra-Segura et al., 2021 [@guerrasegura2021inair] | Leap Motion | segment features, LS-SVM | 100 users, 10 genuine + 10 forged each | EER 0.25% (zero effort), 1.20% (active impostors) | special sensor; 3.8% failed to enrol |
| Guo and Sato, 2023 [@guo2023traceable] | Smartphone IMU | DTW, dominant vs non-dominant hand | 4 participants, 80 samples | 100% accuracy, 0% EER | very small dataset |
| Behera et al., 2021 [@behera2021robust] | Motion sensor + 14-electrode EEG | signature spotting, HMM / RF on EEG | 20 users | 95.5% (HMM), 98.5% (RF) | EEG headset required |
| Sanchez-Reillo et al., 2000 [@sanchezreillo2000hand] | CCD camera, peg platform | up to 25 hand measurements; GMM, RBF, distances | 20 people × 10 photos | up to 97% classification; verification errors well below 10% | contact platform; static trait |
| Plouffe and Cretu, 2016 [@plouffe2016static] | Kinect depth | contour, k-curvature fingertips, DTW | 55 gestures | 92.4% average recognition | recognition, not authentication |
| Devineau et al., 2018 [@devineau2018deep] | Hand skeleton (DHG) | parallel-branch CNN | 28 participants, 2,800 sequences | 91.28% (14 classes), 84.35% (28) | needs labelled training data |
| Okano et al., 2024 [@okano2024dhgd] | Kinect + MediaPipe Hands keypoints | ST-GCN | 30 participants, 900 sequences | 92.41% (94.35% with augmentation) | recognition, not authentication |
| Kittler et al., 1998 [@kittler1998combining] | face + speech (M2VTS) | classifier combination rules | 37 users | sum rule EER 0.7% vs 1.4% best single | fusion theory, not gestures |

: Summary of the surveyed systems (results as reported in each paper; not directly comparable). {#tbl:survey}

The main findings of the survey are:
1. **Dedicated sensors.** In-air and gesture-based authentication has been demonstrated repeatedly, but with depth cameras, Leap Motion controllers, inertial sensors or EEG rather than an ordinary webcam.
2. **Observers succeed against fusion too.** Where attackers who knew the secret were tested, they succeeded at a measurable rate (8% for Leap Password), even with physiological and behavioural features combined.
3. **Separate attack reporting is rare.** Only some studies report zero-effort and active-impostor results separately; most report a single accuracy figure on genuine and random-impostor data.
4. **Hand geometry works but needs contact.** It is an established trait, but classical systems measure it on a contact platform in a fixed posture.
5. **A basis exists for each WaveLock component.** DTW is a proven matcher for gestures performed at varying speeds; the minimum-jerk model supports kinematic checks; sum-rule fusion is robust.

## Challenges {#sec:challenges}

The survey points to the following challenges for a webcam-only gesture authentication system:
- **Tracking precision.** A monocular RGB tracker estimates depth only relative to the wrist and is noisier than a dedicated sensor. Features that need differentiation (velocity, jerk) amplify that noise.
- **Few enrolment samples.** A user will perform the gesture only a few times at registration, so thresholds must be calibrated per user from very few genuine comparisons, without impostor data.
- **The informed attacker.** An observer who has watched the gesture defeats the knowledge factor. Resistance must come from traits that cannot be copied by watching: the hand's proportions, the motor pattern of a practised movement, and the face.
- **Spoofing of the added traits.** A face check can be presented with a photograph unless liveness is verified, and look-alike relatives score close to the genuine user.
- **Usability.** Strict thresholds reject genuine users, and users differ in how consistently they perform a gesture.
- **Evaluation.** Without a multi-user dataset of genuine attempts and informed attacks, security claims cannot be measured. Results must state the attacker model and report each attack type separately.

## Motivation of the Project Work {#sec:motivation}

These challenges motivated the design choices of WaveLock:
- **Webcam only.** It uses a standard webcam with MediaPipe Hands, so it can run on any laptop.
- **Gesture verified beyond its trajectory.** Finger states, finger-transition order, worst segment and wrist path are checked, so an imitation that only approximates the motion is rejected.
- **Hand anatomy, movement and face.** The gesture is bound to the hand's anatomy and movement and to the user's face, addressing the observer attack that defeated earlier fusion systems.
- **Robust per-user calibration.** Thresholds are calibrated from five samples with robust statistics, so each user gets limits matched to their own consistency.
- **Honest evaluation.** It was set as a goal from the start. The first-semester evaluation is therefore reported as preliminary and simulated, per attack type, and the second semester is devoted to a real-user study and liveness detection.
