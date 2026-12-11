# Functional Test Cases – Greaves Landscaping Final Project

Tested in a web browser at http://127.0.0.1:5000 with `python run.py`.
Automated versions of these tests are in `tests/` (results in `automated_test_results.txt`, 44 tests, all passing).

| # | Test / input | Expected result | Actual result | Pass/Fail |
|---|---|---|---|---|
| 1 | Launch with `python run.py`, open Home, click each menu link | Every page opens with the same menu | Home, Projects, Services, Contact, Student Data and Data Preview all open | Pass |
| 2 | Open Student Data | CSV loaded, cleaning report shown, table of records | 200 rows read, 0 removed, 200 used; table shows 25 rows per page (8 pages) | Pass |
| 3 | Search Student ID `S0012` | Only that student shown | 1 record: S0012, Data Science, overall 87.1, grade B | Pass |
| 4 | Program = Cybersecurity, score from 80, then click Reset | 9 matching students; Reset shows all 200 again | 9 of 200 shown; after Reset 200 shown and all filters cleared | Pass |
| 5 | Sort by Overall, Descending | Highest score first | S0193 (94.1) first, S0183 (44.1) last | Pass |
| 6 | Statistics for all records | Count, average, min/max, pass rate, grade counts | 200; 70.2; 44.1 / 94.1; 83.0%; A 8, B 31, C 53, D 74, F 34 | Pass |
| 7 | Charts | 3 charts with titles, axis labels and legends | Bar by program, scatter with trend line, grade bar chart shown | Pass |
| 8 | Click Download CSV after test 4 filter | CSV file with the 9 filtered records, sorted | `student_records_filtered_...csv`, header + 9 rows, S0194 first | Pass |
| 9 | Search Student ID `S00#1` | Error message, page still works | "S00#1 is not a valid Student ID" shown, all records still listed | Pass |
| 10 | Data Science + grade A + max score 60 | No-results message | "No students match these filters" with a Reset link | Pass |
| 11 | Score from 90 to 50 | Error message, range ignored | "Minimum score (90) cannot be higher than maximum score (50)" | Pass |
| 12 | Rename the dataset file and open Student Data | Clear error, rest of site works | "The student dataset file could not be found"; Home still opens | Pass |

## Fixes made during testing

- Chart legend covered a bar label → moved the legend to the top right.
- Text in a number column made pandas read the whole column as text → used `pd.to_numeric(errors="coerce")` so bad values become missing and are removed.
- Project photo gallery pushed the third photo below the grid → set fixed row heights.
- Download button read "1 records" → changed to "1 record".
- The search box matched program names as well as IDs, which made the "Search by Student ID" requirement unclear → search now matches Student ID only and rejects symbols.
