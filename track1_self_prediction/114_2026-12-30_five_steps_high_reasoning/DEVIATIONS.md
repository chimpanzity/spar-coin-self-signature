# Exp114 deviations

## 1. Unparseable response body halted the places run (2026-12-30, about 11:33 UTC)

- **What happened:** after 143 of the 942 places rows, one request (`e114|main-high|places|bakery-bakery|K|2=park`, Kimi High) received
  an HTTP response whose body was not valid JSON: 209 characters of whitespace over 38 lines, then nothing, consistent with keep-alive
  padding on a long non-streaming request followed by a cut connection. Python raises `json.JSONDecodeError`, a subclass of
  `ValueError`. The runner's dispatch loop treats `ValueError` as a guard refusal, so it halted the run (`guard: Expecting value: line 39
  column 1 (char 209)`). No call record, failure record or ledger line was written for that attempt.
- **Fix (code change after data, engineering only):**
  - `runner.py` now treats a `ValueError` raised while reading the response as a transport failure, like a timeout. The attempt is held
    at its worst-case cost as billing-unknown and retried under the existing rules (at most 5 attempts, identical body).
  - A regression test covers it (`test_unparseable_body_is_a_transport_failure_not_a_halt`).
  - No request body, parser, row, ceiling, threshold or analysis changed. The fix commit lists every changed line.
- **Ledger:**
  - The unrecorded attempt was appended to `raw/main/ledger.jsonl` as `attempt_billing_unknown`, held at the row's worst case of
    $0.494520. Its true cost is unknown and is probably far lower.
  - Committed spend therefore overstates rather than understates.
- **Resume:**
  - The halt was cleared with a recorded reason (`run_status.json`). The affected row had no completed response, so it is re-sent
    once on resume as a transport retry.
  - The other 799 places rows had not been sent. None of the 143 completed rows is re-sent.
  - No answer or accuracy was looked at before resuming. Only the quality table (validity, statuses, token use) was produced by the
    `analyse` run that diagnosed the halt.
