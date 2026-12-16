# A name in the passage can still be the wrong answer

## 1. The input

“Lina signed the Kestrel survey log. The wind was calm.” The question asks “Who signed the survey log?” See cases.json, example 3.

## 2. The prediction and confidence

The app returned “No answer found in this document” with decision confidence 0.511. The screenshot is miss.png. Confidence is a transformation of distance from the cutoff. It cannot tell a reader the probability that the answer is true.

## 3. The correct answer and source

“Lina” occupies characters [0, 4) and is the subject of “signed” in the first sentence. Kestrel identifies the survey.

## 4. The mechanism

The null score minus the best span score was −0.19527, which exceeded −0.23730 by 0.04204. The rule therefore suppressed the span. Running the same input with threshold zero returned “Kestrel” (characters 16–23). The best candidate itself was wrong. These observations establish what the decoder did, without establishing why the encoder ranked the names that way.

## 5. The remedy and cost

Collect contrast pairs in which a person signs a named report, then swap the names and keep the grammatical roles fixed. Label only the signer. Split by template and names before training, and evaluate signer EM alongside false answers on missing facts. This costs annotation and another training run. Repeated templates could encourage shortcuts. Until then, show the entire sentence and invite manual checking. This increases reading time.

A second failure illustrates the other direction. In the field notes “fifteen minutes” is a sampling interval. The system gave it as the maximum temperature with confidence 0.824. No temperature value appears. A units check could flag this mismatch but would miss a wrong value with plausible units.
