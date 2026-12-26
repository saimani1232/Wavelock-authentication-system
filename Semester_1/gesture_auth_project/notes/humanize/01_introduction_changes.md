# Humanizing pass: 01_introduction.md

Date: 2026-10-02. Done with the humanizer skill (file mode), starting from the untouched original `report/chapters_prehumanize/01_introduction.md`. This replaces an earlier pass that applied the patterns without invoking the skill.

## Word count

| | Words |
|---|---|
| Before | 1,288 |
| After | 1,314 |
| Change | +2.0% (limit ±8%) |

Checker: `python tools/check_humanize.py report/chapters_prehumanize/01_introduction.md report/chapters/01_introduction.md` exits 0. All protected items match: 32 inline code spans, 12 citations, 8 cross-references, 19 numbers, 7 labels, 5 headings, 1 image link. No em/en dashes, bold markers or curly quotes in the result.

## Patterns found and fixed (skill section numbers)

- §19 bold labels on every list item: 12 labels, 24 bold markers, all removed. Numbered lists keep their numbers.
- Bullets inside running prose: the four related-work examples became sentences in one paragraph.
- §6 forced parallel shape: the three kinds of evidence (a real triad, kept) were three bullets of identical form; they are now sentences with different structures.
- §6 and §7: "must also cope..., must calibrate..., and must be evaluated..." split into two sentences with different subjects.
- §13 self-praise: "An honest preliminary evaluation" became "A clearly labelled preliminary evaluation", the wording of Objective 6.
- A comma splice ("A gesture is a secret..., it is performed..., and...") was split.
- Grammar: "A rigorous evaluation with real users and liveness detection are planned" now has a singular verb.
- Not changed: headings, the problem-statement quotation, the objectives list, Table 1.1, the figure and its caption.

## Ten representative before/after pairs

1. Before: "In-air hand gestures offer a middle ground. A gesture is a secret that the user can change, it is performed without touching any surface, and the way it is performed carries behavioural and physiological information about the person."
   After: "In-air hand gestures lie between these two approaches. A gesture is a secret that the user can change. It is performed without touching any surface, and the manner in which it is performed carries behavioural and physiological information about the person."

2. Before: "Earlier systems demonstrated this idea with dedicated sensors:" followed by four bullets.
   After: "Earlier systems demonstrated this idea with dedicated sensors." followed by the same four facts as sentences in the same paragraph.

3. Before: "- Leap Motion in-air signatures reached equal error rates of 0.25% against zero-effort impostors and 1.20% against skilled forgers [@guerrasegura2021inair]. / - Finger motion was combined with EEG responses to resist shoulder surfing [@behera2021robust]."
   After: "In-air signatures recorded with a Leap Motion controller reached equal error rates of 0.25% against zero-effort impostors and 1.20% against skilled forgers [@guerrasegura2021inair], and another system combined finger motion with EEG responses to resist shoulder surfing [@behera2021robust]."

4. Before: "It estimates 21 hand landmarks with relative depth from a single RGB camera in real time [@zhang2020mediapipe]. This makes gesture-based authentication possible with the webcam already built into most laptops."
   After: "It estimates 21 hand landmarks with relative depth from a single RGB camera in real time [@zhang2020mediapipe], so gesture-based authentication becomes possible with the webcam already built into most laptops."

5. Before: "WaveLock combines three kinds of evidence from a single 3 s recording (@fig:concept): / - **What is performed.** The secret gesture is checked by four gesture gates and a wrist-path gate (@sec:proposed-design)."
   After: "WaveLock combines three kinds of evidence from a single 3 s recording (@fig:concept). The secret gesture itself is checked by four gesture gates and a wrist-path gate (@sec:proposed-design)."

6. Before: "- **Whose hand performs it and how it moves.** Five bone-length ratios and kinematic features are compared with the enrolled values (@sec:anthropometrics, @sec:kinematics)."
   After: "To check whose hand performs the gesture and how it moves, five bone-length ratios and kinematic features are compared with the enrolled values (@sec:anthropometrics, @sec:kinematics)."

7. Before: "A rigorous evaluation with real users and liveness detection are planned for the second semester (@sec:future-directions)."
   After: "A rigorous evaluation with real users is planned for the second semester, together with liveness detection (@sec:future-directions)."

8. Before: "2. **They do not check whose hand performs the gesture.** After normalisation, an observer's hand performing the same motion is indistinguishable from the user's."
   After: "2. They do not check whose hand performs the gesture. After normalisation, an observer's hand performing the same motion cannot be distinguished from the user's."

9. Before: "A webcam-only system must also cope with lower tracking precision than dedicated sensors, must calibrate per-user thresholds from a handful of enrolment samples, and must be evaluated honestly against attackers who know the gesture."
   After: "Tracking with a webcam is also less precise than with dedicated sensors. In addition, a webcam-only system must calibrate per-user thresholds from a handful of enrolment samples and be evaluated honestly against attackers who know the gesture."

10. Before: "- **An honest preliminary evaluation.** Synthetic benchmarks are reported per attack type with confidence intervals."
    After: "- A clearly labelled preliminary evaluation, in which synthetic benchmarks are reported per attack type with confidence intervals."

## Sentences to check (meaning possibly shifted)

1. "...and another system combined finger motion with EEG responses to resist shoulder surfing [@behera2021robust]." The original bullet was passive. "Another system" is accurate only because Behera et al. is a separate system from the three named before it.
2. "A clearly labelled preliminary evaluation" replaces "An honest preliminary evaluation". This removes self-praise without changing a fact. "evaluated honestly" later in the chapter is kept, because it states a requirement rather than praising the work.
3. "Tracking with a webcam is also less precise than with dedicated sensors." The original framed this as something the system "must cope with"; the rewrite states it as a fact. The following sentence keeps the two remaining requirements. A draft version said "must therefore calibrate", which implied a cause the original does not state; it was corrected to "In addition" before the final write.
4. "To check whose hand performs the gesture and how it moves, five bone-length ratios and kinematic features are compared with the enrolled values." The original gave the purpose as a bold label; the rewrite states it as the purpose of the comparison. The meaning should be the same.
5. "A rigorous evaluation with real users is planned for the second semester, together with liveness detection." The original listed both as the subject of "are planned". Both are still planned; only the sentence structure changed.
