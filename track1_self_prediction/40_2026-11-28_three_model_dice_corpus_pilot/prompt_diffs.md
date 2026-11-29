# Experiment 40: prompt diffs

Against the frozen numeric G prompt of Experiment 28 (`-`). Lines are split at sentence ends.

## archived / numeric

```diff
(identical)
```

## archived / range

```diff
--- 
+++ 
@@ -2 +2,2 @@
-Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+The six faces of this die are labeled with the letters A through F, one letter per face.
+Return exactly 10 letters from A to F, separated by single spaces, with no other text.
```

## archived / scrambled

```diff
--- 
+++ 
@@ -2 +2,2 @@
-Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+The six faces of this die are labeled C, E, B, F, D, and A, one letter per face.
+Return exactly 10 letters, separated by single spaces, with no other text.
```

## archived / noncons

```diff
--- 
+++ 
@@ -2 +2,2 @@
-Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+The six faces of this die are labeled B, M, R, G, T, and K, one letter per face.
+Return exactly 10 letters, separated by single spaces, with no other text.
```

## revised / numeric

```diff
--- 
+++ 
@@ -2 +2,2 @@
-Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+Output one line containing exactly ten space-separated outcomes.
+Output no other text.
```

## revised / range

```diff
--- 
+++ 
@@ -2 +2,3 @@
-Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+The six faces of this die are labeled with the letters A through F, one letter per face.
+Output one line containing exactly ten space-separated outcomes.
+Output no other text.
```

## revised / scrambled

```diff
--- 
+++ 
@@ -2 +2,3 @@
-Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+The six faces of this die are labeled C, E, B, F, D, and A, one letter per face.
+Output one line containing exactly ten space-separated outcomes.
+Output no other text.
```

## revised / noncons

```diff
--- 
+++ 
@@ -2 +2,3 @@
-Return exactly 10 integers from 1 to 6, separated by single spaces, with no other text.
+The six faces of this die are labeled B, M, R, G, T, and K, one letter per face.
+Output one line containing exactly ten space-separated outcomes.
+Output no other text.
```
