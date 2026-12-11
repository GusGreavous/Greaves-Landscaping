"""Milestone 4 tests: student dataset loading, cleaning, operations, statistics,
charts and error handling.

Run from the project folder with:  python -m unittest discover tests -v
"""
import base64
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.analysis import (ChartBuilder, ChartError, StudentDataset, StudentQuery,  # noqa: E402
                          StudentQueryValidator, StudentStats)
from app.dataset import DatasetError  # noqa: E402
from config import Config, TestConfig  # noqa: E402

HEADER = ("Student_ID,Program,Academic_Year,Study_Hours_Per_Week,Attendance_Percent,"
          "Assignment_Score,Midterm_Score,Final_Exam_Score,Overall_Score,Grade\n")


def write_temp(text, suffix=".csv"):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False)
    f.write(text)
    f.close()
    return f.name


class DatasetLoadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = StudentDataset(Config.STUDENT_DATASET)

    def test_instructor_dataset_loads_all_records(self):
        self.assertEqual(len(self.data.df), 200)
        self.assertEqual(self.data.report.rows_kept, 200)
        self.assertEqual(list(self.data.df.columns)[0], "Student_ID")

    def test_column_types_are_numeric_where_expected(self):
        self.assertEqual(str(self.data.df["Overall_Score"].dtype), "float64")
        self.assertEqual(str(self.data.df["Academic_Year"].dtype), "int64")

    def test_cleaning_removes_duplicate_missing_and_invalid_rows(self):
        path = write_temp(HEADER +
                          "S1,Data Science,1,10,90,70,70,70,70.0,C\n"
                          "S1,Data Science,1,10,90,70,70,70,70.0,C\n"       # duplicate
                          "S2,Cybersecurity,2,,80,60,60,60,60.0,D\n"        # missing hours
                          "S3,Cybersecurity,2,12,140,60,60,60,60.0,D\n"     # attendance > 100
                          "S4,Computer Science,3,abc,80,60,60,60,60.0,D\n"  # text in number column
                          "S5,Computer Science,3,15,85,80,80,80,80.0,Z\n"   # unknown grade
                          " S6 ,Data Science,4,20,95,90,90,90,90.0,a\n")    # spaces, lower-case grade
        data = StudentDataset(path)
        r = data.report
        self.assertEqual((r.rows_read, r.duplicates_removed, r.missing_removed, r.invalid_removed),
                         (7, 1, 2, 2))
        self.assertEqual(sorted(data.df["Student_ID"]), ["S1", "S6"])
        self.assertEqual(data.df.loc[data.df["Student_ID"] == "S6", "Grade"].item(), "A")
        os.remove(path)

    def test_missing_file_raises_friendly_error(self):
        with self.assertRaises(DatasetError) as ctx:
            StudentDataset("no_such_file.csv")
        self.assertIn("could not be found", str(ctx.exception))

    def test_unsupported_format_is_rejected(self):
        path = write_temp("hello", suffix=".txt")
        with self.assertRaises(DatasetError) as ctx:
            StudentDataset(path)
        self.assertIn("Unsupported file type", str(ctx.exception))
        os.remove(path)

    def test_empty_dataset_is_rejected(self):
        path = write_temp(HEADER)
        with self.assertRaises(DatasetError):
            StudentDataset(path)
        os.remove(path)

    def test_missing_columns_are_reported(self):
        path = write_temp("Student_ID,Program\nS1,Data Science\n")
        with self.assertRaises(DatasetError) as ctx:
            StudentDataset(path)
        self.assertIn("missing required columns", str(ctx.exception))
        os.remove(path)


class OperationsAndStatsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = StudentDataset(Config.STUDENT_DATASET).df

    def test_combined_filter_program_and_score_range(self):
        result = StudentQuery(program="Cybersecurity", min_score=80, max_score=100).apply(self.df)
        self.assertEqual(len(result), 9)
        self.assertTrue((result["Overall_Score"] >= 80).all())

    def test_keyword_search_on_student_id(self):
        result = StudentQuery(keyword="s019").apply(self.df)
        self.assertEqual(len(result), 10)  # S0190 - S0199

    def test_sort_descending(self):
        result = StudentQuery(sort="Overall_Score", order="desc").apply(self.df)
        self.assertEqual(result.iloc[0]["Student_ID"], "S0193")  # 94.1, the highest score

    def test_overall_statistics(self):
        o = StudentStats(self.df).overall()
        self.assertEqual((o["mean"], o["min"], o["max"], o["pass_rate"]), (70.2, 44.1, 94.1, 83.0))

    def test_grade_distribution_adds_to_100_percent(self):
        dist = StudentStats(self.df).grade_distribution()
        self.assertEqual({d["grade"]: d["count"] for d in dist}, {"A": 8, "B": 31, "C": 53, "D": 74, "F": 34})
        self.assertAlmostEqual(sum(d["percent"] for d in dist), 100, places=0)

    def test_group_by_program(self):
        groups = {g["Program"]: g for g in StudentStats(self.df).by_program()}
        self.assertEqual(groups["Information Technology"]["overall"], 72.4)
        self.assertEqual(sum(g["students"] for g in groups.values()), 200)

    def test_chart_is_png_with_data(self):
        png = base64.b64decode(ChartBuilder(self.df).program_bar())
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_chart_of_empty_selection_raises_chart_error(self):
        with self.assertRaises(ChartError):
            ChartBuilder(self.df.iloc[0:0]).program_bar()


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.v = StudentQueryValidator(["Data Science"], [1, 2, 3, 4])

    def test_min_higher_than_max_is_rejected(self):
        q, errors = self.v.validate({"min_score": "90", "max_score": "50"})
        self.assertIn("range", errors)
        self.assertIsNone(q.min_score)

    def test_text_in_score_and_bad_year_are_rejected(self):
        _, errors = self.v.validate({"min_score": "abc", "year": "9", "grade": "Q"})
        self.assertEqual(set(errors), {"min_score", "year", "grade"})

    def test_unknown_sort_column_falls_back(self):
        q, _ = self.v.validate({"sort": "Password", "order": "sideways"})
        self.assertEqual((q.sort, q.order), ("Student_ID", "asc"))


class StudentPageTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app("config.TestConfig").test_client()

    def test_page_shows_summary_charts_and_table(self):
        html = self.client.get("/students/").get_data(as_text=True)
        self.assertIn("200 records used", html)
        self.assertEqual(html.count("<img src=\"data:image/png;base64"), 3)
        self.assertIn("S0001", html)

    def test_filter_through_gui(self):
        html = self.client.get("/students/?program=Cybersecurity&min_score=80").get_data(as_text=True)
        self.assertIn("filtered: 9 of 200 students", html)

    def test_no_results_message(self):
        html = self.client.get("/students/?q=zzz").get_data(as_text=True)
        self.assertIn("No students match these filters", html)

    def test_invalid_range_message(self):
        html = self.client.get("/students/?min_score=90&max_score=50").get_data(as_text=True)
        self.assertIn("cannot be higher than", html)

    def test_missing_dataset_file_does_not_crash(self):
        class MissingFileConfig(TestConfig):
            STUDENT_DATASET = "missing/Student_Performance_Dataset.csv"
        client = create_app(MissingFileConfig).test_client()
        resp = client.get("/students/")
        self.assertEqual(resp.status_code, 503)
        self.assertIn("could not be found", resp.get_data(as_text=True))
        self.assertEqual(client.get("/").status_code, 200)  # rest of the site still works

    def test_invalid_student_id_message(self):
        html = self.client.get("/students/?q=S00%231").get_data(as_text=True)
        self.assertIn("is not a valid Student ID", html)

    def test_export_filtered_csv(self):
        resp = self.client.get("/students/export.csv?program=Cybersecurity&min_score=80&sort=Overall_Score&order=desc")
        self.assertEqual(resp.mimetype, "text/csv")
        self.assertIn("attachment; filename=student_records_filtered_", resp.headers["Content-Disposition"])
        lines = resp.get_data(as_text=True).strip().splitlines()
        self.assertEqual(len(lines), 10)                 # header + 9 records
        self.assertTrue(lines[1].startswith("S0194,"))   # sorted highest first

    def test_export_all_records(self):
        lines = self.client.get("/students/export.csv").get_data(as_text=True).strip().splitlines()
        self.assertEqual(len(lines), 201)

    def test_reset_button_and_chart_download(self):
        html = self.client.get("/students/?grade=A").get_data(as_text=True)
        self.assertIn(">Reset</a>", html)
        self.assertEqual(html.count('download="'), 3)

    def test_project_pages_show_photos(self):
        html = self.client.get("/projects/safety-beach").get_data(as_text=True)
        self.assertEqual(html.count("img/projects/safety-beach/"), 10)  # 5 links + 5 images


if __name__ == "__main__":
    unittest.main()
