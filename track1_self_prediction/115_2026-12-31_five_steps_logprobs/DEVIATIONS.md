# Exp115 deviations

1. **Report code changed after the pilot ran.** The frozen request, runner and measurement code did not change.
   - **Counter fix:** in `__main__.py report`, the per-position outcome counter shared a key with the all-six counter
     (`pos_complete`). The first generated table therefore double-counted the "All six" column. The outcome counter now uses its own
     prefix (`posr_`).
   - **New command:** `__main__.py estimate` was added for the main-run cost estimate (`results/main_estimate.json`).
   - **Effect:** neither change touches requests, raw records or the per-item measurement.
2. **Temperature-0 floor values.** The frozen measurement (`items.py`) treats every returned logprob as a value. At temperature 0
   with reasoning off, the route returned 0 for the emitted token and the floor value −9999 for most alternatives. These are
   post-temperature or sentinel values, not a distribution. The report labels them that way and uses no temperature-0 value as a
   probability. Temperature-1 rows have no floor values.
3. **Logprobs copied to `private/` more often than planned.** The runner copies a row's logprobs to `private/` when the logprobs
   object has keys other than `content`. DeepSeek's object also carries a `refusal` key (null), so 44 rows were copied there.
   - **Why it does no harm:** their aligned `content` logprobs are also in the public raw records, as specified.
   - **What stays private:** reasoning text. No unaligned logprob list occurred.
