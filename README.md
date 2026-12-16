# Project 29 | Passage
CMP020L016 · Milestone 03 · A00106608

Passage finds short answers in English documents using DistilBERT fine-tuned on SQuAD 2.0. The Flask app highlights the selected words or reports that it found no answer.

**Verification status** — Six local unit tests passed with controlled inputs. Model weights are excluded from Git. The fresh T4 run selected epoch 2 (tuning F1 48.02). On the 13,149 held-out validation questions, F1 was 48.74 and exact match was 44.13. Official dev remains reserved.

| Application test | Observed result |
| --- | --- |
| Colab vs Flask | All six answers and confidence scores agreed to three decimals |
| Unseen examples | 5/6 exact decisions. The model missed Lina and correctly abstained on both missing facts |
| Empty document | HTTP 400 and a message prompting the user to complete both fields |
| Laptop CPU | Intel Core i9-14900HX, one thread, one warm-up, first timed prediction 24.86 ms, median of ten 25.70 ms |

[Measured results](results.json) · [Colab predictions](reference.json) · [Tested versions](versions.txt) · [Empty input](invalid.png)

![The ferry example returns Pier Seven](result.png)


![Example document and question in the Flask interface](input.png)

## 1. Train in Colab
If you have the verified bundle.zip from this run, skip to step 2. Otherwise open Train_and_export.ipynb in a new Colab GPU runtime, select T4 or better and run all. Allow the final download. The supplied historical notebooks have no embedded checkpoint. This version fits configuration B for two epochs, selects by tuning F1, evaluates on separate articles and computes CPU references in memory. The notebook downloads bundle.zip. Save it beside app.py, without unzipping it. Keep a copy outside temporary Colab storage.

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

## 3. Interpret the results
Check all five pages and compare evidence/results.json. Exact string comparisons count extra punctuation as an error. A refusal is correct only for the two empty gold labels. Parity is agreement, independent of correctness. Preserve errors. The score is the two-way softmax preference after the threshold shift, not a calibrated accuracy estimate. Use non-sensitive examples only.

The first three cases test whether the notebook and app return identical answers and the same confidence to three decimal places. The price and capacity questions have no answer in their passages. See [cases.json](cases.json) for the inputs and expected answers.

## Sources
Adapted from the supplied Milestone 02 notebook. SQuAD 2.0 https://rajpurkar.github.io/SQuAD-explorer/ and DistilBERT https://arxiv.org/abs/1910.01108. The six fictional probes are original examples prepared for this application test.

