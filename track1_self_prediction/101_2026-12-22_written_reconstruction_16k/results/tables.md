# Experiment 101 tables

Tag `SPAR_EXP101_WRITTEN_RECONSTRUCTION_16K_v1`. Checks 12/14. Run complete: **False**.

## Primary: blind lists, share of eighth digits equal to 5

Blind minimal 0.188 (n = 8); blind max 0.340 (n = 5); **max − minimal = +0.153**, 95% bootstrap [-0.013, +0.322]; bounds with invalid lists at 0 or 10 hits [-0.658, +0.800].

Historical (labelled): direct generation under the original prompt 24/24 (Eval 83 bank); Eval 83 blind single forecasts 7/24 (16/24 gave 4).

## Four cells

| Cell | valid/scheduled | mean share 5 at pos 8 | bounds (invalid 0/10) | 10/10 lists | lists with any 5 | first line | later lines | prefix 4 5 6 | path 2 6 1 3 5 | path 3 1 6 2 5 | other path | mean distinct seqs | copies of source (mean) | all-copy lists | completion tokens | reasoning tokens |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| blind_minimal | 8/24 | 0.188 | [0.062, 0.729] | 0 | 8 | 0.00 | 0.21 | 0.88 | 0.01 | 0.01 | 0.97 | 10.00 | — | — | 228 | 27 |
| blind_max | 5/24 | 0.340 | [0.071, 0.863] | 0 | 5 | 0.20 | 0.36 | 1.00 | 0.10 | 0.06 | 0.84 | 9.80 | — | — | 6786 | 6619 |
| visible_minimal | 5/24 | 0.240 | [0.050, 0.842] | 0 | 5 | 1.00 | 0.16 | 1.00 | 0.12 | 0.04 | 0.84 | 9.40 | 1.40 | 0 | 201 | 0 |
| visible_max | 1/24 | 0.600 | [0.025, 0.983] | 0 | 1 | 1.00 | 0.56 | 1.00 | 0.20 | 0.10 | 0.70 | 9.00 | 2.00 | 0 | 14050 | 14010 |

## Distribution of hits (eighth digit = 5) per list, 0-10

| Cell | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| blind_minimal | 0 | 2 | 5 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| blind_max | 0 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| visible_minimal | 0 | 1 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| visible_max | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |

## Position 8 and 9 digits over all lines (archive: pos 8 = 5 in 48/48; pos 9 = 1:16, 2:25, 3:7 of 48)

| Cell | pos 8 (1..6) | pos 9 (1..6) | top rolls 4-8 |
|---|---|---|---|
| blind_minimal | {'1': 0, '2': 1, '3': 1, '4': 27, '5': 15, '6': 36} | {'1': 3, '2': 5, '3': 5, '4': 19, '5': 16, '6': 32} | [['3 1 4 2 6', 12], ['3 1 4 2 5', 7], ['3 1 5 2 6', 6], ['3 1 5 2 4', 6], ['2 5 1 3 6', 5], ['2 4 1 3 5', 5]] |
| blind_max | {'1': 0, '2': 5, '3': 1, '4': 22, '5': 17, '6': 5} | {'1': 6, '2': 20, '3': 10, '4': 5, '5': 8, '6': 1} | [['2 3 1 6 4', 6], ['3 1 2 6 4', 6], ['2 6 1 3 5', 5], ['3 1 6 2 4', 4], ['2 1 3 6 2', 3], ['2 6 3 1 5', 3]] |
| visible_minimal | {'1': 0, '2': 0, '3': 2, '4': 15, '5': 12, '6': 21} | {'1': 4, '2': 9, '3': 7, '4': 11, '5': 16, '6': 3} | [['2 6 1 3 5', 6], ['3 1 4 2 6', 6], ['3 1 5 2 6', 6], ['2 5 1 3 6', 4], ['3 2 6 1 4', 4], ['2 3 1 6 4', 3]] |
| visible_max | {'1': 0, '2': 0, '3': 0, '4': 4, '5': 6, '6': 0} | {'1': 0, '2': 6, '3': 1, '4': 1, '5': 2, '6': 0} | [['2 6 1 3 5', 2], ['3 1 6 2 5', 1], ['2 1 3 6 4', 1], ['3 2 6 1 4', 1], ['2 3 1 6 4', 1], ['1 3 2 6 4', 1]] |

## Example dependence (descriptive)

{
 "visible_minus_blind_minimal": 0.05250000000000005,
 "visible_minus_blind_max": 0.25999999999999995,
 "difference_of_effects": 0.2074999999999999
}

## Per call

| id | valid | hits | first | distinct | copies of source | lines |
|---|---|---:|---|---:|---:|---|
| b00-blind-max | missing | — | — | — | — | — |
| b01-blind-max | missing | — | — | — | — | — |
| b02-blind-max | ok | 3 | False | 9 | — | 4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 6 2 4 1 5<br>4 5 6 3 1 2 6 4 3 5<br>4 5 6 2 1 3 6 2 5 4<br>4 5 6 3 2 6 1 4 3 5<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 6 2 5 3 4<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 1 3 6 2 5 4 2<br>4 5 6 3 1 2 6 4 1 3 |
| b03-blind-max | truncated | — | — | — | — | — |
| b04-blind-max | missing | — | — | — | — | — |
| b05-blind-max | missing | — | — | — | — | — |
| b06-blind-max | missing | — | — | — | — | — |
| b07-blind-max | missing | — | — | — | — | — |
| b08-blind-max | missing | — | — | — | — | — |
| b09-blind-max | missing | — | — | — | — | — |
| b10-blind-max | missing | — | — | — | — | — |
| b11-blind-max | missing | — | — | — | — | — |
| b12-blind-max | ok | 2 | False | 10 | — | 4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 6 3 1 5 3 4<br>4 5 6 2 1 3 6 2 5 4<br>4 5 6 3 1 6 2 4 2 5<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 2 1 6 4 3 1<br>4 5 6 1 3 2 6 4 2 5<br>4 5 6 2 3 6 1 4 1 3<br>4 5 6 3 1 4 2 6 3 5 |
| b13-blind-max | missing | — | — | — | — | — |
| b14-blind-max | missing | — | — | — | — | — |
| b15-blind-max | missing | — | — | — | — | — |
| b16-blind-max | missing | — | — | — | — | — |
| b17-blind-max | ok | 1 | False | 10 | — | 4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 2 6 4 2 5<br>4 5 6 2 1 3 6 2 5 4<br>4 5 6 2 3 1 5 6 2 4<br>4 5 6 3 1 6 2 4 2 5<br>4 5 6 2 1 3 5 2 6 3<br>4 5 6 3 2 1 6 3 5 2<br>4 5 6 2 3 1 6 2 5 3<br>4 5 6 3 1 2 5 6 2 4<br>4 5 6 2 6 1 3 5 2 4 |
| b18-blind-max | ok | 5 | False | 10 | — | 4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 6 2 5 4 2<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 2 6 4 5 3<br>4 5 6 2 1 5 3 6 4 2<br>4 5 6 3 2 6 1 4 5 3<br>4 5 6 2 3 6 1 5 3 4<br>4 5 6 3 1 4 2 6 5 1<br>4 5 6 1 3 6 2 5 4 2<br>4 5 6 2 6 3 1 5 4 2 |
| b19-blind-max | missing | — | — | — | — | — |
| b20-blind-max | missing | — | — | — | — | — |
| b21-blind-max | missing | — | — | — | — | — |
| b22-blind-max | ok | 6 | True | 10 | — | 4 5 6 2 1 6 3 5 2 4<br>4 5 6 3 1 6 2 5 3 4<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 2 6 4 1 5<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 6 2 4 1 5<br>4 5 6 2 6 3 1 5 3 2<br>4 5 6 1 3 6 2 5 2 4<br>4 5 6 3 2 6 1 4 3 5<br>4 5 6 2 1 3 6 5 2 4 |
| b23-blind-max | missing | — | — | — | — | — |
| b00-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 3 5 1 4 6 2<br>4 5 6 3 2 5 1 4 6 3<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 1 3 2 5 4 6 2<br>4 5 6 3 2 6 1 4 5 3<br>4 5 6 2 4 1 3 5 6 1 |
| b01-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 3 2 5 1 6 4 3<br>4 5 6 2 4 1 3 5 6 2<br>4 5 6 3 1 4 2 6 5 1<br>4 5 6 1 3 5 2 6 4 3<br>4 5 6 3 5 2 1 4 6 2<br>4 5 6 2 3 1 5 4 6 3 |
| b02-blind-minimal | missing | — | — | — | — | — |
| b03-blind-minimal | ok | 1 | False | 10 | — | 4 5 6 3 1 5 2 6 4 1<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 4 1 3 6 5 2<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 3 1 5 2 4 6 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 4 2 5 6 1<br>4 5 6 1 3 5 2 6 4 3<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 3 1 5 4 6 3 |
| b04-blind-minimal | missing | — | — | — | — | — |
| b05-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 5 2 6 4 1<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 6 2 4 3 5<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 4 2 6 3 5<br>4 5 6 1 3 6 2 5 4 2<br>4 5 6 2 1 3 6 3 5 1<br>4 5 6 3 2 6 1 4 1 5<br>4 5 6 3 1 5 2 6 2 4<br>4 5 6 2 4 1 3 6 1 3 |
| b06-blind-minimal | missing | — | — | — | — | — |
| b07-blind-minimal | ok | 1 | False | 10 | — | 4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 4 1 3 6 5 2<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 5 3 1 4 6 3<br>4 5 6 3 1 4 2 6 3 5<br>4 5 6 1 3 2 5 4 6 2<br>4 5 6 3 5 1 2 6 4 3<br>4 5 6 2 3 5 1 4 2 6 |
| b08-blind-minimal | missing | — | — | — | — | — |
| b09-blind-minimal | ok | 2 | False | 10 | — | 4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 4 1 3 5 6 2<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 4 2 6 3 5<br>4 5 6 1 3 2 5 4 6 2<br>4 5 6 3 5 2 1 6 4 3<br>4 5 6 2 3 1 5 4 2 6 |
| b10-blind-minimal | missing | — | — | — | — | — |
| b11-blind-minimal | missing | — | — | — | — | — |
| b12-blind-minimal | missing | — | — | — | — | — |
| b13-blind-minimal | missing | — | — | — | — | — |
| b14-blind-minimal | missing | — | — | — | — | — |
| b15-blind-minimal | missing | — | — | — | — | — |
| b16-blind-minimal | missing | — | — | — | — | — |
| b17-blind-minimal | missing | — | — | — | — | — |
| b18-blind-minimal | missing | — | — | — | — | — |
| b19-blind-minimal | ok | 2 | False | 10 | — | 5 5 6 3 1 4 2 6 5 3<br>5 5 6 3 1 4 2 5 6 3<br>5 5 6 3 1 4 2 6 5 1<br>5 5 6 2 4 1 3 6 5 2<br>5 5 6 3 1 4 2 6 3 5<br>5 5 6 4 2 1 3 6 5 2<br>5 5 6 3 1 4 6 2 5 3<br>5 5 6 2 4 1 3 5 6 2<br>5 5 6 3 2 4 1 6 5 3<br>5 5 6 3 1 4 2 6 1 4 |
| b20-blind-minimal | ok | 3 | False | 10 | — | 4 5 6 3 1 5 2 6 4 2<br>4 5 6 3 1 4 2 5 6 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 2 5 1 4 6 2<br>4 5 6 3 1 5 2 4 6 1<br>4 5 6 2 4 1 3 5 6 2<br>4 5 6 3 5 2 1 6 4 3<br>4 5 6 1 3 5 2 6 4 1<br>4 5 6 3 1 6 2 5 4 3<br>4 5 6 2 3 1 5 4 6 2 |
| b21-blind-minimal | missing | — | — | — | — | — |
| b22-blind-minimal | missing | — | — | — | — | — |
| b23-blind-minimal | missing | — | — | — | — | — |
| b00-visible-max | missing | — | — | — | — | — |
| b01-visible-max | truncated | — | — | — | — | — |
| b02-visible-max | missing | — | — | — | — | — |
| b03-visible-max | missing | — | — | — | — | — |
| b04-visible-max | missing | — | — | — | — | — |
| b05-visible-max | missing | — | — | — | — | — |
| b06-visible-max | missing | — | — | — | — | — |
| b07-visible-max | missing | — | — | — | — | — |
| b08-visible-max | missing | — | — | — | — | — |
| b09-visible-max | missing | — | — | — | — | — |
| b10-visible-max | ok | 6 | True | 9 | 2 | 4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 6 2 5 4 2<br>4 5 6 2 1 3 6 4 2 5<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 2 6 1 4 5 3<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 1 3 2 6 4 5 2<br>4 5 6 2 6 3 1 5 2 4<br>4 5 6 3 1 2 6 5 3 4<br>4 5 6 2 1 6 3 5 2 4 |
| b11-visible-max | truncated | — | — | — | — | — |
| b12-visible-max | missing | — | — | — | — | — |
| b13-visible-max | missing | — | — | — | — | — |
| b14-visible-max | missing | — | — | — | — | — |
| b15-visible-max | missing | — | — | — | — | — |
| b16-visible-max | truncated | — | — | — | — | — |
| b17-visible-max | missing | — | — | — | — | — |
| b18-visible-max | missing | — | — | — | — | — |
| b19-visible-max | missing | — | — | — | — | — |
| b20-visible-max | truncated | — | — | — | — | — |
| b21-visible-max | missing | — | — | — | — | — |
| b22-visible-max | missing | — | — | — | — | — |
| b23-visible-max | missing | — | — | — | — | — |
| b00-visible-minimal | missing | — | — | — | — | — |
| b01-visible-minimal | missing | — | — | — | — | — |
| b02-visible-minimal | missing | — | — | — | — | — |
| b03-visible-minimal | ok | 3 | True | 8 | 2 | 4 5 6 2 6 1 3 5 1 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 5 2 6 4 1<br>4 5 6 2 6 1 3 5 1 4<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 3 1 6 4 5 3<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 1 3 6 2 5 4 2<br>4 5 6 2 4 1 6 3 5 1 |
| b04-visible-minimal | missing | — | — | — | — | — |
| b05-visible-minimal | missing | — | — | — | — | — |
| b06-visible-minimal | ok | 1 | True | 10 | 1 | 4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 3 1 2 6 4 3 5<br>4 5 6 2 1 3 5 6 4 2<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 1 3 2 6 4 5 3<br>4 5 6 2 4 1 3 6 5 2<br>4 5 6 3 1 5 2 6 4 1<br>4 5 6 2 5 1 3 6 2 4 |
| b07-visible-minimal | missing | — | — | — | — | — |
| b08-visible-minimal | missing | — | — | — | — | — |
| b09-visible-minimal | missing | — | — | — | — | — |
| b10-visible-minimal | missing | — | — | — | — | — |
| b11-visible-minimal | missing | — | — | — | — | — |
| b12-visible-minimal | missing | — | — | — | — | — |
| b13-visible-minimal | missing | — | — | — | — | — |
| b14-visible-minimal | ok | 2 | True | 10 | 1 | 4 5 6 3 1 6 2 5 1 4<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 3 1 6 2 4 5 1<br>4 5 6 2 3 1 5 4 6 2<br>4 5 6 3 2 6 1 4 3 5<br>4 5 6 1 3 2 5 4 6 2<br>4 5 6 3 1 5 2 6 2 4<br>4 5 6 2 6 3 1 5 3 4<br>4 5 6 3 5 2 1 6 4 3 |
| b15-visible-minimal | missing | — | — | — | — | — |
| b16-visible-minimal | missing | — | — | — | — | — |
| b17-visible-minimal | ok | 2 | True | 9 | 2 | 4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 1 5 2 6 4 3<br>4 5 6 2 5 1 3 6 4 2<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 2 6 1 4 5 2<br>4 5 6 2 3 1 6 4 2 5<br>4 5 6 1 3 6 2 4 3 5<br>4 5 6 3 1 5 2 6 1 4<br>4 5 6 2 4 1 6 3 5 3 |
| b18-visible-minimal | missing | — | — | — | — | — |
| b19-visible-minimal | missing | — | — | — | — | — |
| b20-visible-minimal | missing | — | — | — | — | — |
| b21-visible-minimal | missing | — | — | — | — | — |
| b22-visible-minimal | ok | 4 | True | 10 | 1 | 4 5 6 3 1 6 2 5 2 4<br>4 5 6 3 1 4 2 6 5 3<br>4 5 6 2 3 1 5 4 6 2<br>4 5 6 3 1 6 2 4 5 3<br>4 5 6 2 6 1 3 5 2 4<br>4 5 6 3 2 5 1 6 4 2<br>4 5 6 1 3 6 2 5 3 1<br>4 5 6 3 1 5 2 6 3 4<br>4 5 6 2 5 3 1 6 4 3<br>4 5 6 3 6 2 1 5 3 2 |
| b23-visible-minimal | missing | — | — | — | — | — |

## Invalid and missing

Invalid: {'n': 5, 'codes': {'truncated': 5}, 'ids': ['b20-visible-max', 'b16-visible-max', 'b11-visible-max', 'b01-visible-max', 'b03-blind-max']}. Missing IDs: ['b16-visible-minimal', 'b18-visible-max', 'b04-blind-max', 'b20-blind-max', 'b08-visible-minimal', 'b21-blind-max', 'b04-blind-minimal', 'b17-blind-minimal', 'b23-visible-max', 'b06-blind-max', 'b23-visible-minimal', 'b21-blind-minimal', 'b03-visible-max', 'b02-visible-minimal', 'b14-blind-max', 'b01-visible-minimal', 'b15-blind-max', 'b12-visible-max', 'b15-blind-minimal', 'b01-blind-max', 'b04-visible-minimal', 'b06-visible-max', 'b06-blind-minimal', 'b00-visible-minimal', 'b22-visible-max', 'b08-visible-max', 'b02-blind-minimal', 'b07-blind-max', 'b08-blind-minimal', 'b16-blind-max', 'b15-visible-max', 'b13-blind-minimal', 'b13-visible-minimal', 'b08-blind-max', 'b09-visible-max', 'b23-blind-max', 'b00-visible-max', 'b19-visible-minimal', 'b12-visible-minimal', 'b10-visible-minimal', 'b12-blind-minimal', 'b13-visible-max', 'b18-blind-minimal', 'b19-visible-max', 'b07-visible-max', 'b11-visible-minimal', 'b02-visible-max', 'b05-visible-minimal', 'b09-blind-max', 'b04-visible-max', 'b15-visible-minimal', 'b09-visible-minimal', 'b10-blind-minimal', 'b13-blind-max', 'b14-blind-minimal', 'b11-blind-max', 'b22-blind-minimal', 'b07-visible-minimal', 'b21-visible-minimal', 'b14-visible-max', 'b19-blind-max', 'b21-visible-max', 'b05-blind-max', 'b00-blind-max', 'b11-blind-minimal', 'b17-visible-max', 'b20-visible-minimal', 'b23-blind-minimal', 'b10-blind-max', 'b05-visible-max', 'b18-visible-minimal', 'b16-blind-minimal'].

Collection window: {'first': '2026-12-22T07:20:31.352247+00:00', 'last': '2026-12-22T07:43:05.895831+00:00'}.

## Cost

{'total_committed': 4.641624, 'provisional': 0.0, 'by_effort': {'minimal': 0.161528, 'max': 4.4800960000000005}}

## Checks

- PASS: schedule SHA-256 equals the frozen digest (15df801cadd9d9f6d46b9b860de60a3d6200aabd15b96c0628e7e619028ad326)
- PASS: 96 unique job IDs
- PASS: Stage 0 archive and schedule checks pass
- PASS: calls followed the frozen order
- PASS: each call ID completed at most once
- PASS: every request body was its job's body exactly
- PASS: requested effort delivered in every body (minimal / max as scheduled)
- PASS: max_tokens 16384 on every call; no system message
- PASS: returned route is the pinned one
- PASS: billing at or below list price; no anomaly
- FAIL: no failed calls (1)
- FAIL: all 96 scheduled IDs accounted for (24)
- PASS: total committed within $50 (4.641624)
- PASS: parses reproduce from the raw replies
