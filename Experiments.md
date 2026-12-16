# What changed when the wording changed?

## 1. Main experiment and selection

The previous Milestone 02 notebook compared three schedules on the same 10,000-question sample. The table transcribes its training log. The final two rows come from the executed training notebook in this archive. They belong to a separate replication.

|Run|Learning rate|Epoch|Train loss|Tune loss|Tune EM|Tune F1|Cutoff|
|---|---:|---:|---:|---:|---:|---:|---:|
|A|0.00003|1|3.156|2.090|38.30|42.31|0.53|
|A|0.00003|2|1.970|1.952|40.77|44.59|−0.69|
|B|0.00005|1|2.930|1.932|39.23|44.00|0.36|
|B|0.00005|2|1.696|1.785|42.47|47.88|−0.12|
|C|0.00002|1|3.437|2.213|37.37|39.96|0.13|
|C|0.00002|2|2.107|1.980|39.50|43.95|−0.30|
|C|0.00002|3|1.783|1.934|41.97|46.01|−1.22|
|B replication|0.00005|1|2.930|1.932|39.13|43.88|0.37|
|B replication|0.00005|2|1.696|1.784|42.77|48.02|−0.24|

A and B isolate the rate at the same epoch budget. B gained 3.29 tuning F1. C changed both rate and training duration, so the comparison cannot identify either effect alone. Replication shifted B by 0.14 F1 and moved the cutoff. model/policy.json carries the replication’s full precision cutoff. The budget was fixed at two epochs, saving improvements in validation F1. There was no patience-based early stop.

## 2. Checks on the main experiment

**Overfitting.** Both losses fell over the two epochs (curves.png). A later reversal is possible. The validation-report partition has appeared in earlier coursework, so it cannot support a claim of a new blind test. The official development partition was left aside.

**Imbalance.** Missing answers occur in 32.6% of the training pool, 35.3% of tuning questions and 37.2% of reporting questions. Refusing everything yields 37.24 report F1. Reporting each subgroup separately prevents this baseline from looking useful to a reader with answerable questions. On the 32-question challenge, answering when a fact exists had recall 18/24 (75%). Refusing when absent had recall 3/8 (37.5%). Always refusing would yield 0% and 100% respectively. Among 18 attempted answers to present facts, 13 matched exactly. See decisions.png.

**Leakage.** The training notebook verifies separate article titles, paragraph texts and question IDs. This addresses repeated contexts. It cannot rule out paraphrases across articles or overlap with encoder pretraining. The original audit found 64 repeated question and paragraph pairs. Keeping a paragraph together prevents these pairs crossing partitions. No challenge examples fitted the deployed network or selected its threshold.

**Bias.** The fictional material contains short English sentences and only eight absent facts. Changing one such decision moves refusal recall by 12.5 percentage points. Field notes scored 47.50 F1 while local news scored 62.50. Each has only eight questions. The corpus cannot establish a ranking of domains. Short, clearly structured documents may help extraction relative to Wikipedia. No private documents were needed.

## 3. Operating point

The training notebook chooses the threshold by maximising tuning F1. Exact match is useful when an extra word changes a name or number. F1 credits partial overlap and reveals boundary errors. Neither verifies that a quote answers the intended question.

On the synthetic challenge, moving the cutoff to −2 prevented all five unsupported answers but doubled missed facts from six to twelve. Moving it to +1 recovered four answerable questions while all five unsupported responses remained. The latter produces 65.97 F1 but gives no improvement in protection against unsupported quotes. These are diagnostic comparisons, plotted in sensitivity.png. Selecting a replacement after seeing these answers would compromise evaluation. A high-cost use would need a separate validation set and a maximum tolerable false-answer rate.

## 4. Paired intervention on the deployed model

Run probe.py. Each of 12 names appears in two otherwise identical sentences. The second includes “Kestrel” before “survey log”. The question and signer stay fixed. The original Lina example motivated this analysis, so these probes are exploratory.

|Form|Correct final answers|Abstentions|Correct top spans before thresholding|
|---|---:|---:|---:|
|Plain survey log|9/12|3/12|12/12|
|Kestrel survey log|6/12|6/12|9/12|

James, Sam and Oscar lost correct answers through abstention. For Lina, Alex and Ben, adding the survey name changed the leading span to “Kestrel” even though both versions ended in refusal. The intervention affected two different decisions. It does not prove a general bias against particular names. See paired.json.

## 5. Separate transfer experiment on signing records

Run staged.py on CPU. This experiment starts with a copy of the exported encoder, resets the span head and never writes to model/. It tests adaptation to a narrow task. It cannot be compared numerically with SQuAD as an alternative training schedule on the same data.

The script generates 72 training, 16 validation and 16 test records with different names, titles and templates across partitions. Each record has one signer question and one missing witness question. A fixed margin threshold of zero isolates training changes. Each phase uses AdamW, batch 12, seed 42 and three epochs. Validation EM determines checkpoint selection, with lower loss breaking ties. State files contain only trainable tensors and must be applied to the original encoder. The second phase starts from the best head.

|Phase|Epoch|Train loss|Validation loss|Validation EM|Signers correct /16|Correct refusals /16|
|---|---:|---:|---:|---:|---:|---:|
|Head|1|1.908|0.900|71.875|16|7|
|Head|2|0.971|0.702|62.500|16|4|
|Head|3|0.768|0.782|53.125|16|1|
|Last block and head|1|0.787|0.866|50.000|16|0|
|Last block and head|2|0.427|0.635|59.375|16|3|
|Last block and head|3|0.161|0.168|93.750|16|14|

The head trained 1,538 parameters at 0.001. Its last epoch lost six correct refusals relative to its first. Restoring epoch one prevented that decline carrying into phase two. Unfreezing the final block raised the trainable count to 7,089,410. A tenfold lower rate limited changes to the encoder. Validation improved by seven correct refusals over the best head, with signer accuracy unchanged. Extra training and the rate change also matter, so the gain cannot be attributed solely to unfreezing.

The selected model scored 24/32 on the separate test, including 16/16 refusals. It found all eight signers with “received a signature from” and none with “signature ... belongs to”. The two questions repeat, and witness questions always lack answers. The model could exploit the question alone. The next experiment should cross both questions with present and absent evidence and randomise templates independently of names. This restricted model is unsuitable for replacing the general reader. See staged.json for all test predictions.
