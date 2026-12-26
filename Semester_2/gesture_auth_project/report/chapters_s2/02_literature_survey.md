# Literature Survey {#sec:ch-literature}

The first-semester report surveyed in-air gesture authentication, skeleton-based gesture recognition, physiological and behavioural hand traits, the fusion of matchers and the models that make a webcam-only system possible. That survey is summarised briefly in @sec:survey-recap. The work of the second semester raised questions that the first survey did not cover:

- how presentation attacks on the face are detected;
- how biometric performance should be tested and reported when data are scarce;
- how stored templates may safely adapt over time;
- how stored templates should be protected;
- how the active part of a recording can be located.

The sources for these topics were read in full where an open copy existed and otherwise only for what their abstract or catalogue entry states (notes/papers_index.md). @fig:s2-survey-topics groups the literature of both semesters by topic.

![Topics of the literature survey. The upper row repeats the five themes of the first-semester survey; the lower row lists the topics added for the second semester, each with the sources used (first author and year).](../figures_s2/fig_s2_survey_topics.png){#fig:s2-survey-topics width=15.8cm}

## Comprehensive Survey {#sec:survey}

### Recap of the first-semester survey {#sec:survey-recap}

Observation and residue attacks motivate authentication methods other than memorised secrets. Observers recovered on average 3.65 of five characters of non-dictionary passwords in a shoulder-surfing study [@tari2006shoulder], and photographs of screen residue revealed Android unlock patterns [@aviv2010smudge]. In-air gesture authentication had been demonstrated with dedicated sensors. AirAuth compared depth-camera fingertip trajectories by dynamic time warping (DTW) [@aumi2014airauth]. Leap Password fused finger lengths, tap timing and the edit distance of a tapped finger sequence, yet still accepted 8% of the spoofing attempts of impostors who had been shown the password [@chahar2015leap]. A DTW-based k-nearest-neighbour (KNN) classifier on Leap Motion features reached 96.73% accuracy on 25 participants [@shin2022dtwknn]. In-air signature studies reported zero-effort and active-impostor results separately [@guerrasegura2021inair] or used very small datasets [@guo2023traceable], and one system added electroencephalography to resist observers [@behera2021robust].

Gesture recognition supplied the matching techniques: DTW on fingertip trajectories [@plouffe2016static] and learned classifiers that need many labelled examples per class [@devineau2018deep; @okano2024dhgd]. Hand geometry is an established trait when measured on a contact platform [@sanchezreillo2000hand], and the minimum-jerk model of smooth arm movement [@flash1985coordination] supports a kinematic check. The sum rule is the most robust of the common classifier-combination rules [@kittler1998combining]. MediaPipe Hands [@zhang2020mediapipe], the YuNet detector [@wu2023yunet] and the SFace recogniser [@zhong2021sface] make a webcam-only multimodal system feasible. The first survey closed with two challenges that the second semester had to address: a face check can be presented with a photograph unless liveness is verified, and security claims cannot be measured without a multi-user dataset of genuine attempts and informed attacks.

### Face presentation attacks and their detection {#sec:survey-pad}

**Presentation attacks.** Ramachandra and Busch surveyed presentation attack detection (PAD) for face recognition [@ramachandra2017]. They list the attack artefacts studied in the literature: printed photographs, photographs shown on an electronic display, videos replayed on a display and three-dimensional face masks. Following the ISO/IEC 30107 terminology, they define PAD as the automated determination of a presentation attack. Liveness detection, the measurement of anatomical characteristics or of involuntary or voluntary reactions to decide whether a sample comes from a living subject present at capture, is in their account a subset of PAD rather than a synonym for it. They divide PAD methods into hardware-based approaches (dedicated sensors, blink detection, challenge-response) and software-based approaches that analyse the captured image.

**Texture-based detection.** Chingovska et al. stated the problem in its simplest form: spoofing a face recognition system needs only a photograph of the user [@chingovska2012]. They introduced the public REPLAY-ATTACK database, which contains real-access and attack videos of 50 identities, with attacks made from printed photographs and from photographs and videos shown on phone and tablet screens, and 1,200 videos in its spoofing protocol. A counter-measure based on local binary pattern (LBP) texture features reached a half total error rate (HTER) of about 15%, which the authors described as moderate discriminability across the attack types. The database also showed that a baseline face recognition system without PAD was vulnerable to these attacks.

**Testing PAD.** ISO/IEC 30107-3 establishes principles and methods for assessing the performance of PAD mechanisms, rules for reporting PAD test results and a classification of known attack types [@iso30107-3]. It covers attacks at the capture device during presentation and leaves specific PAD mechanisms and system-level security outside its scope. A claim that a countermeasure stops photographs or videos therefore requires attack presentations made with real artefacts and reported in this way.

### Liveness by motion and challenge-response {#sec:survey-liveness}

**Spontaneous motion.** Pan et al. detected spontaneous eye blinks to separate live faces from photographs, using only a generic webcam and no extra hardware [@pan2007]. Blink detection was formulated as inference in an undirected conditional graphical model with an "eye closity" measure learned by AdaBoost. Because blinking happens without being requested, the method needs no cooperation from the user.

**Prompted motion.** Kollreider et al. combined a real-time face and mouth detector with motion analysis to build "liveness" verification barriers [@kollreider2007]. One barrier works in a text-prompted dialogue: the person utters a digit sequence, the lip movement is classified by a support vector machine, and the system checks whether the observed lip dynamics fit the prompt. The authors favoured a randomly prompted sequence over a fixed one, because a known utterance can be recorded in advance. They also described an earlier barrier for which any head movement suffices, because it exploits the three-dimensional structure of a real face. Their liveness experiments simulated the digit-prompted scenario on the XM2VTS database.

**Limits.** Ramachandra and Busch noted that blink detection and challenge-response "demand a high level of user cooperation" and that their performance is limited to the simple photograph attack [@ramachandra2017]. A mask with the eye region cut out or a replayed video can defeat blink detection. A randomised challenge raises the bar for a pre-recorded video, but it does not stop an attacker who can respond live.

### Testing and reporting biometric performance {#sec:survey-testing}

**Best practice.** Mansfield and Wayman summarised best practice for technical performance testing of biometric devices [@mansfield2002]. Three of their points bear directly on WaveLock's second-semester evaluation:

- **Zero-effort attempts.** An impostor attempt is "zero-effort" when a person submits their own biometric as if verifying against their own template. Where impostors can easily imitate the biometric, as with signatures, a second measure based on active impostor attempts may be required.
- **Test size.** By the "Rule of 3", zero errors in $N$ independent trials establish an error rate of at most about $3/N$ at 95% confidence, so 300 error-free trials support a rate of 1% or less. Re-using a small set of volunteers compromises the independence of the trials.
- **Template ageing.** Error rates increase with the time between enrolment and test because the biometric pattern, its presentation and the sensor change. Observing this requires samples collected over time.

ISO/IEC 19795-1 sets out general principles for testing biometric performance in terms of error and throughput rates [@iso19795-1]. For a proportion $k/n$ observed in $n$ independent trials, the Clopper-Pearson interval gives an exact confidence interval for the underlying rate [@clopper1934]; it was used in the first semester and is used for every rate in this report.

### Adaptive template update {#sec:survey-update}

**Template selection.** Uludag et al. observed that biometric systems store several templates per user to cover the variation of a person's biometric data [@uludag2004]. They proposed two automatic template-selection methods for fingerprints: DEND, which clusters the impressions, and MDIST, which keeps the impressions most similar to the rest. On 50 fingers with 200 impressions each, systematic selection outperformed random selection, and the methods were also applied to automatic template update.

**Self-update and its risk.** Rattani et al. reviewed template-update methods for adaptive biometric systems [@rattani2009]. Self-update adds an input sample to the user's gallery when its matching score exceeds a stringent threshold, which is meant to keep impostors out. As a consequence, only samples "near" the enrolled templates are exploited. The review also reported studies of the performance degradation of self-update when impostor samples are introduced, and template-replacement strategies that limit the insertion of impostors. The authors judged the state of the art to be "still in its infancy". These findings concern the design of WaveLock's guarded template aging, which updates a template only after a high-confidence acceptance (@sec:template-aging-s2).

### Protection of stored biometric templates {#sec:survey-protection}

**Why templates need protection.** Jain et al. reviewed the security of biometric templates [@jain2008]. Template protection matters because, unlike passwords and tokens, compromised biometric templates cannot be revoked and reissued. Standard encryption such as AES cannot be used to compare templates in the encrypted domain, because two samples of the same person never match exactly. Decrypting a template and then matching it "leaves the template exposed during every authentication attempt". The review divides the dedicated protection schemes into feature transformations and biometric cryptosystems and judges them by diversity, revocability, security and matching accuracy. It notes that no scheme of the time combined provable security with acceptable accuracy. ISO/IEC 24745 addresses the confidentiality, integrity and renewability or revocability of biometric information during storage and transfer [@iso24745].

**Operating-system encryption.** The Windows Data Protection API (DPAPI) encrypts a data block so that, typically, only a user with the same logon credentials can decrypt it, usually only on the same computer [@dpapi]. Optional additional entropy must be supplied again at decryption, and a message authentication code guards against tampering. DPAPI therefore protects files against other accounts and other computers. It does not protect them against software running under the same account, and, as Jain et al. point out for any standard encryption, it does not protect the template while it is being matched.

### Locating the active part of a recording {#sec:survey-endpoint}

Speech recognition faced a problem similar to WaveLock's timing problem (@sec:trim). Rabiner and Sambur described endpoint location as detecting the presence of speech in a background of noise. Accurately detecting the beginning and the end of an utterance keeps the amount of processing to a minimum, and their algorithm locates the endpoints from two simple measures of the signal [@rabiner1975]. WaveLock's temporal trim follows the same idea for hand landmarks. It keeps the part of a recording in which the hand moves and ignores the still frames before and after the gesture, using the cumulative landmark motion as its measure.

### Gesture baselines re-implemented for comparison {#sec:survey-baselines}

Two designs from the first survey were re-implemented on WaveLock's own data so that the layers of WaveLock could be compared with simpler methods on the same trials (@sec:existing-1-s2, @sec:existing-2-s2):

- **DTW only.** An AirAuth-style decision accepts an attempt when its DTW distance to the closest template is within the user's threshold [@aumi2014airauth].
- **DTW-KNN.** The DTW-based k-nearest-neighbour classifier of Shin et al. is run with $k = 3$ over all enrolled recordings [@shin2022dtwknn].

## Summary and Findings of 2.1 in Tabular Format {#sec:survey-table}

@tbl:s2-survey summarises the sources added in the second semester. The systems of the first-semester survey are summarised in Table 2.1 of the semester-1 report. Results are copied from the sources and are not comparable with WaveLock or with one another.

| Source | Topic | Method or content | Data | Finding relevant to WaveLock |
|---|---|---|---|---|
| Ramachandra and Busch, 2017 [@ramachandra2017] | face PAD survey | taxonomy of artefacts and PAD methods; liveness as a subset of PAD | survey of published work | photographs, displays, video replay and masks are the main artefacts; challenge-response needs cooperation and mainly stops photographs |
| Chingovska et al., 2012 [@chingovska2012] | face PAD, texture | LBP features; REPLAY-ATTACK database | 50 identities; 1,200 videos in the spoofing protocol | about 15% HTER; a face recogniser without PAD is vulnerable to photo and video attacks |
| Pan et al., 2007 [@pan2007] | liveness, blinks | conditional graphical model of eye blinks | generic webcam (abstract) | spontaneous blinks separate live faces from photographs without user cooperation |
| Kollreider et al., 2007 [@kollreider2007] | liveness, challenge | face and mouth detection; lip dynamics for a randomly prompted digit sequence | XM2VTS, simulated prompts | a random prompt defeats a recording made in advance; head movement exploits 3-D structure |
| ISO/IEC 30107-3:2023 [@iso30107-3] | PAD testing | principles, reporting, attack classification | standard | PAD claims need attack presentations with real artefacts |
| Mansfield and Wayman, 2002 [@mansfield2002] | performance testing | zero-effort vs active impostors; Rule of 3; template ageing | best-practice report | zero-effort results do not cover imitation; small error-free tests bound error rates only loosely; ageing needs data over time |
| ISO/IEC 19795-1:2021 [@iso19795-1] | performance testing | principles and framework | standard | error and throughput rates are reported under a stated test design |
| Uludag et al., 2004 [@uludag2004] | template selection and update | DEND clustering, MDIST similarity | 50 fingers × 200 impressions | systematic template selection beats random selection |
| Rattani et al., 2009 [@rattani2009] | adaptive template update | review of supervised and semi-supervised update | review | stringent self-update admits only "near" samples; impostor insertion degrades updated galleries |
| Jain et al., 2008 [@jain2008] | template security | vulnerabilities; feature transformation; biometric cryptosystems | review | templates cannot be reissued; decrypt-then-match exposes the template at every attempt |
| ISO/IEC 24745:2022 [@iso24745] | template protection | confidentiality, integrity, renewability of biometric information | standard | storage and transfer of biometric references need protection |
| Microsoft DPAPI [@dpapi] | file encryption | per-account data protection with optional entropy and integrity check | API reference | protects files from other accounts and computers, not from the same account |
| Rabiner and Sambur, 1975 [@rabiner1975] | endpoint detection | endpoints of an utterance from two simple signal measures | speech (abstract) | locating the active part of a recording reduces processing and mismatch |

: Sources added in the second semester (results as reported; not directly comparable). {#tbl:s2-survey}

The main findings for the second semester are:

1. **A liveness check must react to the present moment.** Spontaneous-motion cues and randomly prompted responses both target the photograph and the pre-recorded video, the attacks that WaveLock's face stage accepted in the first semester. A random prompt is needed because a fixed response can be recorded.
2. **Challenge-response has known limits.** It needs the user's cooperation, is aimed at simple photograph and replay attacks, and does not stop an attacker who responds live. Its effectiveness can only be shown with attack presentations made with real artefacts.
3. **Zero-effort results are a lower bound on difficulty.** They do not measure imitation, and a small number of error-free trials bounds the error rate only loosely. Results from a single session do not show template ageing.
4. **Adaptive templates need a guard against drift and impostors.** Updates with stringent thresholds are safer but adapt less.
5. **File encryption protects storage, not matching.** Encrypted templates must be decrypted to be compared, so encryption at rest leaves the template exposed during an attempt and to software running under the same account.
6. **The active part of a recording can be located from simple signal measures.** This idea, established for speech, applies to hand landmarks recorded in a fixed window.

## Challenges {#sec:challenges}

The survey and the first-semester results point to the following challenges for the second semester:

- **Presentation attacks with only an RGB webcam.** WaveLock has no depth or infrared sensor, so a liveness cue must come from the same RGB frames and from the user's response to an instruction.
- **Cooperation and usability.** A challenge adds a step before every sign-in. It must be short, understandable and tolerant of ordinary variation in how people show fingers or turn their heads, or genuine users will fail it.
- **Thresholds without data.** The thresholds of a new liveness check cannot be measured on many people when no new recordings can be collected. They must be derived from geometry and from the frames that already exist, and their limits stated.
- **Evaluation without a new study.** The only real data are the five same-session enrolment recordings of each registered profile. Every genuine trial is therefore a recording from the enrolment session itself, every impostor is zero-effort, and the number of people is small.
- **Template protection on an ordinary computer.** Dedicated template-protection schemes change the matcher. Operating-system encryption leaves it unchanged but protects only the stored files.
- **Aging without drift.** Template aging should follow slow changes in a user's gesture without letting a series of small updates move the templates away from the enrolled gesture.
- **Timing within the recording window.** The frame-by-frame checks assume that the gesture starts at the same moment of the 3 s window as at enrolment, which a user cannot guarantee.

## Motivation of the Project Work {#sec:motivation}

These challenges shaped the second semester:

- **A randomised challenge.** WaveLock asks for a randomly chosen number of fingers and a head turn towards a randomly chosen side before each sign-in. The head turn is a three-dimensional cue in the spirit of the head-movement barrier of Kollreider et al., and the random prompt follows their reasoning against recorded responses. The challenge uses the existing hand and face models, so no new sensor is needed.
- **Operational safeguards from the code review.** The weaknesses outside the matcher (@sec:problem-statement) are addressed with standard measures: an attempt limit, an owner check, hidden scores and encryption at rest. Their limits are stated as they are found in the literature.
- **An anchored aging rule.** Template aging is bound to the templates as they were before the first update, in line with the drift and impostor-insertion risks of self-update.
- **A temporal trim.** Still frames before and after the gesture are ignored, following the endpoint-detection idea.
- **An evaluation that reports only what the data support.** The stored recordings are used for MEASURED genuine and zero-effort results with Clopper-Pearson intervals. Attacks remain SIMULATED and are reported per attack type, and no real-world FAR is claimed. This follows the distinction between zero-effort and active impostors and the limits of small tests described above.
