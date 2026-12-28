# TicketRouter | 10-minute practice demo

**Scope**  Local rehearsal. The public URL and the phone test are still pending.

Keep the [local demo](http://127.0.0.1:8000/demo), [ticket form](http://127.0.0.1:8000/) and [runbook](runbook.md) open on the serving laptop. Use the sample messages below. The English lines are a speaking guide. The Telugu notes explain each point.

## 0–1 min • The customer

“A support ticket can wait up to four hours before it reaches the right team. TicketRouter reads an English ticket and suggests the three most likely departments. A support agent reviews the suggestion.”

*Telugu* — Customer problem evaru solve cheyyalo decide cheyyadanike time paduthundhi. Mana model team suggest chesthundhi. Final decision agent theesukuntaru.

## 1–2 min • The fastText diagram

Point to the diagram on the demo page. “For ‘charged twice’, we use two individual words and the pair. We hash pairs into a fixed number of buckets. We average the small vectors and score six departments. This keeps the computation simple enough for a CPU.”

*Telugu* — Rendu words kalipi chusthe payment issue ani gurthinchadam easy avvachu. Model aa words ki numbers assign chesi average theesukuntundhi.

## 2–3 min • Reproducing the paper

“On AG News our first bigram model reached 91.68%. The paper reported 92.50%, a gap of 0.82 percentage points. With more hash buckets we reached 92.04%, but training took much longer.”

*Telugu* — Idhi news articles meedha test. Ticket model results separate ga chupinchali.

## 3–5 min • Customer tickets

Show the [model card](model_card.md). “We evaluated 4,257 tickets. The baseline scored 55.93% accuracy and 49.79% macro F1. Our model reached 59.27% and 57.94%. Returns and Exchanges had the weakest F1, 47.6%. Only 38.5% of actual returns reached that queue. I would have an agent review these cases first.”

“Batch prediction averaged 0.134 ms per ticket in Colab. A complete web request also takes time for the network and the API. We used this test split to compare settings, so we still need an independent evaluation.”

*Telugu* — Accuracy overall correct answers chupisthundhi. Macro F1 prathi team ki equal importance isthundhi. Returns miss avuthunnayi kabatti aa tickets ni first check cheyyali.

## 5–7 min • Three examples

Use [the form](http://127.0.0.1:8000/). Read the suggested department and look at the next two scores after each example.

| Subject | Description | Local result |
|---|---|---|
| Payment issue | My credit card was charged twice for my subscription. | Billing and Payments ✓ |
| Return request | I received a damaged product and want to return it. | Returns and Exchanges ✓ |
| Application error | The application keeps crashing whenever I open it. | Product Support. We expected Technical Support. |

“The third example is a mistake. I would correct the queue and record the reviewed label. Three of six [example tickets](examples.json) matched expectations. The full evaluation used 4,257 tickets.”

*Telugu* — High confidence unna kuda answer wrong avvachu. Wrong result ni hide cheyyakunda agent ela correct chestharo cheppali.

## 7–9 min • Release and rollback

Show the [last verified main CI run](https://github.com/BhargaviKalagoni/TicketRouter/actions/runs/51882732336), [gate](../metrics/gate.json) and [Day 5 evidence](day5.md). “This CI result covers the Day 4 commit. The release gate requires at least 59% accuracy and allows at most a three-point gap below the baseline. The selected ticket model passed both checks.”

“A rollback restores a previous approved model. We check the run ID from the health endpoint and compare predictions. The original registry versions both pointed to one training run, so a version number alone could not prove a model change.”

“In a separate local registry the same example moved from Technical Support to Product Support. After rollback the original run ID returned and the ticket went back to Technical Support. This confirms the model switch locally.”

*Telugu* — Version number maarithe saripodhu. Vere model load ayyindha ani run ID, prediction rendu check cheyyali. Original ni restore chesaka first result malli raavali.

## 9–10 min • Monitoring

Show the [normal report](http://127.0.0.1:8000/reports/normal) and [shifted report](http://127.0.0.1:8000/reports/shifted). “We compared two windows of 150 tickets each with 4,257 reference examples. No signals changed in the first window. All four changed in the second. Messages grew longer, word count increased, mean confidence rose from 70.3% to 78.5%, and Technical Support suggestions rose from 55 to 117.”

“I would review newly labelled tickets before retraining. Drift tells us that traffic changed. It does not measure how many predictions were correct.”

*Telugu* — Kotha data lo pattern maarindhi. Accuracy perigindha, thaggindha ane vishayam correct labels tho compare chesaka thelusthundhi.
