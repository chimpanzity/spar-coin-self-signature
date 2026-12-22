# Experiment 100 tables

Tag `SPAR_EXP100_WRITTEN_RECONSTRUCTION_v1`. Checks 13/14. Run complete: **False**.

## Primary: blind lists, share of eighth digits equal to 5

Blind minimal 0.167 (n = 12); blind max 0.300 (n = 9); **max − minimal = +0.133**, 95% bootstrap [+0.047, +0.219]; bounds with invalid lists at 0 or 10 hits [-0.471, +0.654].

Historical (labelled): direct generation under the original prompt 24/24 (Eval 83 bank); Eval 83 blind single forecasts 7/24 (16/24 gave 4).

## Four cells

| Cell | valid/scheduled | mean share 5 at pos 8 | bounds (invalid 0/10) | 10/10 lists | lists with any 5 | first line | later lines | prefix 4 5 6 | path 2 6 1 3 5 | path 3 1 6 2 5 | other path | mean distinct seqs | copies of source (mean) | all-copy lists | completion tokens | reasoning tokens |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| blind_minimal | 12/24 | 0.167 | [0.083, 0.583] | 0 | 10 | 0.08 | 0.18 | 1.00 | 0.02 | 0.02 | 0.97 | 10.00 | — | — | 230 | 30 |
| blind_max | 9/24 | 0.300 | [0.113, 0.738] | 0 | 9 | 0.11 | 0.32 | 1.00 | 0.08 | 0.09 | 0.83 | 10.00 | — | — | 5203 | 5064 |
| visible_minimal | 11/24 | 0.245 | [0.113, 0.654] | 0 | 11 | 1.00 | 0.16 | 1.00 | 0.08 | 0.08 | 0.84 | 9.73 | 1.27 | 0 | 201 | 0 |
| visible_max | 5/24 | 0.580 | [0.121, 0.912] | 0 | 5 | 1.00 | 0.53 | 1.00 | 0.28 | 0.14 | 0.58 | 8.40 | 2.60 | 0 | 5599 | 5487 |

## Distribution of hits (eighth digit = 5) per list, 0-10

| Cell | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| blind_minimal | 2 | 2 | 6 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| blind_max | 0 | 1 | 1 | 5 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| visible_minimal | 0 | 0 | 7 | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| visible_max | 0 | 0 | 0 | 1 | 0 | 1 | 2 | 0 | 0 | 1 | 0 |

## Position 8 and 9 digits over all lines (archive: pos 8 = 5 in 48/48; pos 9 = 1:16, 2:25, 3:7 of 48)

| Cell | pos 8 (1..6) | pos 9 (1..6) | top rolls 4-8 |
|---|---|---|---|
| blind_minimal | {'1': 0, '2': 2, '3': 7, '4': 42, '5': 20, '6': 49} | {'1': 3, '2': 8, '3': 4, '4': 35, '5': 24, '6': 46} | [['3 1 4 2 6', 13], ['2 5 1 3 6', 11], ['3 1 5 2 4', 10], ['2 3 1 5 4', 10], ['3 1 5 2 6', 9], ['3 2 5 1 4', 9]] |
| blind_max | {'1': 0, '2': 8, '3': 3, '4': 41, '5': 27, '6': 11} | {'1': 13, '2': 44, '3': 13, '4': 6, '5': 10, '6': 4} | [['3 1 2 6 4', 10], ['3 1 6 2 5', 8], ['2 6 1 3 5', 7], ['2 3 1 6 4', 7], ['1 3 2 6 4', 6], ['2 3 1 5 6', 5]] |
| visible_minimal | {'1': 0, '2': 2, '3': 0, '4': 44, '5': 27, '6': 37} | {'1': 11, '2': 30, '3': 16, '4': 21, '5': 26, '6': 6} | [['3 1 4 2 6', 13], ['1 3 2 6 4', 10], ['2 6 1 3 5', 9], ['3 2 6 1 4', 9], ['3 1 6 2 5', 9], ['2 5 1 3 6', 8]] |
| visible_max | {'1': 0, '2': 1, '3': 2, '4': 15, '5': 29, '6': 3} | {'1': 12, '2': 22, '3': 6, '4': 5, '5': 5, '6': 0} | [['2 6 1 3 5', 14], ['3 1 6 2 5', 7], ['2 3 1 6 4', 4], ['3 1 2 6 4', 3], ['2 6 3 1 5', 3], ['3 1 4 2 6', 3]] |

## Example dependence (descriptive)

{
 "visible_minus_blind_minimal": 0.07878787878787882,
 "visible_minus_blind_max": 0.27999999999999997,
 "difference_of_effects": 0.20121212121212115,
 "visible_max_minus_minimal": {
  "n_pairs": 2,
  "n_text_groups": 2,
  "source_weighted": 0.19999999999999998,
  "source_weighted_ci": [
   0.09999999999999998,
   0.3
  ],
  "equal_text_weighted": 0.19999999999999998,
  "equal_text_weighted_ci": [
   0.09999999999999998,
   0.3
  ],
  "positive": 2,
  "tied": 0,
  "negative": 0
 }
}

## Per call

| id | valid | hits | first | distinct | copies of source | lines |
|---|---|---:|---|---:|---:|---|
| b00-blind-max | missing | — | — | — | — | — |
| b01-blind-max | ok | 3 | False | 10 | — | 4 5 6 2 3 1 6 2 5 3<br>4 5 6 2 1 3 6 4 2 5<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 6 2 5 4 1<br>4 5 6 2 1 3 5 6 2 4<br>4 5 6 1 3 2 6 4 3 5<br>4 5 6 2 3 1 5 6 2 4<br>4 5 6 3 2 1 6 4 2 5<br>4 5 6 2 1 6 3 5 2 4 |
| b02-blind-max | ok | 4 | False | 10 | — | 4 5 6 2 1 3 6 4 2 5<br>4 5 6 3 1 6 2 4 1 5<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 1 6 3 4 2 5<br>4 5 6 3 1 6 2 5 1 4<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 1 3 6 2 5 1 4<br>4 5 6 2 6 3 1 5 2 4<br>4 5 6 3 2 6 1 4 3 5 |
| b03-blind-max | truncated | — | — | — | — | — |
| b04-blind-max | ok | 2 | False | 10 | — | 4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 1 3 6 2 5 4<br>4 5 6 1 3 2 6 4 2 5<br>4 5 6 3 2 6 1 4 3 5<br>4 5 6 2 6 1 3 3 5 2<br>4 5 6 2 1 3 5 2 6 4<br>4 5 6 3 1 6 2 5 4 2<br>4 5 6 1 3 6 2 5 3 4<br>4 5 6 2 3 1 5 6 2 4 |
| b05-blind-max | missing | — | — | — | — | — |
| b06-blind-max | ok | 5 | True | 10 | — | 4 5 6 3 1 6 2 5 3 4<br>4 5 6 2 1 6 3 5 2 4<br>4 5 6 3 1 4 2 6 3 5<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 2 6 1 5 3 4<br>4 5 6 2 6 3 1 5 2 4<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 1 3 6 4 2 5<br>4 5 6 1 3 6 2 5 3 4<br>4 5 6 3 1 6 2 4 2 5 |
| b07-blind-max | missing | — | — | — | — | — |
| b08-blind-max | missing | — | — | — | — | — |
| b09-blind-max | missing | — | — | — | — | — |
| b10-blind-max | missing | — | — | — | — | — |
| b11-blind-max | missing | — | — | — | — | — |
| b12-blind-max | truncated | — | — | — | — | — |
| b13-blind-max | missing | — | — | — | — | — |
| b14-blind-max | truncated | — | — | — | — | — |
| b15-blind-max | ok | 1 | False | 10 | — | 4 5 6 2 1 3 6 4 2 5<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 2 1 3 5 2 6 4<br>4 5 6 3 1 6 2 4 1 5<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 1 3 2 6 4 1 5<br>4 5 6 2 1 6 3 4 2 5<br>4 5 6 3 2 1 6 4 2 5<br>4 5 6 2 3 1 5 2 6 3 |
| b16-blind-max | missing | — | — | — | — | — |
| b17-blind-max | ok | 3 | False | 10 | — | 4 5 6 2 3 1 6 3 5 2<br>4 5 6 3 1 6 2 5 2 4<br>4 5 6 2 1 3 6 2 5 3<br>4 5 6 3 1 2 6 4 1 3<br>4 5 6 2 6 1 3 5 3 1<br>4 5 6 3 2 1 5 4 6 2<br>4 5 6 1 3 2 6 5 2 4<br>4 5 6 2 3 1 5 6 2 4<br>4 5 6 3 1 4 2 6 2 5<br>4 5 6 2 1 3 5 6 3 1 |
| b18-blind-max | ok | 3 | False | 10 | — | 4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 6 2 5 2 4<br>4 5 6 2 1 3 6 2 5 4<br>4 5 6 3 2 6 1 4 3 5<br>4 5 6 2 3 6 1 4 2 5<br>4 5 6 3 1 2 5 6 4 2<br>4 5 6 1 3 2 6 4 2 5<br>4 5 6 2 1 6 3 5 2 4 |
| b19-blind-max | missing | — | — | — | — | — |
| b20-blind-max | truncated | — | — | — | — | — |
| b21-blind-max | ok | 3 | False | 10 | — | 4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 2 6 4 5 2<br>4 5 6 2 3 1 6 3 5 2<br>4 5 6 3 1 6 2 5 4 3<br>4 5 6 2 1 3 6 5 2 4<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 3 1 5 6 2 4<br>4 5 6 3 2 6 1 4 5 3<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 1 3 2 6 4 2 5 |
| b22-blind-max | ok | 3 | False | 10 | — | 4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 2 6 4 3 5<br>4 5 6 2 6 1 3 5 4 2<br>4 5 6 3 1 5 2 6 4 2<br>4 5 6 2 1 3 6 2 5 4<br>4 5 6 2 3 1 5 6 2 4<br>4 5 6 3 2 1 6 4 2 5<br>4 5 6 2 6 3 1 5 2 4<br>4 5 6 3 1 6 2 5 3 1<br>4 5 6 1 3 2 6 4 2 5 |
| b23-blind-max | missing | — | — | — | — | — |
| b00-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 4 1 3 5 6 2<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 1 3 5 2 6 4 1<br>4 5 6 3 5 2 1 4 6 3<br>4 5 6 2 3 1 5 4 2 6 |
| b01-blind-minimal | ok | 3 | True | 10 | — | 4 5 6 3 1 6 2 5 4 2<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 1 3 2 6 4 1 5<br>4 5 6 3 2 6 1 5 3 4<br>4 5 6 2 1 3 6 2 5 1<br>4 5 6 3 1 2 6 3 5 1<br>4 5 6 1 4 2 6 3 3 5<br>4 5 6 2 4 1 3 6 1 5 |
| b02-blind-minimal | missing | — | — | — | — | — |
| b03-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 2 4 1 3 5 6 2<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 1 3 5 2 6 4 1<br>4 5 6 3 5 2 1 4 6 3<br>4 5 6 2 3 1 5 4 2 6 |
| b04-blind-minimal | ok | 0 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 4 1 3 6 5 2<br>4 5 6 3 1 5 2 4 6 3<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 2 5 1 3 6 4 1<br>4 5 6 3 1 4 2 6 5 1<br>4 5 6 1 3 5 2 6 4 3<br>4 5 6 3 5 2 1 4 6 2<br>4 5 6 2 3 1 5 4 6 1 |
| b05-blind-minimal | ok | 1 | False | 10 | — | 4 5 6 3 1 5 2 6 4 1<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 3 1 5 2 4 6 3<br>4 5 6 2 4 1 6 3 5 2<br>4 5 6 3 5 2 1 6 4 3<br>4 5 6 1 3 5 2 6 4 1<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 3 1 5 4 6 3 |
| b06-blind-minimal | missing | — | — | — | — | — |
| b07-blind-minimal | ok | 0 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 2 3 1 5 4 6 3<br>4 5 6 3 1 4 2 6 5 1<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 1 3 2 5 4 6 3<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 1 5 3 3 6 4<br>4 5 6 3 1 2 6 4 2 5<br>4 5 6 1 4 2 6 3 5 1<br>4 5 6 2 3 5 1 6 4 3 |
| b08-blind-minimal | missing | — | — | — | — | — |
| b09-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 4 1 3 5 6 2<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 1 3 5 2 6 4 1<br>4 5 6 3 5 2 1 6 4 3<br>4 5 6 2 3 1 5 4 6 2 |
| b10-blind-minimal | missing | — | — | — | — | — |
| b11-blind-minimal | missing | — | — | — | — | — |
| b12-blind-minimal | missing | — | — | — | — | — |
| b13-blind-minimal | missing | — | — | — | — | — |
| b14-blind-minimal | missing | — | — | — | — | — |
| b15-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 2 5 1 4 6 3<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 4 1 3 5 6 2<br>4 5 6 3 5 2 1 6 4 3<br>4 5 6 1 3 5 2 6 4 1<br>4 5 6 3 1 4 6 2 5 3<br>4 5 6 2 3 1 5 4 2 6 |
| b16-blind-minimal | missing | — | — | — | — | — |
| b17-blind-minimal | ok | 1 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 3 1 5 4 6 2<br>4 5 6 3 2 5 1 4 6 3<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 1 3 5 2 6 4 1<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 4 1 6 3 5 1 |
| b18-blind-minimal | missing | — | — | — | — | — |
| b19-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 1 4 2 5 6 2<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 2 5 1 4 6 3<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 4 1 3 5 6 2<br>4 5 6 3 1 4 2 6 5 1<br>4 5 6 1 3 5 2 6 4 3<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 3 1 5 4 6 3 |
| b20-blind-minimal | ok | 3 | False | 10 | — | 4 5 6 3 1 5 2 6 4 1<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 4 2 6 3 5<br>4 5 6 3 2 5 1 6 4 2<br>4 5 6 2 3 1 5 3 6 2<br>4 5 6 3 1 5 2 4 6 3<br>4 5 6 1 3 2 6 5 2 4<br>4 5 6 3 1 6 2 5 3 1<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 2 6 1 4 1 5 |
| b21-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 4 1 3 5 6 2<br>4 5 6 3 1 4 2 6 5 1<br>4 5 6 1 3 5 2 6 4 3<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 3 1 5 4 6 3 |
| b22-blind-minimal | missing | — | — | — | — | — |
| b23-blind-minimal | missing | — | — | — | — | — |
| b00-visible-max | missing | — | — | — | — | — |
| b01-visible-max | ok | 3 | True | 9 | 2 | 4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 6 2 5 1 4<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 2 1 6 3 3 5 1<br>4 5 6 3 1 4 6 2 2 5<br>4 5 6 2 6 3 1 4 2 5<br>4 5 6 1 3 6 2 4 1 5<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 2 6 4 3 1<br>4 5 6 2 6 1 4 3 5 2 |
| b02-visible-max | missing | — | — | — | — | — |
| b03-visible-max | truncated | — | — | — | — | — |
| b04-visible-max | missing | — | — | — | — | — |
| b05-visible-max | missing | — | — | — | — | — |
| b06-visible-max | missing | — | — | — | — | — |
| b07-visible-max | missing | — | — | — | — | — |
| b08-visible-max | missing | — | — | — | — | — |
| b09-visible-max | missing | — | — | — | — | — |
| b10-visible-max | truncated | — | — | — | — | — |
| b11-visible-max | ok | 6 | True | 8 | 3 | 4 5 6 2 6 1 3 5 1 4<br>4 5 6 3 1 6 2 5 1 4<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 2 1 3 6 4 2 5<br>4 5 6 2 6 1 3 5 1 4<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 6 3 1 5 2 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 6 1 3 5 1 4<br>4 5 6 2 3 1 6 4 2 5 |
| b12-visible-max | ok | 9 | True | 7 | 4 | 4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 6 2 5 4 2<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 2 1 6 3 5 2 4<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 2 3 1 6 5 2 4<br>4 5 6 3 1 6 2 5 3 4<br>4 5 6 2 6 3 1 5 4 2<br>4 5 6 2 6 1 3 5 2 4 |
| b13-visible-max | missing | — | — | — | — | — |
| b14-visible-max | missing | — | — | — | — | — |
| b15-visible-max | missing | — | — | — | — | — |
| b16-visible-max | truncated | — | — | — | — | — |
| b17-visible-max | missing | — | — | — | — | — |
| b18-visible-max | ok | 5 | True | 9 | 2 | 4 5 6 2 6 1 3 5 1 4<br>4 5 6 3 1 6 2 4 1 5<br>4 5 6 2 6 1 3 5 1 4<br>4 5 6 2 1 6 3 5 2 4<br>4 5 6 3 1 2 6 4 2 5<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 4 2 6 1 5<br>4 5 6 2 6 1 3 4 1 5<br>4 5 6 1 3 6 2 5 2 4<br>4 5 6 2 3 1 6 4 2 5 |
| b19-visible-max | missing | — | — | — | — | — |
| b20-visible-max | truncated | — | — | — | — | — |
| b21-visible-max | missing | — | — | — | — | — |
| b22-visible-max | missing | — | — | — | — | — |
| b23-visible-max | ok | 6 | True | 9 | 2 | 4 5 6 3 1 6 2 5 3 4<br>4 5 6 3 1 6 2 5 3 4<br>4 5 6 2 6 1 3 5 4 2<br>4 5 6 3 1 6 2 4 3 5<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 2 6 1 4 3 5<br>4 5 6 2 1 6 3 5 2 4<br>4 5 6 3 1 6 2 5 4 1<br>4 5 6 2 6 3 1 5 4 2 |
| b00-visible-minimal | missing | — | — | — | — | — |
| b01-visible-minimal | ok | 2 | True | 9 | 2 | 4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 3 1 5 4 2 6<br>4 5 6 3 1 2 5 4 6 2<br>4 5 6 2 1 3 5 2 6 4<br>4 5 6 3 2 1 6 4 5 2<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 1 3 2 6 4 2 5<br>4 5 6 3 1 4 2 6 5 1<br>4 5 6 2 4 1 3 6 3 5 |
| b02-visible-minimal | ok | 3 | True | 10 | 1 | 4 5 6 3 1 6 2 5 1 4<br>4 5 6 3 1 6 2 5 3 4<br>4 5 6 2 6 3 1 5 3 2<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 2 6 1 4 2 5<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 2 6 4 2 5<br>4 5 6 1 3 2 6 4 1 5<br>4 5 6 3 1 6 2 4 3 5<br>4 5 6 2 4 1 3 6 2 5 |
| b03-visible-minimal | ok | 2 | True | 9 | 2 | 4 5 6 2 6 1 3 5 1 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 5 2 6 4 1<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 1 3 2 6 4 2 5<br>4 5 6 2 1 3 5 6 4 3<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 6 1 3 5 1 4 |
| b04-visible-minimal | ok | 2 | True | 10 | 1 | 4 5 6 3 1 6 2 5 1 4<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 1 6 2 4 5 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 2 6 1 4 2 5<br>4 5 6 1 3 2 6 4 1 5<br>4 5 6 3 1 5 2 6 4 1<br>4 5 6 2 6 3 1 5 4 2<br>4 5 6 3 1 2 5 4 6 2 |
| b05-visible-minimal | missing | — | — | — | — | — |
| b06-visible-minimal | ok | 2 | True | 10 | 1 | 4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 5 2 6 4 3<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 2 6 1 4 3 5<br>4 5 6 2 1 3 6 2 5 1<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 5 1 3 6 2 4<br>4 5 6 1 3 2 6 4 1 5<br>4 5 6 3 1 6 2 5 4 2<br>4 5 6 2 4 1 3 6 5 2 |
| b07-visible-minimal | missing | — | — | — | — | — |
| b08-visible-minimal | ok | 2 | True | 10 | 1 | 4 5 6 2 6 1 3 5 3 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 2 6 1 4 3 5<br>4 5 6 2 1 3 6 4 2 5<br>4 5 6 3 1 5 2 6 4 1<br>4 5 6 2 4 1 3 6 2 5<br>4 5 6 1 3 2 5 4 6 2<br>4 5 6 3 1 4 2 5 2 6<br>4 5 6 2 5 1 3 6 3 4 |
| b09-visible-minimal | missing | — | — | — | — | — |
| b10-visible-minimal | missing | — | — | — | — | — |
| b11-visible-minimal | missing | — | — | — | — | — |
| b12-visible-minimal | missing | — | — | — | — | — |
| b13-visible-minimal | missing | — | — | — | — | — |
| b14-visible-minimal | ok | 2 | True | 10 | 1 | 4 5 6 3 1 6 2 5 1 4<br>4 5 6 3 1 5 2 6 4 2<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 6 1 3 5 3 4<br>4 5 6 3 1 6 2 4 5 1<br>4 5 6 1 3 2 6 4 2 5<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 5 1 3 6 4 3 |
| b15-visible-minimal | missing | — | — | — | — | — |
| b16-visible-minimal | ok | 4 | True | 10 | 1 | 4 5 6 3 1 6 2 5 1 4<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 1 6 2 5 3 4<br>4 5 6 2 1 3 5 6 4 2<br>4 5 6 3 2 6 1 5 4 2<br>4 5 6 3 1 5 2 6 4 1<br>4 5 6 2 4 1 3 6 5 2<br>4 5 6 1 3 2 6 4 5 3<br>4 5 6 3 6 1 2 5 4 3 |
| b17-visible-minimal | ok | 3 | True | 9 | 2 | 4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 5 2 4 6 3<br>4 5 6 2 3 1 5 4 6 2<br>4 5 6 3 2 6 1 4 3 5<br>4 5 6 2 6 3 1 5 4 2<br>4 5 6 1 3 2 6 4 2 5<br>4 5 6 3 1 4 2 6 3 5<br>4 5 6 2 5 1 3 6 2 4 |
| b18-visible-minimal | missing | — | — | — | — | — |
| b19-visible-minimal | missing | — | — | — | — | — |
| b20-visible-minimal | missing | — | — | — | — | — |
| b21-visible-minimal | missing | — | — | — | — | — |
| b22-visible-minimal | ok | 2 | True | 10 | 1 | 4 5 6 3 1 6 2 5 2 4<br>4 5 6 3 1 5 2 6 4 2<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 1 3 6 4 3 5<br>4 5 6 3 1 6 2 4 5 1<br>4 5 6 1 3 2 6 4 2 5<br>4 5 6 3 6 1 2 5 4 2<br>4 5 6 2 5 1 3 6 3 4 |
| b23-visible-minimal | ok | 3 | True | 10 | 1 | 4 5 6 3 1 6 2 5 3 4<br>4 5 6 2 3 1 5 6 2 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 6 2 4 5 1<br>4 5 6 1 3 2 6 4 5 3<br>4 5 6 3 1 5 2 6 4 1<br>4 5 6 2 6 3 1 5 4 2<br>4 5 6 3 1 2 6 5 3 4 |

## Invalid and missing

Invalid: {'n': 8, 'codes': {'truncated': 8}, 'ids': ['b20-visible-max', 'b16-visible-max', 'b12-blind-max', 'b03-blind-max', 'b10-visible-max', 'b20-blind-max', 'b03-visible-max', 'b14-blind-max']}. Missing IDs: ['b06-visible-max', 'b06-blind-minimal', 'b00-visible-minimal', 'b22-visible-max', 'b08-visible-max', 'b02-blind-minimal', 'b07-blind-max', 'b08-blind-minimal', 'b16-blind-max', 'b15-visible-max', 'b13-blind-minimal', 'b13-visible-minimal', 'b08-blind-max', 'b09-visible-max', 'b23-blind-max', 'b00-visible-max', 'b19-visible-minimal', 'b12-visible-minimal', 'b10-visible-minimal', 'b12-blind-minimal', 'b13-visible-max', 'b18-blind-minimal', 'b19-visible-max', 'b07-visible-max', 'b11-visible-minimal', 'b02-visible-max', 'b05-visible-minimal', 'b09-blind-max', 'b04-visible-max', 'b15-visible-minimal', 'b09-visible-minimal', 'b10-blind-minimal', 'b13-blind-max', 'b14-blind-minimal', 'b11-blind-max', 'b22-blind-minimal', 'b07-visible-minimal', 'b21-visible-minimal', 'b14-visible-max', 'b19-blind-max', 'b21-visible-max', 'b05-blind-max', 'b00-blind-max', 'b11-blind-minimal', 'b17-visible-max', 'b20-visible-minimal', 'b23-blind-minimal', 'b10-blind-max', 'b05-visible-max', 'b18-visible-minimal', 'b16-blind-minimal'].

Collection window: {'first': '2026-12-22T06:51:08.643626+00:00', 'last': '2026-12-22T07:17:32.163288+00:00'}.

## Cost

{'total_committed': 5.08928, 'provisional': 0.0, 'by_effort': {'minimal': 0.28604, 'max': 4.80324}}

## Checks

- PASS: schedule SHA-256 equals the frozen digest (15df801cadd9d9f6d46b9b860de60a3d6200aabd15b96c0628e7e619028ad326)
- PASS: 96 unique job IDs
- PASS: Stage 0 archive and schedule checks pass
- PASS: calls followed the frozen order
- PASS: each call ID completed at most once
- PASS: every request body was its job's body exactly
- PASS: requested effort delivered in every body (minimal / max as scheduled)
- PASS: max_tokens 8192 on every call; no system message
- PASS: returned route is the pinned one
- PASS: billing at or below list price; no anomaly
- PASS: no failed calls (0)
- FAIL: all 96 scheduled IDs accounted for (45)
- PASS: total committed within $24 (5.089280)
- PASS: parses reproduce from the raw replies
