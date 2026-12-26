# Papers index (built 2026-10-02 from the PDFs in "Reasearch papers/")

Rule (CLAUDE.md): after this index exists, the chapters use it instead of re-reading the PDFs. Every fact below was read from the PDF itself (text layer, or page images for AirAuth and the hand-geometry paper). Numbers are the papers' own reported results, not WaveLock results. Bibliographic data comes from the PDF; external references at the end were verified online on 2026-10-02.

Key = citation key used in report/references.json.

| Key | PDF | Reference (IEEE style) |
|---|---|---|
| aumi2014airauth | AirAuth.pdf (scanned) | M. T. I. Aumi and S. Kratz, "AirAuth: A biometric authentication system using in-air hand gestures," in *CHI '14 Extended Abstracts on Human Factors in Computing Systems*, Toronto, ON, Canada, 2014, pp. 499–502, doi: 10.1145/2559206.2574797. |
| chahar2015leap | A_Leap_Password_based_verification_system.pdf | A. Chahar, S. Yadav, I. Nigam, R. Singh and M. Vatsa, "A Leap Password based verification system," in *Proc. IEEE 7th Int. Conf. Biometrics Theory, Applications and Systems (BTAS)*, Arlington, VA, USA, 2015. (Venue verified online: iab-rubric.org paper listing, dblp.) |
| behera2021robust | A_Robust_Biometric_Authentication_System_... | S. K. Behera, P. Kumar, D. P. Dogra and P. P. Roy, "A robust biometric authentication system for handheld electronic devices by intelligently combining 3D finger motions and cerebral responses," *IEEE Trans. Consum. Electron.*, vol. 67, no. 1, pp. 58–67, Feb. 2021, doi: 10.1109/TCE.2021.3055419. |
| tari2006shoulder | A_comparison_of_perceived_and_real_shoulder-surfin.pdf | F. Tari, A. A. Ozok and S. H. Holden, "A comparison of perceived and real shoulder-surfing risks between alphanumeric and graphical passwords," in *Proc. Symp. Usable Privacy and Security (SOUPS)*, Pittsburgh, PA, USA, 2006. |
| sanchezreillo2000hand | Biometric_identification_through_hand_geometry_measurements.pdf (scanned font) | R. Sanchez-Reillo, C. Sanchez-Avila and A. Gonzalez-Marcos, "Biometric identification through hand geometry measurements," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 22, no. 10, pp. 1168–1171, Oct. 2000. |
| okano2024dhgd | DHGD_Dynamic_Hand_Gesture_Dataset_... | M. Okano, J.-Q. Liu, T. Tateyama and Y.-W. Chen, "DHGD: Dynamic hand gesture dataset for skeleton-based gesture recognition and baseline evaluations," in *Proc. IEEE Int. Conf. Consumer Electronics (ICCE)*, 2024, doi: 10.1109/ICCE59016.2024.10444226. |
| devineau2018deep | Deep Learning for Hand Gesture Recognition on Skeletal Data.pdf and Deep_Learning_for_... (same paper: HAL preprint and IEEE version) | G. Devineau, W. Xi, F. Moutarde and J. Yang, "Deep learning for hand gesture recognition on skeletal data," in *Proc. 13th IEEE Int. Conf. Automatic Face & Gesture Recognition (FG 2018)*, Xi'an, China, 2018, pp. 106–113, doi: 10.1109/FG.2018.00025. |
| shin2022dtwknn | Hand Gesture Authentication Using Optimal Feature Selection and DTW based KNN.pdf | J. Shin, M. A. M. Hasan and M. Maniruzzaman, "Hand gesture authentication using optimal feature selection and dynamic time warping based K-nearest neighbor," in *Proc. 5th Int. Conf. Electronics, Communications and Control Engineering (ICECC 2022)*, Higashi-ku, Japan, Mar. 2022. |
| guerrasegura2021inair | In-air signature verification system using Leap Motion.pdf | E. Guerra-Segura, A. Ortega-Pérez and C. M. Travieso, "In-air signature verification system using Leap Motion," *Expert Syst. Appl.*, vol. 165, Art. no. 113797, 2021, doi: 10.1016/j.eswa.2020.113797. |
| zhang2020mediapipe | Mediapipe .pdf | F. Zhang, V. Bazarevsky, A. Vakunov, A. Tkachenka, G. Sung, C.-L. Chang and M. Grundmann, "MediaPipe Hands: On-device real-time hand tracking," arXiv:2006.10214, 2020. |
| kittler1998combining | On_combining_classifiers.pdf | J. Kittler, M. Hatef, R. P. W. Duin and J. Matas, "On combining classifiers," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 20, no. 3, pp. 226–239, Mar. 1998. |
| aviv2010smudge | Smudge_Attacks_on_Smartphone_Touch_Screens.pdf | A. J. Aviv, K. Gibson, E. Mossop, M. Blaze and J. M. Smith, "Smudge attacks on smartphone touch screens," in *Proc. 4th USENIX Workshop on Offensive Technologies (WOOT '10)*, 2010. |
| plouffe2016static | Static_and_Dynamic_Hand_Gesture_Recognition_in_Depth_Data_Using_DTW.pdf | G. Plouffe and A.-M. Cretu, "Static and dynamic hand gesture recognition in depth data using dynamic time warping," *IEEE Trans. Instrum. Meas.*, vol. 65, no. 2, pp. 305–316, Feb. 2016. |
| flash1985coordination | The_coordation_of_arm_movements.pdf | T. Flash and N. Hogan, "The coordination of arm movements: An experimentally confirmed mathematical model," *J. Neurosci.*, vol. 5, no. 7, pp. 1688–1703, Jul. 1985. |
| guo2023traceable | Traceable_In-Air_Signature_3D_Restoration_... | Y. Guo and H. Sato, "Traceable in-air signature 3D restoration record structure and in-air dominant hand biometric based on dynamic time warping algorithm," in *Proc. 6th Int. Conf. Artificial Intelligence and Big Data (ICAIBD)*, 2023, pp. 822–829. |

## Per-paper notes

### aumi2014airauth: AirAuth (CHI 2014 Interactivity)
- **Sensor:** Creative Senz3D short-range depth camera on a tablet; Intel Perceptual Computing SDK.
- **Features:** 3-D positions of the five fingertips and the hand centre (six points), normalised and mean-shifted.
- **Method:** enrolment of the gesture three times to create a template; DTW distance to the template compared with a threshold ε (accept if below); optional template update (conceptual diagram, Fig. 4 of the paper). Gestures are segmented by a distance threshold from the screen.
- **Results:** user study with 15 participants; per-gesture accuracy between about 0.95 and 1.00, and 100% for user-defined gestures ("sign", "complex").
- **Motivation:** shoulder-surfing and smudge attacks on passwords; lower memory burden.
- **Limitations (for our survey):** a short demonstration paper; dedicated depth sensor; no explicit check of finger order, hand anatomy or kinematics; small study, no forgery experiment reported.

### chahar2015leap: Leap Password (IIIT-Delhi)
- **Sensor:** Leap Motion (120 fps, 10⁻⁴ m resolution).
- **Features:** a "Leap Password" of six finger-tap gestures. Physiological: lengths of 10 fingers and widths of 2 palms. Behavioural: 5 inter-gesture times. The password itself is matched by Levenshtein edit distance with a higher penalty for substitution.
- **Method:** CMIM feature selection; Naive Bayes, neural network and random decision forest classifiers; weighted match-score fusion.
- **Data:** 150 subjects, 1,725 samples including 450 spoofing attempts by three trained impostors who were shown the password (shoulder-surfing model).
- **Results:** 81.17% GAR at 1% FAR (RDF + NNET weighted fusion). 8% of spoofing attempts gained access, attributed to sensor noise and the shoulder-surfing assumption. Thumbs were consistently mis-tracked.
- **Relevance:** closest precedent for combining a finger-sequence secret (edit distance) with hand geometry and timing; shows that an observer can still succeed against such a fusion.

### behera2021robust: 3-D finger motion + EEG (IEEE Trans. Consum. Electron. 2021)
- **Sensors:** a motion sensor for the index fingertip during air signatures, plus a 14-electrode EEG headband.
- **Method:** air signatures hidden in random scribbles are first spotted (heuristic on 3-D geometric features), then verified from EEG responses with HMM and random forest classifiers.
- **Data:** 20 users (12 male, 8 female).
- **Results:** spotting accuracy 91.0%; verification accuracy 95.5% (HMM) and 98.5% (RF).
- **Motivation:** existing gesture systems are prone to shoulder surfing; cerebral activity adds a trait an observer cannot copy.
- **Limitations:** requires an EEG headset; small dataset.

### tari2006shoulder: shoulder-surfing study (SOUPS 2006)
- **Design:** laboratory experiment with 20 participants trying to shoulder-surf a dictionary password, a non-dictionary password and Passfaces (mouse vs keyboard entry).
- **Results:** characters recovered out of five: about 3.65 for non-dictionary passwords, 3.1 for Passfaces with mouse, 1.3 for dictionary passwords and 0.55 for Passfaces with keyboard. Non-dictionary passwords and mouse-entered Passfaces were the most vulnerable.
- **Relevance:** evidence that observation attacks on knowledge-based secrets are practical.

### sanchezreillo2000hand: hand geometry (IEEE TPAMI 2000)
- **Sensor:** colour CCD camera photographing the hand on a platform with six guiding pegs and a side mirror (640 × 480).
- **Features:** finger widths and lengths, palm and inter-finger measurements; 25 features, reduced to 21, 15 and 9.
- **Classifiers:** Euclidean distance, Hamming distance, Gaussian mixture models (GMM) and RBF networks.
- **Data:** 20 people × 10 photographs taken over three months.
- **Results:** classification up to 97% (GMM, 21 features, 5 enrolment images). Verification error rates "much below 10 percent", with GMM best. Hand geometry is presented as suitable for medium-security use.
- **Limitations:** a contact platform with pegs and a fixed posture; static trait.

### okano2024dhgd: DHGD dataset (IEEE ICCE 2024)
- **Data:** nine dynamic hand gestures from 30 participants × 5 repetitions = 900 sequences (the abstract says twenty participants; the body and conclusion say thirty), recorded with a Kinect RGB-D camera at 0.9 m.
- **Method:** 3-D keypoints from MediaPipe Hands; ST-GCN baseline.
- **Results:** recognition accuracy 92.41%, and 94.35% with test-time augmentation.
- **Relevance:** MediaPipe Hands skeletons as input for gesture recognition (not authentication).

### devineau2018deep: CNN on hand skeletons (IEEE FG 2018)
- **Method:** a CNN with parallel convolution branches and residual connections, on hand-skeletal joint sequences only (no depth image).
- **Data:** DHG dataset (SHREC 2017): 2,800 sequences from 28 participants, split 70/30.
- **Results:** 91.28% accuracy for 14 gesture classes and 84.35% for 28.
- **Relevance:** learned recognition of skeleton sequences; needs training data, solves classification of *what* gesture rather than *who*.

### shin2022dtwknn: DTW-KNN gesture authentication (ICECC 2022)
- **Sensor:** Leap Motion.
- **Method:** 246 hand features (positions, directions, velocities of finger bones); feature selection keeps those above 80% individual accuracy (27 features); a DTW-based k-nearest-neighbour classifier.
- **Data:** 25 participants × 20 gestures = 500 samples.
- **Results:** 96.73% accuracy, 1.25% FAR, 3.62% FRR.
- **Limitations:** dedicated sensor; no forgery (shoulder-surfing) test reported.

### guerrasegura2021inair: Leap Motion in-air signatures (Expert Syst. Appl. 2021)
- **Data:** 100 users, each with 10 genuine signatures and 10 forgeries; the forgeries were made by the two most skilled users.
- **Method:** in-air signature strokes from the Leap Motion; 21 features over temporal segments; least-squares SVM.
- **Results:** EER 0.25% against zero-effort impostors and 1.20% against active impostors. Failure-to-enrol rate 3.8% (4 users could not enrol). Users needed about 5 minutes to learn to sign in the air.
- **Relevance:** clearest example of separate zero-effort and active-impostor evaluation.

### zhang2020mediapipe: MediaPipe Hands (arXiv 2020)
- **Pipeline:** a palm detector (bounding box), then a hand landmark model predicting 21 2.5-D landmarks (x, y and relative depth) from a single RGB image. Real-time on mobile GPUs; open source.
- **Training:** real-world and synthetic data (MSE normalised by palm size: 16.1% real only, 25.7% synthetic only, 13.4% combined).
- **Relevance:** the hand tracker used by WaveLock.

### kittler1998combining: classifier combination (IEEE TPAMI 1998)
- **Contribution:** a theoretical framework deriving the product, sum, min, max, median and majority-vote rules.
- **Results:** in experiments the sum rule performed best. On M2VTS multimodal identity verification (37 users), EERs were frontal face 12.2%, profile 8.5% and speech 1.4%, against 0.7% for the sum rule and 1.4% for the product rule. The sum rule is the most resilient to estimation errors.
- **Relevance:** the basis for score-level fusion in multimodal biometrics.

### aviv2010smudge: smudge attacks (WOOT 2010)
- **Experiment:** photographing oily residues on smartphone screens to recover Android unlock patterns.
- **Results:** a pattern was partially identifiable in 92% and fully in 68% of lighting and camera setups. Even in the worst condition, it was partially recoverable in 37% and fully in 14%.
- **Relevance:** contact-based secrets leave physical traces; in-air gestures leave none.

### plouffe2016static: DTW gesture recognition in depth data (IEEE TIM 2016)
- **Sensor:** Kinect depth data.
- **Method:** hand segmentation as the closest object, a fast contour search, k-curvature fingertip detection, and DTW to select candidates and recognise gestures against pre-recorded references.
- **Results:** average recognition 92.4% over 55 static and dynamic gestures; similar to the state of the art on sign-language alphabets.
- **Relevance:** DTW template matching for gestures (recognition, not authentication).

### flash1985coordination: minimum-jerk model (J. Neurosci. 1985)
- **Finding:** unconstrained point-to-point arm movements follow trajectories that minimise the integral of squared jerk; predicted and measured trajectories agree within experimental error (e.g. curvature errors under 4-8%). Hand paths are smooth, with bell-shaped speed profiles.
- **Relevance:** the theoretical basis for the jerk-based kinematic check (cited in the docstring of utils/kinematics.py).

### guo2023traceable: dominant-hand in-air signatures (ICAIBD 2023)
- **Method:** smartphone accelerometer/gyroscope in-air signatures; DTW distance used to separate dominant from non-dominant hand signatures; traceable 3-D restoration record for auditing.
- **Data:** 4 participants × 20 signatures = 80 samples.
- **Results:** 100% accuracy with at least 6 training samples and 0% EER for the available participants.
- **Limitations:** very small dataset.

### Team paper (not a cited source)
`docs/WaveLock- Multilayer Gesture Authentication.pdf`: "WaveLock: Multilayer Gesture Authentication Using Hand Anthropometrics and Neuromotor Kinematics", by K. S. L. Prasanna, M. Sai Mani, D. Srikar Rao, R. Gautama and K. Vedhamsh (Amrita School of Computing, Amaravati). Listed under List of Publications; status [TODO]. Note: it quotes Guerra-Segura et al. as 1.50% EER against skilled forgers, whereas that paper reports 1.20%. The report uses 1.20% from the source.

## Verified external references (not in the folder)

| Key | Reference | Verified via |
|---|---|---|
| zhong2021sface | Y. Zhong, W. Deng, J. Hu, D. Zhao, X. Li and D. Wen, "SFace: Sigmoid-constrained hypersphere loss for robust face recognition," *IEEE Trans. Image Process.*, vol. 30, pp. 2587–2598, 2021, doi: 10.1109/TIP.2020.3048632. | IEEE Xplore / arXiv 2205.12010 |
| wu2023yunet | W. Wu, H. Peng and S. Yu, "YuNet: A tiny millisecond-level face detector," *Mach. Intell. Res.*, vol. 20, no. 5, pp. 656–665, 2023, doi: 10.1007/s11633-023-1423-y. | Springer |
| meert2020dtaidistance | W. Meert, K. Hendrickx, T. Van Craenendonck, P. Robberechts, H. Blockeel and J. Davis, "DTAIDistance," Zenodo, 2020, doi: 10.5281/zenodo.7158824. | NASA ADS / Zenodo |
| shokoohi2017mdtw | M. Shokoohi-Yekta, B. Hu, H. Jin, J. Wang and E. Keogh, "Generalizing DTW to the multi-dimensional case requires an adaptive approach," *Data Min. Knowl. Discov.*, vol. 31, pp. 1–31, 2017, doi: 10.1007/s10618-016-0455-0. | Springer |
| savitzky1964smoothing | A. Savitzky and M. J. E. Golay, "Smoothing and differentiation of data by simplified least squares procedures," *Anal. Chem.*, vol. 36, no. 8, pp. 1627–1639, 1964, doi: 10.1021/ac60214a047. | multiple bibliographic sources |
| clopper1934 | C. J. Clopper and E. S. Pearson, "The use of confidence or fiducial limits illustrated in the case of the binomial," *Biometrika*, vol. 26, no. 4, pp. 404–413, 1934, doi: 10.1093/biomet/26.4.404. | Oxford / DeepDyve |
| iso30107-3 | ISO/IEC 30107-3:2017, *Information technology — Biometric presentation attack detection — Part 3: Testing and reporting*. | ISO / BSI catalogue |
| leys2013outliers | C. Leys, C. Ley, O. Klein, P. Bernard and L. Licata, "Detecting outliers: Do not use standard deviation around the mean, use absolute deviation around the median," *J. Exp. Social Psychol.*, vol. 49, no. 4, pp. 764–766, 2013, doi: 10.1016/j.jesp.2013.03.013. Used for: 2.5 as the moderately conservative MAD cut-off (4.4.3). | ResearchGate / Semantic Scholar (2026-10-02) |
| levenshtein1966 | V. I. Levenshtein, "Binary codes capable of correcting deletions, insertions and reversals," *Soviet Physics Doklady*, vol. 10, no. 8, pp. 707–710, 1966. | cited in chahar2015leap reference list |

## Themes for Chapter 2
1. Observation and residue attacks on knowledge-based login: tari2006shoulder, aviv2010smudge.
2. In-air / 3-D gesture authentication with dedicated sensors: aumi2014airauth (depth), chahar2015leap, shin2022dtwknn, guerrasegura2021inair (Leap Motion), guo2023traceable (IMU), behera2021robust (motion + EEG).
3. Skeleton-based gesture recognition: plouffe2016static (DTW, depth), devineau2018deep (CNN), okano2024dhgd (MediaPipe skeletons, ST-GCN).
4. Hand geometry biometrics: sanchezreillo2000hand.
5. Motor control and kinematics: flash1985coordination.
6. Multimodal fusion: kittler1998combining.
7. Enabling technology: zhang2020mediapipe, wu2023yunet, zhong2021sface.
