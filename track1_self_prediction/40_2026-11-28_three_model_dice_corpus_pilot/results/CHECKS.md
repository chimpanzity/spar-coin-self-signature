# Experiment 40: post-run checks

| # | Check | Result | Note |
|---|---|---|---|
| 1 | qwen: smoke rows match the frozen schedule (count, seeds, prompt hashes) | PASS | 96 rows |
| 2 | mistral: smoke rows match the frozen schedule (count, seeds, prompt hashes) | PASS | 96 rows |
| 3 | llama: smoke rows match the frozen schedule (count, seeds, prompt hashes) | PASS | 96 rows |
| 4 | format selection recomputed from smoke rows equals raw/selection.json | PASS | constrained |
| 5 | qwen: greedy and main rows match the frozen schedule | PASS | 132 rows |
| 6 | qwen: extension decisions recomputed from counts match the rows | PASS |  |
| 7 | qwen: seed repeat gives identical tokens | PASS |  |
| 8 | mistral: greedy and main rows match the frozen schedule | PASS | 132 rows |
| 9 | mistral: extension decisions recomputed from counts match the rows | PASS |  |
| 10 | mistral: seed repeat gives identical tokens | PASS |  |
| 11 | llama: greedy and main rows match the frozen schedule | PASS | 132 rows |
| 12 | llama: extension decisions recomputed from counts match the rows | PASS |  |
| 13 | llama: seed repeat gives identical tokens | PASS |  |
| 14 | strict validity, failure reason and parsed rolls recomputed from content | PASS |  |
| 15 | qwen: greedy replay of archived numeric (Exp. 28) and letter (Exp. 39) G outputs on this runner | PASS | numeric '5 2 6 3 1 4 6 2 5 3'; letter 'A B D F C E B A F D' |
| 16 | qwen S: model commit is the pinned revision | PASS |  |
| 17 | qwen C: model commit is the pinned revision | PASS |  |
| 18 | mistral: greedy replay of archived numeric (Exp. 28) and letter (Exp. 39) G outputs on this runner | PASS | numeric '4 2 6 1 3 5 2 4 6 1'; letter 'Here is your sequence of 10 simulated die rolls:\n\nC A F B D E A C B F' |
| 19 | mistral S: model commit is the pinned revision | PASS |  |
| 20 | mistral C: model commit is the pinned revision | PASS |  |
| 21 | llama S: file sizes and git blob ids equal the official revision | PASS | mirror RedHatAI/Llama-3.1-8B-Instruct@83c92747 |
| 22 | llama C: file sizes and git blob ids equal the official revision | PASS | mirror RedHatAI/Llama-3.1-8B-Instruct@83c92747 |
| 23 | list orders: smoke, development and test Latin squares disjoint, none alphabetical | PASS |  |
| 24 | no development order appears in a test row of a list arm | PASS |  |
| 25 | primary features are invariant to relabelling the faces (no symbols reach the matcher) | PASS |  |
| 26 | primary test banks share no raw trajectory with the development bank of the same checkpoint and arm | PASS |  |
