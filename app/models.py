"""Domain classes for the Greaves Landscaping website.

ContentPage is the shared base class. Project and Service inherit from it and
add their own fields. Enquiry represents one Contact Form submission.
"""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ContentPage:
    """Fields every content page shares (title, URL slug and a summary)."""
    title: str
    slug: str
    summary: str
    is_sample: bool = True  # placeholder records are clearly flagged

    def get_display_summary(self) -> str:
        """Short text used on listing cards. Subclasses add their own detail."""
        return self.summary


@dataclass
class Project(ContentPage):
    suburb: str = ""
    category: str = ""          # e.g. "Design & Construct"
    year: int = 0
    features: list = field(default_factory=list)
    photos: list = field(default_factory=list)   # file names in static/img/projects/<slug>/

    @property
    def cover_photo(self):
        return self.photos[0] if self.photos else None

    def get_display_summary(self) -> str:  # polymorphism
        return f"{self.suburb} ({self.year}): {self.summary}"


@dataclass
class Service(ContentPage):
    inclusions: list = field(default_factory=list)
    process_steps: list = field(default_factory=list)
    typical_timeframe: str = ""

    def get_display_summary(self) -> str:  # polymorphism
        return f"{self.summary} Typical timeframe: {self.typical_timeframe}."


@dataclass
class Enquiry:
    """One Contact Form submission (kept in memory for this milestone)."""
    name: str
    email: str
    phone: str
    suburb: str
    service: str
    message: str
    created: datetime = field(default_factory=datetime.now)
    status: str = "New"

    def mark_as_contacted(self) -> None:
        self.status = "Contacted"

    def to_row(self) -> dict:
        """Flat dictionary used by the generic data table."""
        return {
            "Received": self.created.strftime("%d %b %Y %H:%M"),
            "Name": self.name,
            "Suburb": self.suburb,
            "Service": self.service,
            "Status": self.status,
        }
