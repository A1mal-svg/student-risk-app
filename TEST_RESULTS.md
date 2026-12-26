# Test results

Each case was typed into the real app.

| # | Case | Expected | App output |
|---|---|---|---|
| 1 | Strong student | Low | **Low risk**: score 9 out of 100 |
| 2 | Average student | Low | **Low risk**: score 29 out of 100 |
| 3 | Passed about half | Medium or High | **High risk**: score 63 out of 100 |
| 4 | Failed everything | High | **High risk**: score 96 out of 100 |
| 5 | Older, unpaid fees, few passes | High | **High risk**: score 99 out of 100 |
| 6 | Good grades but unpaid fees | Higher than case 1 | **High risk**: score 79 out of 100 |
| 7 | Impossible: passed 9 of 6 | Error message | Subjects passed cannot be more than subjects enrolled. |
| 8 | Impossible: grade with 0 passes | Error message | Average marks must be 0 when no subjects were passed, and above 0 otherwise. |
| 9 | CSV with 20 students | All 20 scored | Students: 20, High risk: 4, Medium risk: 2, Low risk: 14 |
