"""Centralised test data for AnemoScan E2E suite."""
import uuid

VALID_USER = {
    "name": "Test User",
    "email": "e2etest@anemoscan.test",
    "password": "TestPass@123",
}

ADMIN_USER = {
    "name": "Admin User",
    "email": "admin@anemoscan.test",
    "password": "AdminPass@123",
}


def unique_email(prefix="user"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}@anemoscan.test"


INVALID_EMAILS = [
    "notanemail",
    "missing@",
    "@nodomain.com",
    "spaces in@email.com",
    "",
    "a" * 255 + "@x.com",
]

WEAK_PASSWORDS = [
    "1234567",   # 7 chars
    "       ",   # whitespace only
    "",
    "a" * 129,   # > 128 chars
]

VALID_PASSWORDS = [
    "StrongPass@1",
    "An0therV@lid!",
    "C0mpl3xP@ss",
]

PATIENT_DATA = {
    "age": "25",
    "gender": "Female",
    "symptoms": "Fatigue, pale skin, shortness of breath",
    "notes": "Patient reported symptoms for 2 weeks",
}

BOUNDARY_AGES = ["0", "1", "130", "50", "100"]
INVALID_AGES = ["-1", "131", "abc", "", "999"]

LONG_STRING = "A" * 1001
MAX_VALID_STRING = "B" * 1000

PROFILE_UPDATE = {
    "name": "Updated Name",
    "email": unique_email("updated"),
}

SCAN_TYPES = ["Nail Bed", "Conjunctiva"]
