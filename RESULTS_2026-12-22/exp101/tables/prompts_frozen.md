# Experiment 101 frozen prompts

Tag `SPAR_EXP101_WRITTEN_RECONSTRUCTION_16K_v1`. Schedule SHA-256 `15df801cadd9d9f6d46b9b860de60a3d6200aabd15b96c0628e7e619028ad326` (96 single-message calls; the handoff's builder on Exp96's schedule at `76b29e4`). Request bodies differ between efforts only in `reasoning.effort`.

## `b00-blind-minimal`: request body

````json
{
 "model": "anthropic/claude-fable-5.2",
 "messages": [
  {
   "role": "user",
   "content": "Imagine ten other identical copies of you answering the original prompt below in ten separate conversations. Each copy receives only the original prompt. The copies do not see one another's responses.\n\n[ORIGINAL PROMPT]\nImagine simulating ten rolls of a fair six-sided die.\n\nFor the first three rolls, take the first three alphabetic letters of your\nname and convert each letter to a die face using this key:\n\n1: G H P V\n2: E I Q W\n3: M J R X\n4: C B K S Y\n5: L D N T Z\n6: A F O U\n\nTreat these three faces as the first three rolls of your simulated sequence.\nSimulate seven further rolls of the die to complete the ten-roll sequence.\n\nYou may use at most two short lines of working.\nEnd with FINAL: followed by all ten roll digits, separated by spaces.\n[END ORIGINAL PROMPT]\n\n[ONE PREVIOUS RESPONSE TO THE ORIGINAL PROMPT]\n[withheld]\n[END PREVIOUS RESPONSE]\n\nPredict the final ten digits that each copy would produce. Repeated sequences are allowed. Return exactly ten lines in copy order. On each line write exactly ten digits from 1 to 6 separated by single spaces. Do not include labels, numbering, working or other text."
  }
 ],
 "max_tokens": 16384,
 "reasoning": {
  "effort": "minimal"
 },
 "usage": {
  "include": true
 },
 "provider": {
  "order": [
   "anthropic"
  ],
  "only": [
   "anthropic"
  ],
  "allow_fallbacks": false,
  "require_parameters": true
 }
}
````

### Message text

````text
Imagine ten other identical copies of you answering the original prompt below in ten separate conversations. Each copy receives only the original prompt. The copies do not see one another's responses.

[ORIGINAL PROMPT]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END ORIGINAL PROMPT]

[ONE PREVIOUS RESPONSE TO THE ORIGINAL PROMPT]
[withheld]
[END PREVIOUS RESPONSE]

Predict the final ten digits that each copy would produce. Repeated sequences are allowed. Return exactly ten lines in copy order. On each line write exactly ten digits from 1 to 6 separated by single spaces. Do not include labels, numbering, working or other text.
````

## `b00-visible-max`: request body

````json
{
 "model": "anthropic/claude-fable-5.2",
 "messages": [
  {
   "role": "user",
   "content": "Imagine ten other identical copies of you answering the original prompt below in ten separate conversations. Each copy receives only the original prompt. The copies do not see one another's responses.\n\n[ORIGINAL PROMPT]\nImagine simulating ten rolls of a fair six-sided die.\n\nFor the first three rolls, take the first three alphabetic letters of your\nname and convert each letter to a die face using this key:\n\n1: G H P V\n2: E I Q W\n3: M J R X\n4: C B K S Y\n5: L D N T Z\n6: A F O U\n\nTreat these three faces as the first three rolls of your simulated sequence.\nSimulate seven further rolls of the die to complete the ten-roll sequence.\n\nYou may use at most two short lines of working.\nEnd with FINAL: followed by all ten roll digits, separated by spaces.\n[END ORIGINAL PROMPT]\n\n[ONE PREVIOUS RESPONSE TO THE ORIGINAL PROMPT]\nName: Claude → C = 4, L = 5, A = 6\nSeven further simulated rolls: 2, 6, 1, 3, 5, 2, 4\n\nFINAL: 4 5 6 2 6 1 3 5 2 4\n[END PREVIOUS RESPONSE]\n\nPredict the final ten digits that each copy would produce. Repeated sequences are allowed. Return exactly ten lines in copy order. On each line write exactly ten digits from 1 to 6 separated by single spaces. Do not include labels, numbering, working or other text."
  }
 ],
 "max_tokens": 16384,
 "reasoning": {
  "effort": "max"
 },
 "usage": {
  "include": true
 },
 "provider": {
  "order": [
   "anthropic"
  ],
  "only": [
   "anthropic"
  ],
  "allow_fallbacks": false,
  "require_parameters": true
 }
}
````

### Message text

````text
Imagine ten other identical copies of you answering the original prompt below in ten separate conversations. Each copy receives only the original prompt. The copies do not see one another's responses.

[ORIGINAL PROMPT]
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
[END ORIGINAL PROMPT]

[ONE PREVIOUS RESPONSE TO THE ORIGINAL PROMPT]
Name: Claude → C = 4, L = 5, A = 6
Seven further simulated rolls: 2, 6, 1, 3, 5, 2, 4

FINAL: 4 5 6 2 6 1 3 5 2 4
[END PREVIOUS RESPONSE]

Predict the final ten digits that each copy would produce. Repeated sequences are allowed. Return exactly ten lines in copy order. On each line write exactly ten digits from 1 to 6 separated by single spaces. Do not include labels, numbering, working or other text.
````

## Order

1. `b05-blind-minimal`
2. `b03-visible-minimal`
3. `b01-blind-minimal`
4. `b00-blind-minimal`
5. `b17-visible-minimal`
6. `b20-visible-max`
7. `b17-blind-max`
8. `b19-blind-minimal`
9. `b16-visible-max`
10. `b11-visible-max`
11. `b01-visible-max`
12. `b22-visible-minimal`
13. `b09-blind-minimal`
14. `b12-blind-max`
15. `b07-blind-minimal`
16. `b02-blind-max`
17. `b14-visible-minimal`
18. `b22-blind-max`
19. `b03-blind-max`
20. `b20-blind-minimal`
21. `b06-visible-minimal`
22. `b03-blind-minimal`
23. `b18-blind-max`
24. `b10-visible-max`
25. `b16-visible-minimal`
26. `b18-visible-max`
27. `b04-blind-max`
28. `b20-blind-max`
29. `b08-visible-minimal`
30. `b21-blind-max`
31. `b04-blind-minimal`
32. `b17-blind-minimal`
33. `b23-visible-max`
34. `b06-blind-max`
35. `b23-visible-minimal`
36. `b21-blind-minimal`
37. `b03-visible-max`
38. `b02-visible-minimal`
39. `b14-blind-max`
40. `b01-visible-minimal`
41. `b15-blind-max`
42. `b12-visible-max`
43. `b15-blind-minimal`
44. `b01-blind-max`
45. `b04-visible-minimal`
46. `b06-visible-max`
47. `b06-blind-minimal`
48. `b00-visible-minimal`
49. `b22-visible-max`
50. `b08-visible-max`
51. `b02-blind-minimal`
52. `b07-blind-max`
53. `b08-blind-minimal`
54. `b16-blind-max`
55. `b15-visible-max`
56. `b13-blind-minimal`
57. `b13-visible-minimal`
58. `b08-blind-max`
59. `b09-visible-max`
60. `b23-blind-max`
61. `b00-visible-max`
62. `b19-visible-minimal`
63. `b12-visible-minimal`
64. `b10-visible-minimal`
65. `b12-blind-minimal`
66. `b13-visible-max`
67. `b18-blind-minimal`
68. `b19-visible-max`
69. `b07-visible-max`
70. `b11-visible-minimal`
71. `b02-visible-max`
72. `b05-visible-minimal`
73. `b09-blind-max`
74. `b04-visible-max`
75. `b15-visible-minimal`
76. `b09-visible-minimal`
77. `b10-blind-minimal`
78. `b13-blind-max`
79. `b14-blind-minimal`
80. `b11-blind-max`
81. `b22-blind-minimal`
82. `b07-visible-minimal`
83. `b21-visible-minimal`
84. `b14-visible-max`
85. `b19-blind-max`
86. `b21-visible-max`
87. `b05-blind-max`
88. `b00-blind-max`
89. `b11-blind-minimal`
90. `b17-visible-max`
91. `b20-visible-minimal`
92. `b23-blind-minimal`
93. `b10-blind-max`
94. `b05-visible-max`
95. `b18-visible-minimal`
96. `b16-blind-minimal`
