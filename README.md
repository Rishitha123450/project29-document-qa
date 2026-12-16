# Question Answering over a User’s Own Document

**CMP020L016 · Milestone 03 · A00106608**

Passage highlights a short answer in an English document or reports that it could not find one. It runs locally on a CPU using Flask and DistilBERT fine-tuned on SQuAD 2.0.

## Milestone 03 submission

[**Open the complete submission and report**](https://github.com/Rishitha123450/project29-document-qa/releases/tag/v1.0.1)

| File under Assets | Contents |
| --- | --- |
| [A00106608_Final_Portfolio.zip](https://github.com/Rishitha123450/project29-document-qa/releases/download/v1.0.1/A00106608_Final_Portfolio.zip) | Self-contained project with trained weights, executed notebook, source, tests, experiments and demo |
| [A00106608_Final_Report.pdf](https://github.com/Rishitha123450/project29-document-qa/releases/download/v1.0.1/A00106608_Final_Report.pdf) | Five-page application and evaluation report |
| [A00106608_Report_Source.zip](https://github.com/Rishitha123450/project29-document-qa/releases/download/v1.0.1/A00106608_Report_Source.zip) | Editable LaTeX report, original figures, bibliography and build auditor |

Use the named portfolio ZIP for assessment. The files at the repository root preserve the earlier development implementation. GitHub’s automatic source archives omit the model and final portfolio. The release bundles all 55 files under Passage/.

## Run the released application

Extract the portfolio, open PowerShell in the Passage folder containing app.py and use 64-bit Python 3.12.10. Installation requires access to the package index. Inference works offline.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tools/check_setup.py
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe app.py
~~~

Open http://127.0.0.1:5000 and try the ferry question from demo/examples.txt. Stop the server with Ctrl+C.

## Evidence in the portfolio

| Check | Result |
| --- | --- |
| Reporting split, 13,149 questions | 44.13 exact match and 48.74 token F1. Keyword baseline F1 was 37.39. |
| CPU deployment | All six predictions matched Colab to three decimal places in decision confidence. Five matched the reference answers. |
| Four fictional documents, 32 questions | 50.00 exact match and 57.22 F1. The reader answered five of eight questions with absent facts. |
| Reproduction | Nine tests passed on the extracted package. The separate staged experiment reproduced its held-out predictions. |

Start with notebook/training.ipynb for the executed run, evidence/Experiments.md for model comparisons and evidence/failure.md for an analysed mistake. The complete instructions and credits are in Passage/README.md. The staged signing-record model is a separate experiment. Only model/best_model.pth powers the released app.

## Scope and credits

This educational prototype can return a genuine quote that answers the wrong question. Check every result against the passage. Decision confidence is not a calibrated probability of correctness. Use fictional or non-sensitive documents.

Individual project based on the Project 29 proposal and Milestone 02 notebook. [SQuAD 2.0](https://huggingface.co/datasets/rajpurkar/squad_v2) and [DistilBERT](https://huggingface.co/distilbert/distilbert-base-uncased) are credited in the portfolio. ChatGPT/Codex assisted with code, training, test design, analysis and drafting, including grammar checks, editing, document formatting and LaTeX typesetting.
