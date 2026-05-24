Results and Reflections:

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


 
REFLECTION:
## 10. Which technique produced the biggest accuracy improvement in your experiment? Did the results match the lecture’s claims about CoT?

Zero-Shot Chain-of-Thought prompting gave the largest accuracy boost in my experiment. The baseline version failed to get 10% accuracy as it is predicted answers directly without much of reasoning process. By step-by-step reasoning instructions added, accuracy increased to 80%.
So i think the results support the lecture’s claims about Chain-of-Thought prompting. I noticed that the model performs much better when asked to reason through intermediate calculations than when asked to output a final answer immediately.
---

## 11. Which technique provided the best value in terms of accuracy gained per dollar? Include your calculations.

Few-Shot CoT was the most cost effective in terms of accuracy per dollar. It achieved 80% accuracy with a total estimated cost of about $0.0650, which is lower than both Zero-Shot CoT and Self-Consistency while maintaining the same accuracy.

Approximate value comparison:
- v2 Zero-Shot CoT → 80% / $0.0741 ≈ 10.8 accuracy points per cent
- v3 Few-Shot CoT -> 80% / $0.0650 = ~12.3 accuracy points/ cent
-v4 Self-Consistency → 80% / $0.3415 ≈ 2.3 accuracy points / cent

## 12. Did self-critique perform better, worse, or about the same as few-shot CoT? Explain why you think that happened.

In my lab experiment, Self-Critique performs worse than Few-Shot CoT. Few-Shot CoT achieved 80% accuracy, and Self-Critique achieved 60%.

I think this happened because the critique stage might ahve added new reasoning mistakes rather taking the original answer. As an example, one medium question reduced to 22 after refinement produced an unrealistic 2160. In some cases the model seemed to overcorrect itself and become less stable in the second reasoning pass.
This demonstrated that more reasoning stages do not necessarily improve performance. Sometimes this additional critique step can confuse the model and add unnecessary complexity.

## 13. If you were building a production math-solving agent for paying customers, which approach would you choose and why?

If I was building a real math-solving agent for curomer payment, I would use Few-Shot CoT. It provided the best overall trade-off between accuracy, cost and execution time.
Few-Shot CoT achieved 80% accuracy and was relatively cheap compared to Self-Consistency. It also generated more consistent results than Self-Critique. From a production standpoint, lower cost and predictable behavior are very important, especially when we are dealing with many customer requests.
I think Few-Shot CoT is a useful trade-off between performance and efficiency in real-world applications.

## 14. Review the failures in v4, if there were any. Why were those problems still difficult even after using five reasoning paths?

The failures in v4 were mostly on the harder problems, in particular P08 and P10. The model produced five different reasoning paths, but the majority vote still selected the incorrect answers.
For example, P10 gave a few different answers, such as 5, 2, and 4, indicating that the model was uncertain about the reasoning process. The wrong answers were more frequent than the right one, so the majority voting system reinforced the wrong result.This showed that the success of Self-Consistency depends on some paths of reasoning being correct and consistent.