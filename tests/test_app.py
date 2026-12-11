"""Automated checks for the Greaves Landscaping prototype (Milestone 3).

Run from the project folder with:  python -m unittest discover tests -v
"""
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.database import EnquiryStore  # noqa: E402
from app.dataset import DatasetError, DatasetLoader, DatasetProfile  # noqa: E402
from app.models import Enquiry  # noqa: E402

SAMPLE_CSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "sample_files", "SAMPLE_garden_projects.csv")
from app.validation import EnquiryValidator  # noqa: E402

VALID = {
    "name": "Jordan Smith",
    "email": "jordan@example.com",
    "phone": "0412 345 678",
    "suburb": "Kew East",
    "service": "Design Services",
    "message": "We would like a new front garden with native plants.",
}


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app("config.TestConfig").test_client()

    def test_site_map_pages_load(self):
        pages = ["/", "/projects/", "/projects/safety-beach", "/projects/altona-north",
                 "/projects/kew-east", "/services/", "/services/design",
                 "/services/construction", "/contact/", "/contact/form", "/data/"]
        for url in pages:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_unknown_project_returns_404(self):
        self.assertEqual(self.client.get("/projects/nowhere").status_code, 404)

    def test_project_search_filters_results(self):
        html = self.client.get("/projects/?q=kew").get_data(as_text=True)
        self.assertIn("Showing 1 of 3 projects", html)

    def test_bad_category_shows_message(self):
        html = self.client.get("/projects/?category=Pools").get_data(as_text=True)
        self.assertIn("Unknown category", html)


class ContactFormTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app("config.TestConfig").test_client()

    def test_missing_name_is_rejected(self):
        resp = self.client.post("/contact/form", data={**VALID, "name": ""})
        self.assertEqual(resp.status_code, 400)
        self.assertIn("Please enter your name.", resp.get_data(as_text=True))

    def test_invalid_email_is_rejected(self):
        resp = self.client.post("/contact/form", data={**VALID, "email": "jordan@"})
        self.assertIn("Please enter a valid email address", resp.get_data(as_text=True))

    def test_short_message_is_rejected(self):
        resp = self.client.post("/contact/form", data={**VALID, "message": "Hi"})
        self.assertIn("at least 20 characters", resp.get_data(as_text=True))

    def test_entered_values_are_kept_after_error(self):
        resp = self.client.post("/contact/form", data={**VALID, "email": "bad"})
        self.assertIn('value="Jordan Smith"', resp.get_data(as_text=True))

    def test_valid_enquiry_redirects_and_is_listed(self):
        resp = self.client.post("/contact/form", data=VALID, follow_redirects=True)
        html = resp.get_data(as_text=True)
        self.assertIn("Your enquiry has been received", html)
        self.assertIn("Jordan Smith", self.client.get("/data/").get_data(as_text=True))


class DataUploadTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app("config.TestConfig").test_client()

    def upload(self, content, filename):
        return self.client.post("/data/", data={"dataset": (io.BytesIO(content), filename)},
                                content_type="multipart/form-data", follow_redirects=True)

    def test_csv_upload_builds_table_from_file_columns(self):
        with open(SAMPLE_CSV, "rb") as f:
            html = self.upload(f.read(), "SAMPLE_garden_projects.csv").get_data(as_text=True)
        self.assertIn("Loaded SAMPLE_garden_projects.csv: 6 rows, 6 columns.", html)
        self.assertIn("<th>Plants Installed</th>", html)
        self.assertIn("1 missing", html)

    def test_unsupported_file_type_is_rejected(self):
        html = self.upload(b"hello", "notes.txt").get_data(as_text=True)
        self.assertIn("Unsupported file type", html)

    def test_no_file_chosen_shows_message(self):
        html = self.client.post("/data/", data={}, follow_redirects=True).get_data(as_text=True)
        self.assertIn("Please choose a file to upload.", html)


class UnitTests(unittest.TestCase):
    def test_enquiries_are_kept_in_sqlite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "test.db")
            EnquiryStore(path).add(Enquiry(**VALID))
            reopened = EnquiryStore(path)  # simulates a server restart
            self.assertEqual(reopened.count(), 1)
            self.assertEqual(reopened.recent()[0].name, "Jordan Smith")

    def test_validator_accepts_valid_data(self):
        _, errors = EnquiryValidator(["Design Services"]).validate(VALID)
        self.assertEqual(errors, {})

    def test_profile_detects_columns_and_missing_values(self):
        rows = [{"a": 1, "b": "x"}, {"a": None, "c": "new"}]
        profile = DatasetProfile(rows)
        self.assertEqual(profile.columns, ["a", "b", "c"])
        summary = {c["name"]: c for c in profile.column_summary()}
        self.assertEqual(summary["a"]["type"], "number")
        self.assertEqual(summary["a"]["missing"], 1)

    def test_loader_rejects_missing_file(self):
        with self.assertRaises(DatasetError):
            DatasetLoader().check_file("does_not_exist.csv")


if __name__ == "__main__":
    unittest.main()
