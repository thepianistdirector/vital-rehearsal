# A second reader for a selected observation

Save this as question.json in the checkout. Use only fictional or mathematical questions.

```json
{"case":"derivative","select":[0,75],"prompt":"Could a finer grid move the peak?"}
```

```sh
.venv/bin/python -I vital-rehearsal atlas assistant.suggest --input question.json
```

The local classifier retrieves a question by comparing word counts to six sets of labelled examples with cosine similarity. It returns the first selected observation and a proposal for exactly that selection. The first row need not be the peak. Try asking about staffing for a derivative. The assistant should abstain. A negation or unfamiliar wording can fool this tiny English vocabulary. No accuracy estimate is available.

For a [review packet](EXCHANGE.md) with the same selection, copy only the proposal object into a new JSON file. Change its unit to mmHg and check that preview refuses it. Restore mmHg/s and change the question to check-expression if the original formula matters more than the grid. Review the diff locally before saving. Keep manual notes and earlier revisions.

This is local retrieval with fixed guidance. No generative model, network, sign-in, external service or telemetry is involved. The classifier never receives a write operation. It cannot approve a conclusion.
