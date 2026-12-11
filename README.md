# Greaves Landscaping Website – Final Project

INFT 5103 Python Programming · Milestone 5: Final Website and Report · Angus Greaves

## Overview

A Python/Flask website for Greaves Landscaping, a landscape design and
construction business in Melbourne. Visitors can browse past projects with
photos, read about services and send an enquiry through a validated contact
form (saved in SQLite).

The **Student Data** page uses the instructor-provided dataset
`Student_Performance_Dataset.csv`. Users can load and view the 200 student
records, search by Student ID, filter by program, year, grade and score range,
sort by any column, reset the filters, see statistics and charts, and download
the filtered records as CSV or the charts as PNG images.

## Required software

| Item | Version |
|---|---|
| Python | 3.10 or newer (tested on 3.13) |
| Web browser | Any modern browser (Chrome, Edge, Firefox) |
| Flask | 3.x |
| pandas | 2.x or newer |
| Matplotlib | 3.7 or newer |
| openpyxl | 3.1 or newer (Excel uploads on the Data Preview page) |

All libraries are listed in `requirements.txt`.

## Installation

1. Extract `FinalProject_Greaves.zip` and open a terminal in the `greaves_site` folder.
2. (Optional) create a virtual environment:
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
   - macOS / Linux: `python3 -m venv venv` then `source venv/bin/activate`
3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Dataset location

`data/Student_Performance_Dataset.csv` (200 records, 10 columns). The path is
set in `config.py` (`STUDENT_DATASET`). It is loaded automatically when the
Student Data page is first opened.

## Running the website

```bash
python run.py
```

Then open **http://127.0.0.1:5000** in a web browser. Press `Ctrl + C` in the
terminal to stop the server.

To run the automated tests:

```bash
python -m unittest discover tests -v
```

## Pages

| Page | URL | What it does |
|---|---|---|
| Home | `/` | Introduction and recent projects |
| Projects | `/projects/` | Project cards with search and category filter; each project has a photo gallery |
| Services | `/services/` | Service list and detail pages |
| Contact | `/contact/` | Enquiry form with validation, saved to SQLite |
| **Student Data** | `/students/` | Dataset display, search, filter, sort, reset, statistics, charts, CSV export |
| Data Preview | `/data/` | Admin page to upload and preview any CSV, XLSX or JSON file |

## Major features

- **Data loading and cleaning** (`app/analysis.py`, class `StudentDataset`): reads the CSV with pandas, checks the file exists, is a supported type, is not empty and has the required columns. Removes duplicate rows and IDs, rows with missing values and rows with invalid values (scores outside 0–100, unknown grade, text in number columns), and shows a cleaning report.
- **Search, filter, sort, reset** (`StudentQuery`, `StudentQueryValidator`): search by Student ID (full or partial), filter by program, academic year, grade and overall-score range, sort by any column ascending or descending (dropdown or by clicking a column heading), and a **Reset** button that restores all records. A message is shown when nothing matches.
- **Statistics** (`StudentStats`): total students, average/median/min/max overall score, pass rate (≥ 60), grade distribution with percentages, results grouped by program, study-hours trend and correlations. All values update with the filters.
- **Charts** (`ChartBuilder`, Matplotlib): average overall score by program (bar), study hours vs overall score (scatter with trend line), students per grade (bar).
- **Export**: *Download CSV* saves the current filtered and sorted records; *Save PNG* on each chart saves the chart image.
- **Validation and error handling**: invalid Student ID, minimum score above maximum, text in number fields, unknown year/grade, no matching records, missing/unsupported/empty dataset file and chart errors all show a clear message instead of crashing.

## Folder structure

```
greaves_site/
├── run.py                 Starts the website (python run.py)
├── config.py              Settings: dataset path, database path, upload limit
├── requirements.txt       Python libraries
├── README.md              This file
├── data/                  Student_Performance_Dataset.csv (instructor dataset)
├── instance/              greaves.db (SQLite enquiries database, created on first run)
├── exports/               Sample exported CSV files and chart PNG images
├── screenshots/           Website screenshots
├── testing/               Test case table and automated test results
├── sample_files/          SAMPLE CSV for testing the Data Preview upload
├── app/
│   ├── __init__.py        create_app(): builds the Flask app and registers pages
│   ├── analysis.py        StudentDataset, StudentQuery, StudentQueryValidator, StudentStats, ChartBuilder
│   ├── dataset.py         DatasetLoader for the Data Preview upload page
│   ├── models.py          Project, Service and Enquiry classes
│   ├── repository.py      Stores projects, services and enquiries
│   ├── database.py        SQLite storage for enquiries
│   ├── validation.py      Contact form validation
│   ├── sample_data.py     Project and service content
│   ├── routes/            main, projects, services, contact, data, analysis (one file per page)
│   ├── templates/         HTML templates (Jinja2)
│   └── static/            css/style.css, js/main.js, img/projects/ (photos)
└── tests/                 test_app.py and test_analysis.py (44 automated tests)
```

## Known limitations

- The Data Preview admin page has no login yet, so anyone running the site can open it.
- Services content, project type, year and feature details are placeholders (labelled SAMPLE on the site).
- The student dataset is loaded once when first used. Restart the server to reload it after changing the file.
- The site runs locally with Flask's development server and is not set up for online hosting.
