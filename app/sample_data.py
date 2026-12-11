"""SAMPLE / PLACEHOLDER records.

Project titles and descriptions are real Greaves Landscaping content. All other
fields (project type, year, features), the services and the dataset rows are
placeholders. They exist only so the pages, cards and
tables have something to display until real content and the
instructor-provided dataset are connected in Milestone 3.
"""
from .models import Project, Service

SAMPLE_PROJECTS = [
    Project(
        title="Safety Beach",
        slug="safety-beach",
        summary="A contemporary coastal garden conversion to accompany the building's renovation from an outdated family home to a beach bum's paradise.",
        suburb="Safety Beach", category="Design & Construct", year=2025,
        features=["Coastal native planting", "Merbau deck", "Sandstone stepping path", "Outdoor shower"],
        photos=[f"{i}.jpg" for i in range(1, 6)],
    ),
    Project(
        title="Altona North",
        slug="altona-north",
        summary="Carefully curated planting and design engulfs this cozy home in greenery whilst retaining all outdoor functionality.",
        suburb="Altona North", category="Construction", year=2024,
        features=["Synthetic lawn", "Raised corten garden beds", "Concrete paving", "Drip irrigation"],
        photos=[f"{i}.jpg" for i in range(1, 6)],
    ),
    Project(
        title="Kew East",
        slug="kew-east",
        summary="A plant driven design that helps resolve some awkward property details.",
        suburb="Kew East", category="Design", year=2025,
        features=["Bluestone paving", "Buxus hedging", "Low-voltage lighting", "Water feature"],
        photos=[f"{i}.jpg" for i in range(1, 4)],
    ),
]

SAMPLE_SERVICES = [
    Service(
        title="Design Services",
        slug="design",
        summary="[SAMPLE] Site visit, concept plan and detailed landscape drawings.",
        inclusions=["Initial site consultation", "Concept plan", "Planting schedule", "Construction drawings"],
        process_steps=["Consult", "Concept", "Revise", "Final plans"],
        typical_timeframe="3-6 weeks",
    ),
    Service(
        title="Construction Services",
        slug="construction",
        summary="[SAMPLE] Full landscape construction from earthworks to planting.",
        inclusions=["Earthworks and drainage", "Paving and decking", "Retaining walls", "Planting and irrigation"],
        process_steps=["Quote", "Schedule", "Build", "Handover"],
        typical_timeframe="2-8 weeks on site",
    ),
]

# Sample rows for the Data Preview page. Column names are deliberately NOT
# hard-coded anywhere in the templates: the table is built from whatever keys
# the rows contain, which is how the unknown instructor dataset will be shown.
SAMPLE_DATASET_ROWS = [
    {"Record": "S-001", "Suburb": "Safety Beach", "Service": "Design", "Budget ($)": 25000, "Year": 2025},
    {"Record": "S-002", "Suburb": "Altona North", "Service": "Construction", "Budget ($)": 48000, "Year": 2024},
    {"Record": "S-003", "Suburb": "Kew East", "Service": "Design", "Budget ($)": None, "Year": 2025},
    {"Record": "S-004", "Suburb": "Brighton", "Service": "Construction", "Budget ($)": 62000, "Year": 2023},
    {"Record": "S-005", "Suburb": "Mornington", "Service": "Design", "Budget ($)": 18000, "Year": 2024},
]
