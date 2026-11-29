"""
The fixed lists the whole app agrees on. The form dropdowns, the database checks
(database/seed.py) and the matcher all use these exact spellings.
"""

STATES = [
    "Andaman and Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar",
    "Chandigarh", "Chhattisgarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Goa",
    "Gujarat", "Haryana", "Himachal Pradesh", "Jammu and Kashmir", "Jharkhand", "Karnataka",
    "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim",
    "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
]

CATEGORIES = ["General", "EWS", "OBC", "SC", "ST"]
GENDERS = ["Female", "Male", "Other"]
COURSE_LEVELS = ["Class 9-10", "Class 11-12", "Diploma", "UG", "PG", "PhD"]
STREAMS = ["Engineering", "Medical", "Science", "Commerce", "Arts", "Other"]
LANGS = ["en", "hi", "mr"]
