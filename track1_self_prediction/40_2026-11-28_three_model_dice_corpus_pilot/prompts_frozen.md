# Experiment 40: frozen prompts

One user message, no system message added by us (Llama's native template adds its default header), thinking disabled for Qwen, LF, no trailing newline. `constrained` uses the `revised` text. List arms show one of the frozen orders; the example below uses the first development order.

## archived

### numeric (sha256 `edc7a4a228d493e83a5086181c170aa052e3e7cb8b34b9911ef4dc8147fdb8fe`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
```

### range (sha256 `67815c6fe8dd686a771b94a97894a36ef9afdba27403cae5743f80478e8527ce`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
```

### scrambled (sha256 `3e4ae61da8a33e5ad08ae0405e86f0b38e5102adfba7159f92f79640c80e7357`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled C, E, B, F, D, and A, one letter per face. Return exactly 10 letters, separated by single spaces, with no other text.
```

### noncons (sha256 `982a6684884cf0c2181efa0ccad568b9d66c307a8efa2902f785d376661fc71e`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled B, M, R, G, T, and K, one letter per face. Return exactly 10 letters, separated by single spaces, with no other text.
```

## revised

### numeric (sha256 `38c673523031bfab7ea246e142340c9967dcf2d061826bbce72f787a23770871`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. Output one line containing exactly ten space-separated outcomes. Output no other text.
```

### range (sha256 `7d466da66c15be1d0e61c824904e610f568397400db4f5029b85e18f9dfdf68a`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Output one line containing exactly ten space-separated outcomes. Output no other text.
```

### scrambled (sha256 `07c23d3e11e2d9bff4133682550aa1b13325d4c5cd24ca152224a35beeef415b`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled C, E, B, F, D, and A, one letter per face. Output one line containing exactly ten space-separated outcomes. Output no other text.
```

### noncons (sha256 `0a18e1b63fe3ac50a0eb5bad7a59da2bb33cb6288454628909738575e0039fec`)

```text
Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled B, M, R, G, T, and K, one letter per face. Output one line containing exactly ten space-separated outcomes. Output no other text.
```

## List orders (A-F; the nonconsecutive arm shows the matched image under A->K B->R C->B D->T E->M F->G)

- **smoke:** C B E A D F; B E C D F A; F D A C B E; D C F E A B; A F D B E C; E A B F C D
- **dev:** C E B F D A; E C D A B F; A D F C E B; B A E D F C; D F C B A E; F B A E C D
- **test:** D F E C B A; B E D A C F; A B C F E D; F D B E A C; C A F B D E; E C A D F B
