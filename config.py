import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")


class Config:
    # Used to sign flash messages. Change via the SECRET_KEY environment variable.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    DATABASE = os.path.join(INSTANCE_DIR, "greaves.db")       # SQLite file for enquiries
    UPLOAD_FOLDER = os.path.join(INSTANCE_DIR, "uploads")     # uploaded datasets
    STUDENT_DATASET = os.path.join(BASE_DIR, "data", "Student_Performance_Dataset.csv")  # instructor dataset
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024                      # 5 MB upload limit


class TestConfig(Config):
    TESTING = True
    DATABASE = os.path.join(INSTANCE_DIR, "test.db")
