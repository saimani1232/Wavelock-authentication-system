# TODO for me (the student) - nothing here blocks the session

## Blank or unclear identity fields in project_details.md
- [ ] Report submission deadline (section 4: "Report submission deadline: ___") - 10 oct 
- [ ] Guide's special instructions (section 3: page count, spacing, citation style, verbal instructions: "___")
- [ ] Academic year / batch: only "2023" given; confirm the form (e.g. 2023-2027) -yes 
- [x] Final review date "10 th october 2026": confirm exact wording - conformed
- [x] Guide's full name: "Dr. K. S. L. Prasanna": confirm what the initials expand to if the cover needs them in full - No need that is fine
- [x] Chairperson: template prints "Dr. M. Nageswara Rao" on the certificate but "Prof. M. Nageswara Rao" in the acknowledgement; confirm which is correct - Dr is correct 
- [x] Panel member 2 spelling "Dr. K. G. Raghavendra Narayan" (capitalisation of "Narayan") - yes 
- [x] Panel designations: all given as Assistant Professor; confirm - yes 
- [x] Panel departments not given (certificate only wants name/designation) - yeah no need of departments

## Template / decision items
- [ ] Template contents table numbering is inconsistent (Chapter 4 sections numbered 3.2-3.6; Results is "4", Conclusion "5", References "6"). PROPOSED in notes/report_plan.md §0: renumber sequentially → 7 chapters exactly as in CLAUDE.md, Methodology sections 4.1-4.5. Confirm with your guide. - ok i will check with the guide 
- [x] Template says "Proposed work can be modified as per your requirements": confirm I may rename sub-sections to suit WaveLock. - yes ,you can do but dont change the main sections 
- [x] List of Publications: publication status of docs/WaveLock- Multilayer Gesture Authentication.pdf [TODO] - submitted for a conference 
- [ ] Plagiarism report (first page): to be supplied after the check - I will do it after the report completion.
- [x] Cover logo: keep template logo as-is? - yes 

## Missing facts (CLAUDE.md "never invent" items)
- [x] Is templates/res a real person's registration? May the person be named? Any other registrations or attempt logs? (report_plan 3.1, 5.3) - yes, it's a real person registration
- [x] The ~10-person imitation test (pre-face version): date, code version/commit, number of people, attempts per person, how the gesture was explained, any logs or screenshots. Without logs it can only be reported as an informal observation (see notes/results/far_audit_2026-10-02.md §7) - I currently don't have the exact logs that has happened But it's simply like teaching the person of how i Performed the gesture
- [x] 2-D photo observation: what was shown (printed photo / phone screen), what the face stage displayed (score, box colour), date - i showed the photo on the phone of the registerd person the system gave green box as it is the registered 
- [ ] Optional this semester: a few documented attempts by teammates on each other's gestures, with screenshots (5.3)
- [x] Rough semester-2 timeline (months) and anything already agreed with the guide (6.2) - approx 4 months
- [x] Ask the guide: is a preliminary SIMULATED evaluation acceptable for the semester-1 review, or are real-user results expected? - No, preliminary SIMULATED evaluation is also acceptable 
- [x] Real number of users/trials: genuine attempts/accepts, observer (impostor) attempts/outcomes, mask or spectacles trials (5.3) - 3 users tested for each user 2 genuie and 5 imposter attemps 
- [x] Hardware: laptop/CPU, RAM, webcam model, OS build; lighting; distance to camera (3.3, 5.1) - 
Processor	12th Gen Intel(R) Core(TM) i7-12650H (2.30 GHz)
Installed RAM	16.0 GB (15.7 GB usable)
Graphics card	NVIDIA GeForce RTX 2050 (4 GB)
Intel(R) UHD Graphics (128 MB)
System type	64-bit operating system, x64-based processor

- [x] Four screenshots supplied 2026-10-02; moved unchanged (hash-checked) to report/figures/screenshots/screen_{registration,granted,denied,face_alert}.png
- [x] One line per screenshot on what was being attempted (5.2 captions). Seen so far: registration = user "mani" (face capture + sample 1/5); granted/denied = profile "res", face cosine 0.74 / 0.76; denied attempt had DTW 8.86 and failed anatomy; face alert = a second person scoring 0.42 against res. What was the denied attempt (different gesture?), and who is in the face-alert screenshot (relationship to the user)? - yes Denied attempt was a different gesture And the face alert is my friend who has a approx my face only 
- [x] CONSENT: written consent from the second person in screen_face_alert.png (and from everyone pictured) before their face appears in the submitted report - yes
- [ ] Optional retake: the registration status bar shows "???" because OpenCV cannot draw the "—" character (gesture_capture.py UI text); the figure is usable as-is, the glitch is noted in discrepancies.md
- [ ] Personal motivation statement
- [ ] Publication status
- [ ] Guide details beyond name/designation

## Design reasons not recorded in the code (Chapter 4, 04b_gesture_gates.md shows [TODO: reason])
Tell me the reason if you know it; otherwise the text will state that the value was chosen empirically during development (only if that is true). - i dont know the reason write something that suits on why  took that 
- [x] Why DTW (and the dtaidistance library) as the primary motion matcher
- [x] Values of the DTW calibration constants: ROBUST_STD_FACTOR 2.5, THRESHOLD_PERCENTILE 90, THRESHOLD_SAFETY_MARGIN 1.15, THRESHOLD_MAX_MARGIN 1.25, MIN_THRESHOLD 2.0
- [x] Finger-extension thresholds: 150° joint angle and 1.02 tip-distance margin
- [x] Margins, floors and caps of gates G2-G4 (0.08/0.12/0.30, 0.08/0.10/0.40, 0.10/0.12/0.50)
- [x] Fusion weights 0.45/0.30/0.25 and acceptance value 0.55
- [x] Why gates G2/G4 compare frames by position rather than along the DTW warping path
- [x] Profile res: confirm it is a real team member's registration (screenshots suggest so) and whose
- [x] (Ch 4, identity checks) Anthropometric multipliers 1.6 (tolerance and confidence) and 2.2 (per-feature allowance)
- [x] (Ch 4) Kinematic limits: jerk ratio 1.75 and peak-phase shift 0.40
- [x] (Ch 3) Registration quality gate factor OUTLIER_REJECTION_FACTOR = 1.4
- [x] (Ch 3) Savitzky-Golay smoothing shows an edge artefact in the first samples (fig_kinematic_smoothing): keep as a noted limitation, or plan a fix for semester 2?
- [x] (Ch 3, Table 3.6) Which camera recorded profile res and the screenshots (integrated "USB2.0 HD UVC WebCam" or "Logi C270")? Lighting and distance to the camera - integrated "USB2.0 HD UVC WebCam

## Word master document
- [x] Open report/WaveLock_Report_MASTER.docx (and the _preview.pdf). Page 1 is a status page: green = drafted, red = pending, yellow highlights = items for you. Delete that page only at final submission. - ok
- [x] Do not edit the .docx directly: it is regenerated from report/chapters/*.md. Send corrections to me (or edit the .md); a hand-edited .docx is detected and not overwritten. - ok 
- [x] The certificate text keeps the template's spelling "Vidypeetham" (title page says "Vidyapeetham"); confirm which spelling your college wants. -Vidyapeetham

## Added in session 5 (complete draft, 2026-10-02)
- [x] **Front-matter order:** I read "the Abstract and all other front-matter sections after the Table of Contents" as: Contents, then Abstract, List of Tables, List of Figures and List of Abbreviations. Declaration and Acknowledgement stay before the Contents (as in the template). Tell me if they should also move after the Contents. - yeah everything should be after the Contents table only 
- [x] (5.2, Fig. 5.1) One line on the registration screenshot: which test user and session
- [x] (5.2, screen_face_alert) Consent from the second person shown in the face look-alike screenshot
- [x] (Table 5.1, E7, and 5.3) Informal ~10-person gesture-only test: date, software version, attempts per person, how the gesture was shown
- [x] (5.3 and 4.4 face limitations) Printed-photo observation: what was shown (print or screen), which score was displayed, how often
- [x] (6.2, Table 6.2) Semester-2 timeline (months or weeks for each work item), and liveness approaches once chosen
- [x] (List of Publications) Status of the team manuscript: published / accepted / submitted / to be submitted, with venue and date
- [ ] (1.1, optional) Any personal or observed motivation you want stated (e.g. an incident or a use case)
- [ ] Plagiarism report page: insert the college's similarity report (below 20%) when available
- [ ] Length: 97 pages now (≈95 without the status page), limit 100. Answering the TODOs adds little; anything larger needs trimming elsewhere

## Applied in session 6 (2026-10-02)
All [x] items above were applied to the report: chairperson "Dr." in the acknowledgement; "Vidyapeetham" in the certificate; res described as a real person's registration (no other registrations or logs); camera = integrated "USB2.0 HD UVC WebCam" (lighting/distance stated as not recorded); screenshot captions (registration under user "mani", denied attempt = different gesture, face-alert person = a friend with similar features who consented); 10-person test described as taught by watching the user, not logged; publication status "submitted to a conference"; front matter now Title, Certificate, Contents, Declaration, Acknowledgement, Abstract, lists. Design-reason TODOs replaced by engineering rationale that says each value "was set during development" (not claimed as derived or tuned on data); one new verified reference (Leys et al. 2013, MAD outlier cut-off 2.5). Savitzky-Golay edge artefact kept as a limitation, handled in semester 2.

Still open in the report text (yellow [TODO]):
- [x] 2-D photo observation: print or phone screen, score shown, date (4.4 face limitations and 5.3)
- [x] Semester-2 timeline per work item (Table 6.2) and liveness approaches (6.2)
- [ ] Optional: conference name for the List of Publications
- [ ] Optional: personal motivation (removed from the text; tell me if you want a sentence added)
- [x] Panel member spelling "Raghavendra narayan" vs "Narayan"; academic-year/batch wording

## Applied in session 8 (2026-10-02, answers saved 18:30)
Applied: "Raghavendra Narayan" capitalised (certificate, acknowledgement); phone-screen photo accepted with a green box (4.4.17 and 5.3.4; score and date stated as not recorded); semester 2 ≈ 4 months (sentence above Table 6.2; per-item timeline column removed, nothing invented); three-user informal test added (Table 5.1 row E8, 5.3.4, limitations), 6 genuine + 15 impostor attempts; processor 2.30 GHz base clock (Table 3.6); liveness TODO in 6.2 replaced by "the final choice among these directions is part of the second-semester work".

Only open item in the report text:
- [x] (5.3.4, three-user test) OUTCOME (answered in chat: 4/6 genuine accepted, 0/15 impostors accepted, all impostors had watched the gesture; applied to Abstract, Table 5.1 E8, 5.3.4, Discussion, Limitations, 6.1): how many of the 6 genuine attempts were accepted, how many of the 15 impostor attempts were rejected, and what the impostors knew of the gesture (watched it? told it?). Also, if known: were these the same session as enrolment?
- [ ] Optional: conference name for the List of Publications; academic-year/batch wording (e.g. 2023-2027)

## Session 10 (2026-10-02)
- [ ] FONT: ask the guide whether code names / listings may stay in Consolas (current) or everything must be Times New Roman. One-line change in report/scripts/build_master_docx.py; tell me the answer.
- [x] Equation symbols defined at first use + LIST OF SYMBOLS added (after the List of Abbreviations).

## Session 14 (2026-10-08): after your Word edits
- [ ] Figure 5.4 (your new screenshot, cosine 0.03): confirm the person shown (and the person in the background) agreed to the image being published. The old caption's consent sentence was about the earlier look-alike photo and was removed.
- [ ] The Word file is now the master. report/chapters/*.md no longer match it (your edits + the equation fixes), so do NOT run build_master_docx.py (its hash guard will refuse anyway). Tell me if you want the Markdown brought back in line.

## Writing-style question
- [ ] project_details.md says "use 'we'" (team of 4); CLAUDE.md says formal third person. Chapter text so far uses third person ("the system", "the code"); front matter (declaration, acknowledgement) uses "we" as in the template. Confirm this split is what you want.

## Tools to install
- [ ] pandoc, Graphviz (dot + Python package), LibreOffice (instructions given in chat)
- [ ] pandoc-crossref filter (equation and chapter-prefixed figure/table numbering): download the Windows zip from github.com/lierdakil/pandoc-crossref/releases matching your pandoc version, put pandoc-crossref.exe on PATH

## Semester-2 report (session 25, 2026-10-21) - plan in notes/report_plan_semester2.md, Chapter 1 in report/chapters_s2/01_introduction.md
Identity / front matter (never invented):
- [ ] Title and subtitle of the semester-2 report (same as semester 1, "WaveLock: Multimodal Gesture Authentication Using Hand Biometrics and Face Verification on a Standard Webcam", or new?)
- [ ] Submission month/year, final review date and report deadline for semester 2
- [ ] Guide and review panel for semester 2: unchanged? (names, designations)
- [ ] Any instructions from the guide on the semester-2 report (page count, whether chapters may recap semester 1)
Text [TODO]s in Chapter 1:
- [x] (1.1) Reason the real-user study was not possible - answered 2026-10-22 (time, recruitment, testing resources); written into 1.1
- [x] (1.1) Branch or merge commit to cite - resolved 2026-10-22: `main` and `mobile-pwa` both point to commit e8bf108; the report cites that commit (re-check just before submission)
Plan decisions / material:
- [x] Are the hand-drawn Excalidraw diagrams acceptable as report figures? - No (team, 2026-10-21): redrawn with matplotlib in report/figures_s2/ (report/scripts/make_figures_s2.py); Figure 1.1 now uses fig_s2_system_overview.png
- [x] Diagrams 01 and 06 said encryption is "opt-in" - fixed 2026-10-21 in the .excalidraw files, src/*.json and png/ ("on by default")
- [ ] Ask the guide: may the semester-1 report be cited, and does overlap with it count in the plagiarism check?
- [x] PDFs of the new sources for Chapter 2 - resolved 2026-10-22: open copies or abstracts of all cited sources read online and indexed (notes/papers_index.md, batch 2); saebae2012 and iso19795 are not used beyond their abstract/catalogue entry. Original note: (from docs/journal/references.bib): ramachandra2017, kollreider2007, pan2007, chingovska2012, iso19795, mansfield2002, uludag2004, rattani2009, jain2008, iso24745, rabiner1975, saebae2012. ramachandra2017 and jain2008 were read and checked on 2026-10-21 (notes/papers_index.md, "Semester-2 sources"); the other sources still need PDFs
- [ ] Screenshots with the real webcam (consenting people): web sign-in with liveness challenge, granted, denied, register wizard, mobile app on a phone (Ch 5.2)
- [ ] Phone model(s) used to try the mobile app, if any (Ch 3.3); otherwise the report says it was only tested in headless Chrome
- [x] Does docs/journal/figures/fig_ui_liveness.png show a team member? - No: it was taken with the SIMULATED camera (drawn ellipse face, synthetic hand); used as Figure 4.x without a consent question
- [ ] Reasons, if known, for the new constants: 5 failures, 30 s lockout, 900 s cap, 600 s owner window, 12 s challenge, 0.6 s hold, 0.10 head turn, 20 s ready window (otherwise "set during development")
- [ ] Decision still open from CHANGES section 6: DTW floor MIN_THRESHOLD 2.0 vs 1.5 (the report will describe whichever is in the code at submission)

## Semester-2 report, complete draft (session 26, 2026-10-22) - report/chapters_s2/, Word file report/WaveLock_Report_S2.docx
New [TODO] markers in the text (also highlighted yellow in the Word file):
- [ ] Title page: month and year of submission (team 2026-10-22: not known yet, will fill in later) (placeholder "[TODO: month and year of submission]"); the title is kept from semester 1 until you decide otherwise (item above)
- [x] (3.1) Profiles lm, new, sas, ui - answered 2026-10-22: all nine profiles are different people; the report uses pseudonyms (notes/profile_pseudonyms.md)
- [x] (3.1) Camera and lighting - answered 2026-10-22: some profiles with the earlier camera, some with a phone camera, normal lighting; per-profile camera not known (written into 3.1)
- [x] (3.3) Phone - answered 2026-10-22: OnePlus Nord 5 (Table 3.5)
- [ ] (4.4.11) Reasons, if known, for the constants 5 failures, 30 s, 600 s, 12 s, 20 s (otherwise they stay "set during development / geometric estimates")
- [ ] (5.2) Screenshots of the web and mobile apps with the real webcam, taken by consenting team members (the report now uses SIMULATED-camera screenshots from the browser tests)
- [ ] (5.3.8) Team decision on the DTW floor MIN_THRESHOLD (2.0 kept)
- [ ] (6.2) Consent and data-handling arrangements the institution requires for a future user study
- [ ] List of Publications: conference name and current status of the conference paper; target journal and status of the journal manuscript
- [ ] Plagiarism report (first page) for the semester-2 report: the semester-1 Turnitin pages were removed, a pending note is in their place
- [ ] Acknowledgement / certificate: guide and panel copied from the semester-1 report - confirm they are unchanged for semester 2
