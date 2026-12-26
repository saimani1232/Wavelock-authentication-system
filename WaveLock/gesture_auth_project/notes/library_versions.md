# Library versions (from `python -m pip show`, system Python 3.12.4, 2026-10-02)

Third-party imports found in the project .py files (venv excluded): cv2, mediapipe, numpy, scipy (interpolate, signal), dtaidistance (dtw_ndim). All other imports are standard library (argparse, collections, json, os, re, shutil, subprocess, sys, tempfile, time).

| Library | Import name | Installed | requirements.txt |
|---|---|---|---|
| Python | - | 3.12.4 | comment: "Verified with Python 3.12.6" |
| mediapipe | mediapipe | 0.10.21 | ==0.10.21 |
| opencv-python | cv2 | 4.11.0.86 | ==4.11.0.86 |
| numpy | numpy | 2.3.5 | >=1.24.0,<2 (MISMATCH: installed is 2.x) |
| scipy | scipy | 1.15.3 | >=1.11.0 (comment says 1.17.1 verified) |
| dtaidistance | dtaidistance | 2.4.0 | >=2.3.0 (comment says 2.5.1 verified) |

Report tooling (not used by the project code): matplotlib 3.10.7, python-docx 1.2.0, pypdf 3.17.4, PyMuPDF 1.28.2.
Not installed: graphviz Python package (TODO), pandoc (TODO), Graphviz `dot` (TODO), LibreOffice `soffice` (TODO).

Notes:
- numpy 2.3.5 is outside the requirements.txt pin (<2); log in notes/discrepancies.md. [TODO: confirm which environment produced the benchmark results before quoting versions in the report.]
- gesture_auth_project/venv was created on another machine (pyvenv.cfg points to C:\Python312 and C:\Users\nisha\...), so it is not usable here; versions above come from the system interpreter.
- YuNet / SFace are OpenCV ONNX models: model file versions TODO (read from face_auth.py when building facts.md).
