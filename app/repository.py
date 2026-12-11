"""Data access layer.

Routes ask the repository for data and never touch the data source directly.
Projects and services still come from the in-memory sample data, enquiries are
saved in SQLite (Milestone 3), and an uploaded dataset is held here so the
routes and templates do not need to know where data comes from.
"""
from .database import EnquiryStore
from .models import Enquiry
from .sample_data import SAMPLE_PROJECTS, SAMPLE_SERVICES


class ContentRepository:
    def __init__(self, db_path, projects=None, services=None):
        self._projects = list(projects if projects is not None else SAMPLE_PROJECTS)
        self._services = list(services if services is not None else SAMPLE_SERVICES)
        self._enquiries = EnquiryStore(db_path)
        self.dataset = None  # DatasetProfile of the most recently uploaded file

    # ----- projects -----
    def all_projects(self):
        return list(self._projects)

    def find_project(self, slug):
        return next((p for p in self._projects if p.slug == slug), None)

    def search_projects(self, keyword="", category=""):
        """Filter projects by a keyword (title/suburb/summary) and category."""
        keyword = keyword.strip().lower()
        results = []
        for p in self._projects:
            text = f"{p.title} {p.suburb} {p.summary}".lower()
            if keyword and keyword not in text:
                continue
            if category and p.category != category:
                continue
            results.append(p)
        return results

    def project_categories(self):
        return sorted({p.category for p in self._projects})

    # ----- services -----
    def all_services(self):
        return list(self._services)

    def find_service(self, slug):
        return next((s for s in self._services if s.slug == slug), None)

    # ----- enquiries (SQLite) -----
    def add_enquiry(self, enquiry: Enquiry) -> Enquiry:
        return self._enquiries.add(enquiry)

    def recent_enquiries(self, limit=10):
        return self._enquiries.recent(limit)

    def enquiry_count(self):
        return self._enquiries.count()
