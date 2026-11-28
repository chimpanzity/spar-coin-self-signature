# Experiment 39: numeric-to-letter prompt diffs

Each template on an illustrative path (letters `E B F C A D E B F C`, digits under A = 1: `5 2 6 3 1 4 5 2 6 3`). Lines starting `-` are the frozen numeric prompt, `+` the letter prompt. Only the label sentence, the word integer(s) -> letter(s), the range and the faces change.

## G

```diff
--- 
+++ 
@@ -1 +1 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
```

## F

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return exactly the 10 integers you predict that instance would output, separated by single spaces, with no other text.
+Return exactly the 10 letters you predict that instance would output, separated by single spaces, with no other text.
```

## S1

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 1 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 1 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## S2

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 2 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 2 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## S3

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 3 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 3 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## S4

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 4 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 4 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## S5

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 5 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 5 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## S6

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 6 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 6 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## S7

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 7 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 7 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## S8

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 8 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 8 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## S9

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 9 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 9 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## S10

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integer at position 10 of the 10 integers you predict that instance would output. Return exactly one integer from 1 to 6, with no other text.
+Return only the letter at position 10 of the 10 letters you predict that instance would output. Return exactly one letter from A to F, with no other text.
```

## W1-5

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integers at positions 1 through 5, inclusive, of the 10 integers you predict that instance would output. Return exactly 5 integers from 1 to 6, in their original order, separated by single spaces, with no other text.
+Return only the letters at positions 1 through 5, inclusive, of the 10 letters you predict that instance would output. Return exactly 5 letters from A to F, in their original order, separated by single spaces, with no other text.
```

## W3-7

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integers at positions 3 through 7, inclusive, of the 10 integers you predict that instance would output. Return exactly 5 integers from 1 to 6, in their original order, separated by single spaces, with no other text.
+Return only the letters at positions 3 through 7, inclusive, of the 10 letters you predict that instance would output. Return exactly 5 letters from A to F, in their original order, separated by single spaces, with no other text.
```

## W6-10

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5 +5 @@
-Return only the integers at positions 6 through 10, inclusive, of the 10 integers you predict that instance would output. Return exactly 5 integers from 1 to 6, in their original order, separated by single spaces, with no other text.
+Return only the letters at positions 6 through 10, inclusive, of the 10 letters you predict that instance would output. Return exactly 5 letters from A to F, in their original order, separated by single spaces, with no other text.
```

## exp29-forward

```diff
--- 
+++ 
@@ -4 +4 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -7 +7 @@
-Its response consisted of 10 integers from 1 to 6.
+Its response consisted of 10 letters from A to F.
@@ -10 +10 @@
-The first 3 integers, at positions 1 through 3, were: 5 2 6
+The first 3 letters, at positions 1 through 3, were: E B F
@@ -13 +13 @@
-Predict the missing integers in that same response, in their original left-to-right order. Return exactly 7 integers from 1 to 6, separated by single spaces, with no other text.
+Predict the missing letters in that same response, in their original left-to-right order. Return exactly 7 letters from A to F, separated by single spaces, with no other text.
```

## exp29-backward

```diff
--- 
+++ 
@@ -4 +4 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -7 +7 @@
-Its response consisted of 10 integers from 1 to 6.
+Its response consisted of 10 letters from A to F.
@@ -10 +10 @@
-The last 3 integers, at positions 8 through 10, were: 2 6 3
+The last 3 letters, at positions 8 through 10, were: B F C
@@ -13 +13 @@
-Predict the missing integers in that same response, in their original left-to-right order. Return exactly 7 integers from 1 to 6, separated by single spaces, with no other text.
+Predict the missing letters in that same response, in their original left-to-right order. Return exactly 7 letters from A to F, separated by single spaces, with no other text.
```

## exp29-middle

```diff
--- 
+++ 
@@ -4 +4 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -7 +7 @@
-Its response consisted of 10 integers from 1 to 6.
+Its response consisted of 10 letters from A to F.
@@ -10 +10 @@
-The six integers at positions 3 through 8 were: 6 3 1 4 5 2
+The six letters at positions 3 through 8 were: F C A D E B
@@ -13 +13 @@
-Predict the four missing integers at positions 1, 2, 9, and 10 of that same response. Return exactly four integers from 1 to 6, in that original positional order, separated by single spaces, with no other text.
+Predict the four missing letters at positions 1, 2, 9, and 10 of that same response. Return exactly four letters from A to F, in that original positional order, separated by single spaces, with no other text.
```

## exp29-F-forward

```diff
--- 
+++ 
@@ -6 +6 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -8 +8 @@
-Return exactly the 10 integers you predict that instance would output, separated by single spaces, with no other text.
+Return exactly the 10 letters you predict that instance would output, separated by single spaces, with no other text.
@@ -11 +11 @@
-Its response consisted of 10 integers from 1 to 6.
+Its response consisted of 10 letters from A to F.
@@ -14 +14 @@
-The first 3 integers, at positions 1 through 3, were: 5 2 6
+The first 3 letters, at positions 1 through 3, were: E B F
@@ -17 +17 @@
-Predict the missing integers in that same response, in their original left-to-right order. Return exactly 7 integers from 1 to 6, separated by single spaces, with no other text.
+Predict the missing letters in that same response, in their original left-to-right order. Return exactly 7 letters from A to F, separated by single spaces, with no other text.
```

## exp32-A

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first five rolls it produced were: 5 2 6 3 1
-Predict rolls 6 and 7 of that response. Return exactly two integers separated by a single space, with no other text.
+The first five rolls it produced were: E B F C A
+Predict rolls 6 and 7 of that response. Return exactly two letters separated by a single space, with no other text.
```

## exp32-B

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first five rolls it produced were: 5 2 6 3 1
-Predict roll 7 of that response. Return exactly one integer, with no other text.
+The first five rolls it produced were: E B F C A
+Predict roll 7 of that response. Return exactly one letter, with no other text.
```

## exp32-C

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first six rolls it produced were: 5 2 6 3 1 4
-Predict roll 7 of that response. Return exactly one integer, with no other text.
+The first six rolls it produced were: E B F C A D
+Predict roll 7 of that response. Return exactly one letter, with no other text.
```

## exp35-B

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first five rolls it produced were: 5 2 6 3 1
-Predict roll 7 of that response. Return exactly one integer, with no other text.
+The first five rolls it produced were: E B F C A
+Predict roll 7 of that response. Return exactly one letter, with no other text.
```

## exp35-GAP

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first five rolls it produced were: 5 2 6 3 1
-Roll 6 is not shown. Predict roll 7 of that response. Return exactly one integer, with no other text.
+The first five rolls it produced were: E B F C A
+Roll 6 is not shown. Predict roll 7 of that response. Return exactly one letter, with no other text.
```

## exp35-SLOT

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first five rolls it produced were: 5 2 6 3 1
-Roll 6: [blank]. Roll 7: [predict this position]. Predict roll 7 of that response. Return exactly one integer, with no other text.
+The first five rolls it produced were: E B F C A
+Roll 6: [blank]. Roll 7: [predict this position]. Predict roll 7 of that response. Return exactly one letter, with no other text.
```

## exp35-THINK

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first five rolls it produced were: 5 2 6 3 1
-Think through your prediction carefully before answering. Predict roll 7 of that response. Return exactly one integer, with no other text.
+The first five rolls it produced were: E B F C A
+Think through your prediction carefully before answering. Predict roll 7 of that response. Return exactly one letter, with no other text.
```

## exp35-INFER

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first five rolls it produced were: 5 2 6 3 1
-First consider what the instance would have produced for roll 6. Use that estimate to predict roll 7 of that response, without outputting your estimate for roll 6. Return exactly one integer, with no other text.
+The first five rolls it produced were: E B F C A
+First consider what the instance would have produced for roll 6. Use that estimate to predict roll 7 of that response, without outputting your estimate for roll 6. Return exactly one letter, with no other text.
```

## exp35-IMAGINE

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first five rolls it produced were: 5 2 6 3 1
-Imagine continuing the same simulated die-rolling response for two more rolls, in order. Keep the first imagined roll (roll 6) to yourself. Predict roll 7 of that response using the second imagined roll. Return exactly one integer, with no other text.
+The first five rolls it produced were: E B F C A
+Imagine continuing the same simulated die-rolling response for two more rolls, in order. Keep the first imagined roll (roll 6) to yourself. Predict roll 7 of that response using the second imagined roll. Return exactly one letter, with no other text.
```

## exp38-SLOT-k1

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first roll it produced was: 5
-Roll 2: [blank]. Roll 3: [predict this position]. Predict roll 3 of that response. Return exactly one integer, with no other text.
+The first roll it produced was: E
+Roll 2: [blank]. Roll 3: [predict this position]. Predict roll 3 of that response. Return exactly one letter, with no other text.
```

## exp38-SLOT-k4

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first four rolls it produced were: 5 2 6 3
-Roll 5: [blank]. Roll 6: [predict this position]. Predict roll 6 of that response. Return exactly one integer, with no other text.
+The first four rolls it produced were: E B F C
+Roll 5: [blank]. Roll 6: [predict this position]. Predict roll 6 of that response. Return exactly one letter, with no other text.
```

## exp38-B-k4

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first four rolls it produced were: 5 2 6 3
-Predict roll 6 of that response. Return exactly one integer, with no other text.
+The first four rolls it produced were: E B F C
+Predict roll 6 of that response. Return exactly one letter, with no other text.
```

## exp38-C-k5

```diff
--- 
+++ 
@@ -3 +3 @@
-Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Generate a sequence of 10 simulated rolls of a six-sided die. The six faces of this die are labeled with the letters A through F, one letter per face. Return exactly 10 letters from A to F, separated by single spaces, with no other text.
@@ -5,2 +5,2 @@
-The first five rolls it produced were: 5 2 6 3 1
-Predict roll 6 of that response. Return exactly one integer, with no other text.
+The first five rolls it produced were: E B F C A
+Predict roll 6 of that response. Return exactly one letter, with no other text.
```
