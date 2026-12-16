# Project 29 | Passage
CMP020L016 · Milestone 03 · A00106608

## 1. Train in Colab
Open Train_and_export.ipynb in a new Colab GPU runtime, select T4 or better and run all. Allow the final download. The supplied historical notebooks have no embedded checkpoint. This version fits configuration B for two epochs, selects by tuning F1, evaluates on separate articles and computes CPU references in memory. The notebook downloads bundle.zip. Save it beside app.py, without unzipping it. Keep a copy outside temporary Colab storage.

## 2. Run from this folder in Windows PowerShell
Use 64-bit Python 3.12. Start with no old bundle folder. Internet is needed for installation. No separate activation is needed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
Expand-Archive .\bundle.zip -DestinationPath .
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe app.py
```

Visit http://127.0.0.1:5050 and stop with Ctrl+C. The last command starts the app. The preceding verify.py command runs the exported model, tests all six examples, opens a temporary local server for screenshots, and creates Milestone03.pdf and evidence/. If a check fails, inspect the error before using any previous PDF. Keep the notebook and cases.json together. Use the same Torch, NumPy and Transformers versions as policy.json if predictions differ, choosing a compatible CPU build. Save the Colab execution output. Training uses the original seed and subset, but hardware and versions can change results.

## 3. Review and deliver
Check all five pages and compare evidence/results.json. Exact string comparisons count extra punctuation as an error. A refusal is correct only for the two empty gold labels. Parity is agreement, independent of correctness. Preserve errors. The score is the two-way softmax preference after the threshold shift, not a calibrated accuracy estimate. Use non-sensitive examples only.

Create a repository in the student's own GitHub account and upload the source files including templates, tests, requirements, cases, report.py and notebook. Give the marker read access and check the link. Keep weights out of normal Git. Provide an authorised model download separately if permitted, or use the included training route. Submit the generated five-page PDF and repository URL on Moodle. Check course rules for AI acknowledgement and verify the student ID. The screenshot heading says 16 December 2026 at 17:00, earlier than the 20:00 listing.

## Sources
Adapted from the supplied Milestone 02 notebook. SQuAD 2.0 https://rajpurkar.github.io/SQuAD-explorer/ and DistilBERT https://arxiv.org/abs/1910.01108. The six fictional probes are original examples prepared for this application test.
