Reflection:

============================================================
FINAL RESULTS
============================================================
+---------------------+---------+------------+--------+-------+--------+----------+-----------+---------+
| Variant             | Score   | Accuracy   | Easy   | Med   | Hard   |   In Tok |   Out Tok | Cost    |
+=====================+=========+============+========+=======+========+==========+===========+=========+
| v1 Baseline         | 1/10    | 10%        | 0/3    | 0/4   | 1/3    |      887 |       500 | $0.0102 |
+---------------------+---------+------------+--------+-------+--------+----------+-----------+---------+
| v2 Zero-Shot CoT    | 8/10    | 80%        | 3/3    | 3/4   | 2/3    |     1167 |      4708 | $0.0741 |
+---------------------+---------+------------+--------+-------+--------+----------+-----------+---------+
| v3 Few-Shot CoT     | 8/10    | 80%        | 3/3    | 3/4   | 2/3    |     4377 |      3455 | $0.0650 |
+---------------------+---------+------------+--------+-------+--------+----------+-----------+---------+
| v4 Self-Consistency | 8/10    | 80%        | 3/3    | 3/4   | 2/3    |    17635 |     19237 | $0.3415 |
+---------------------+---------+------------+--------+-------+--------+----------+-----------+---------+
| v5 Self-Critique    | 6/10    | 60%        | 3/3    | 2/4   | 1/3    |    11338 |      9381 | $0.1747 |
+---------------------+---------+------------+--------+-------+--------+----------+-----------+---------+

All files for Reference:

(venv) lindz@lindz-Lenovo-YOGA-720-15IKB:~/agentic-ai-course/week02-reasoning$ python benchmark.py

============================================================
Running v1 Baseline...
============================================================
P01 (easy): got 16, expected 4 FAIL
P02 (easy): got 12, expected 55 FAIL
P03 (easy): got 30, expected 12 FAIL
P04 (medium): got 20, expected 22 FAIL
P05 (medium): got 9, expected 12 FAIL
P06 (medium): got 2, expected 5 FAIL
P07 (medium): got 3, expected 36 FAIL
P08 (hard): got 3, expected 18 FAIL
P09 (hard): got None, expected 6 FAIL
P10 (hard): got 1, expected 1 OK

============================================================
Running v2 Zero-Shot CoT...
============================================================
 P01 (easy): got 4, expected 4 OK
 P02 (easy): got 55, expected 55 OK
 P03 (easy): got 12, expected 12 OK
 P04 (medium): got 22, expected 22 OK
 P05 (medium): got 11, expected 12 FAIL
 P06 (medium): got 5, expected 5 OK
 P07 (medium): got 36, expected 36 OK
 P08 (hard): got 28, expected 18 FAIL
 P09 (hard): got 6, expected 6 OK
 P10 (hard): got 1, expected 1 OK

============================================================
Running v3 Few-Shot CoT...
============================================================
P01 (easy): got 4, expected 4 OK
P02 (easy): got 55, expected 55 OK
P03 (easy): got 12, expected 12 OK
P04 (medium): got 22, expected 22 OK
P05 (medium): got 11, expected 12 FAIL
P06 (medium): got 5, expected 5 OK
P07 (medium): got 36, expected 36 OK
P08 (hard): got 28, expected 18 FAIL
P09 (hard): got 6, expected 6 OK
P10 (hard): got 1, expected 1 OK

============================================================
Running v4 Self-Consistency...
============================================================
 P01 (easy): got 4 (votes=[4, 4, 4, 4, 4], conf=5/5) expected 4 OK
 P02 (easy): got 55 (votes=[55, 55, 55, 55, 55], conf=5/5) expected 55 OK
 P03 (easy): got 12 (votes=[12, 12, 12, 12, 12], conf=5/5) expected 12 OK
 P04 (medium): got 22 (votes=[22, 22, 22, 22, 22], conf=5/5) expected 22 OK
 P05 (medium): got 11 (votes=[11, 11, 11, 11, 11], conf=5/5) expected 12 FAIL
 P06 (medium): got 5 (votes=[5, 5, 5, 5, 5], conf=5/5) expected 5 OK
 P07 (medium): got 36 (votes=[36, 36, 36, 36, 36], conf=5/5) expected 36 OK
 P08 (hard): got 28 (votes=[28, 28, 27, 27, 28], conf=3/5) expected 18 FAIL
 P09 (hard): got 6 (votes=[6, 6, 6, 6, 6], conf=5/5) expected 6 OK
 P10 (hard): got 1 (votes=[4, 1, 5, 5, 1], conf=2/5) expected 1 OK

============================================================
Running v5 Self-Critique...
============================================================
 P01 (easy): got 4 (iters=1, verdict=correct) expected 4 OK
 P02 (easy): got 55 (iters=1, verdict=correct) expected 55 OK
 P03 (easy): got 12 (iters=1, verdict=correct) expected 12 OK
 P04 (medium): got 2160 (iters=2, verdict=incorrect) expected 22 FAIL
 P05 (medium): got 11 (iters=1, verdict=correct) expected 12 FAIL
 P06 (medium): got 5 (iters=1, verdict=correct) expected 5 OK
 P07 (medium): got 36 (iters=1, verdict=correct) expected 36 OK
 P08 (hard): got 27 (iters=2, verdict=unknown) expected 18 FAIL
 P09 (hard): got 6 (iters=1, verdict=correct) expected 6 OK
 P10 (hard): got 5 (iters=2, verdict=incorrect) expected 1 FAIL
