"""Input validation, kept separate from routes and templates."""
import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")
PHONE_RE = re.compile(r"^(\+?61|0)[2-478]\d{8}$")  # Australian landline/mobile


class EnquiryValidator:
    """Checks Contact Form data and returns cleaned values plus error messages."""

    MIN_MESSAGE_LENGTH = 20
    MAX_MESSAGE_LENGTH = 1000

    def __init__(self, allowed_services):
        self.allowed_services = list(allowed_services)

    def validate(self, form) -> tuple[dict, dict]:
        data = {
            "name": form.get("name", "").strip(),
            "email": form.get("email", "").strip(),
            "phone": form.get("phone", "").strip(),
            "suburb": form.get("suburb", "").strip(),
            "service": form.get("service", "").strip(),
            "message": form.get("message", "").strip(),
        }
        errors = {}

        # Example 1: required field
        if not data["name"]:
            errors["name"] = "Please enter your name."
        elif len(data["name"]) < 2:
            errors["name"] = "Name must be at least 2 characters."

        # Example 2: email format
        if not data["email"]:
            errors["email"] = "Please enter your email address."
        elif not EMAIL_RE.match(data["email"]):
            errors["email"] = "Please enter a valid email address, e.g. name@example.com."

        # Example 3: optional phone, but must be a valid Australian number if given
        digits = re.sub(r"[\s\-()]", "", data["phone"])
        if data["phone"] and not PHONE_RE.match(digits):
            errors["phone"] = "Please enter a valid Australian phone number, e.g. 0412 345 678."

        # Example 4: choice must come from the list
        if data["service"] not in self.allowed_services:
            errors["service"] = "Please choose a service."

        # Example 5: message length range
        n = len(data["message"])
        if n < self.MIN_MESSAGE_LENGTH:
            errors["message"] = (f"Please tell us a little more about your project "
                                 f"(at least {self.MIN_MESSAGE_LENGTH} characters).")
        elif n > self.MAX_MESSAGE_LENGTH:
            errors["message"] = f"Message must be under {self.MAX_MESSAGE_LENGTH} characters."

        return data, errors


class SearchValidator:
    """Cleans the project search/filter query string."""

    MAX_KEYWORD = 50

    def __init__(self, categories):
        self.categories = list(categories)

    def validate(self, args) -> tuple[dict, dict]:
        keyword = args.get("q", "").strip()
        category = args.get("category", "").strip()
        errors = {}
        if len(keyword) > self.MAX_KEYWORD:
            errors["q"] = f"Search text must be {self.MAX_KEYWORD} characters or fewer."
            keyword = ""
        if category and category not in self.categories:
            errors["category"] = "Unknown category; showing all projects."
            category = ""
        return {"q": keyword, "category": category}, errors
