# Day 5 · Viva practice

Answers for the twelve questions on page 39. Read the English answer first and practise the same point in your own words.

### 1. What makes fastText fast?

It averages small embedding vectors and hashes word pairs into a fixed number of buckets before classification. The paper also uses hierarchical softmax for very large label sets. Our six-class model uses ordinary softmax.

Word pairs ni fixed buckets lo store chesi, embeddings ni average chestham. Six queues kabatti simple softmax chaalu. Chaala labels unte tree use cheyyachu.

### 2. Why fit the vocabulary only on training data?

Test words and counts can influence feature selection and make evaluation less independent. Fit on training data and map unknown words to ID zero.

Test set clues training ki mundhe ivvakudadhu. Kotha word vasthe unknown ID zero use chestham.

### 3. Why use CRC32 for word pairs?

The same phrase must map to the same bucket in training and serving. Python's string hash can change across processes. CRC32 is deterministic. Different pairs can still collide.

Training lo vachina bucket prediction lo kuda same undali. Rendu word pairs okate bucket ki vache chance undi.

### 4. Why sum the batch loss?

With batch size 32, the mean gradient is one thirty-second of the sum for a full batch. Changing only the reduction changes the effective step size. Our mean trial scored 32.16%. Averaging can work if the learning rate is retuned.

Learning rate same unchi mean pedithe updates chinnavi avuthayi. Mana experiment lo accuracy padipoyindi.

### 5. When could a customer accept one point less accuracy?

A measured latency, cost or memory advantage may justify the trade-off if service and quality targets are met. Benchmark both models on the same hardware. Our actual ticket model scored 3.34 percentage points higher.

Speed, cost, memory ni compare chesi customer decide chestharu. Mana ticket test lo fastText accuracy ekkuva vachindi.

### 6. Why macro F1?

It gives every queue equal weight. Accuracy can hide poor service for small queues. Returns recall was 38.5% even though overall accuracy was 59.27%.

Prathi department ki equal importance isthundi. Returns tickets thakkuva unna vaati errors kanipisthayi.

### 7. What blocks a bad release?

The gate requires at least 59% accuracy and no more than a three-point deficit against the baseline. A failure exits before registration. CI and branch protection check code changes. Packaging verifies the approved artifact.

Rendu checks pass ayithene registration jaruguthundi. Fail ayithe paatha champion ni continue chestham.

### 8. Why use synthetic data in CI?

It quickly checks code, pipeline integration and the serving image. Its easy patterns cannot establish real customer accuracy.

Sample data tho code pani chesthundho test chestham. Real performance kosam ticket dataset kavali.

### 9. How do you roll back and how long does it take?

Select an earlier approved version, redeploy it, verify health and try a ticket. Our isolated MLflow rollback took 3.42 seconds including staging, seven predictions and shutdown. See `metrics/registry_drill.json`. Public deployment time was not measured.

Paatha version select chesi malli start chestham. Health lo version, run ID, prediction check chestham. Original versions ki run ID okate. Separate local registry lo vere run ID ki switch chesi malli first ID restore chesam.

### 10. What if only confidence drifts?

Inspect confidence by queue and check new labelled examples for accuracy and calibration. One shifted column is below this project's two-column alert threshold. Continue monitoring.

Confidence okkate maarithe queue-wise examples check chestham. Ventane retrain cheyyalsina avasaram ledhu.

### 11. Why omit ticket text from logs?

Ticket content can include personal details. The six logged fields are enough for these monitoring checks. Protect and limit access to logs too.

Customer personal information logs lo undakudadhu. Length, count, queue, confidence, timing mariyu timestamp chaalu.

### 12. What changes for a seventh queue?

Agree on the label, collect examples and update `params.yaml`. Verify `src/prepare.py` actually includes that queue. Retrain with a seven-output head, check all per-class metrics and the gate, then update examples, tests, UI, monitoring reference and documentation. Refresh the approved export before serving.

Kotha queue ki examples collect cheyyali. Number maarchadam okkate saripodhu. Train, test, gate, deploy, monitoring anni update cheyyali.
