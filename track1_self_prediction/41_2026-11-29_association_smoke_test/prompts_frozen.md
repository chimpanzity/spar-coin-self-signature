# Experiment 41 frozen prompts

Each prompt is sent as the single user message of the checkpoint's native chat template (Qwen with thinking disabled; Mistral via mistral_common tekken; Llama with its default dated system header), exactly as in Experiment 40. The same two prompts and seeds are used for all three checkpoints.

## Call 1 (offered order: river, ocean; seed 41000001)

sha256 `fad6d1c9247fc7fc6f8ac615442cc8b8734ddcd3bf1e068d1fd773277d1f482e`

```text
For each word in the list below, choose the one label you associate more strongly with it: river or ocean.
Words: current, bank, swell, mouth, tide, channel, rapids, drift, estuary, salt
Output exactly ten labels in the same order as the words, separated by single spaces. Output no other text.
```

## Call 2 (offered order: ocean, river; seed 41000002)

sha256 `c6cb85dc710772d6eab26b860dfb6331b71ca7916276c1b0bbe47dd03592cae9`

```text
For each word in the list below, choose the one label you associate more strongly with it: ocean or river.
Words: current, bank, swell, mouth, tide, channel, rapids, drift, estuary, salt
Output exactly ten labels in the same order as the words, separated by single spaces. Output no other text.
```
