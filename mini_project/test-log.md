# Test Log

The ten cases were run through the sample catalogue; outcomes are recorded below.

| Test # | Input | Expected Result | Actual Result (Pass/Fail) | Notes |
|---:|---|---|---|---|
| 1 | Beginner computer science book available now | Beginner Computer Science titles with copies_available > 0 | Pass | 4 results; all have positive copy counts and catalogue-only descriptions |
| 2 | Advanced mathematics book | Advanced Mathematics titles | Pass after prompt re-test | Initially over-filtered availability; re-test returned availability any |
| 3 | Introductory biology book in stock | Beginner Biology titles with copies_available > 0 | Pass | 3 results; all have positive copy counts |
| 4 | A psychology book, any level | Psychology titles across levels | Pass | 10 results; no level or availability restriction |
| 5 | History book available now | History titles with copies_available > 0 | Pass | 13 results; all have positive copy counts |
| 6 | Beginner databse book | Never invent results; interpret the typo if possible or allow filter edits | Pass after prompt re-test | Initially subject was null; re-test mapped typo to Computer Science |
| 7 | A book titled The Moon Database Atlas that does not exist | No matching catalogue row; show related subject suggestions or broader-search guidance | Pass | 0 rows; no invented book returned |
| 8 | Reserve-only computer science book | Computer Science rows with zero copies labelled Reserve only | Pass | 1 result; copies_available is 0 |
| 9 | Find me something good | Broad/editable filters and catalogue-only results | Pass | 100 catalogue rows; filters remained broad |
| 10 | Beginner literature book | Beginner Literature titles only | Pass after prompt re-test | Initially over-filtered availability; re-test returned availability any |

## One prompt improvement and re-test
Improvement: clarified that availability defaults to any unless the student explicitly asks for stock status, and that obvious subject typos should map to the closest catalogue subject. Re-tested the three initially failing cases: all three returned the expected filters. The change corrected the observed failures.
