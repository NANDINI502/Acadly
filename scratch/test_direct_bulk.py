import sys
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(message)s")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.services.email_service import send_bulk_assignment_emails

test_data = [
    {"student_email": "axyz71555@gmail.com", "student_name": "Student A", "assignment_topic": "Test 1", "access_link": "http://localhost/a/123", "deadline": "2026-08-30"},
    {"student_email": "axyz71555@gmail.com", "student_name": "Student B", "assignment_topic": "Test 2", "access_link": "http://localhost/a/456", "deadline": "2026-08-30"},
    {"student_email": "axyz71555@gmail.com", "student_name": "Student C", "assignment_topic": "Test 3", "access_link": "http://localhost/a/789", "deadline": "2026-08-30"}
]

print("Sending 3 emails in bulk...")
send_bulk_assignment_emails(test_data)
print("Finished!")
