import csv
import re
from io import BytesIO, StringIO
import openpyxl
from fastapi import UploadFile, HTTPException
from typing import List, Optional
from app.schemas.assignment import RosterEntry

NAME_ALIASES = ["name", "studentname", "fullname", "student", "nameofstudent", "candidatename", "firstlast", "studentfullname"]
EMAIL_ALIASES = ["email", "emailid", "emailaddress", "mail", "studentemail", "emailaddr"]
ROLL_ALIASES = ["rollno", "roll", "rollnumber", "rollnum", "id", "studentid", "enrollmentno", "enrollment", "regno", "registrationno", "uid", "sno", "serialno"]

def _normalize_key(text: str) -> str:
    if not text:
        return ""
    return re.sub(r'[^a-z0-9]', '', str(text).strip().lower())

def _find_column_index(headers: List[str], aliases: List[str]) -> Optional[int]:
    norm_headers = [_normalize_key(h) for h in headers]
    for alias in aliases:
        for idx, h in enumerate(norm_headers):
            if h == alias or alias in h:
                return idx
    return None

async def parse_roster_file(file: UploadFile) -> List[RosterEntry]:
    filename = (file.filename or "").lower()
    content = await file.read()
    
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    students: List[RosterEntry] = []
    seen_emails = set()
    
    try:
        if filename.endswith(".csv") or filename.endswith(".txt"):
            text = ""
            for encoding in ["utf-8", "utf-8-sig", "latin-1"]:
                try:
                    text = content.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
            if not text:
                text = content.decode("utf-8", errors="ignore")

            lines = [line for line in text.splitlines() if line.strip()]
            if not lines:
                raise HTTPException(status_code=400, detail="CSV file is empty.")

            reader = csv.reader(lines)
            rows = list(reader)
            if not rows:
                raise HTTPException(status_code=400, detail="No rows found in CSV.")

            # Look for header row in the first 5 rows
            header_row_idx = 0
            name_idx, email_idx, roll_idx = None, None, None
            for idx, r in enumerate(rows[:5]):
                name_idx = _find_column_index(r, NAME_ALIASES)
                email_idx = _find_column_index(r, EMAIL_ALIASES)
                roll_idx = _find_column_index(r, ROLL_ALIASES)
                if email_idx is not None and (name_idx is not None or len(r) >= 2):
                    header_row_idx = idx
                    break

            if email_idx is None:
                raise HTTPException(
                    status_code=400,
                    detail="Could not detect an 'Email' column in the CSV. Please ensure your CSV has column headers like 'Name', 'Email', and 'Roll No'."
                )

            if name_idx is None:
                name_idx = 0 if email_idx != 0 else 1
            if roll_idx is None:
                roll_idx = next((i for i in range(len(rows[header_row_idx])) if i not in (name_idx, email_idx)), None)

            for row in rows[header_row_idx + 1:]:
                if not row or not any(str(c).strip() for c in row):
                    continue
                
                email = str(row[email_idx]).strip() if email_idx < len(row) else ""
                if not email or "@" not in email:
                    continue
                if email.lower() in seen_emails:
                    continue
                seen_emails.add(email.lower())

                name = str(row[name_idx]).strip() if name_idx is not None and name_idx < len(row) else ""
                if not name:
                    name = email.split("@")[0].replace(".", " ").title()

                roll_no = str(row[roll_idx]).strip() if roll_idx is not None and roll_idx < len(row) else f"R{len(students)+1:03d}"

                students.append(RosterEntry(name=name, email=email, roll_no=roll_no))

        elif filename.endswith((".xls", ".xlsx")):
            wb = openpyxl.load_workbook(filename=BytesIO(content), data_only=True)
            sheet = wb.active
            rows = [list(r) for r in sheet.iter_rows(values_only=True) if r and any(c is not None and str(c).strip() for c in r)]
            
            if not rows or len(rows) < 2:
                raise HTTPException(status_code=400, detail="Excel file is empty or contains no data rows.")

            header_row_idx = 0
            name_idx, email_idx, roll_idx = None, None, None
            for idx, r in enumerate(rows[:5]):
                header_strings = [str(c or "") for c in r]
                name_idx = _find_column_index(header_strings, NAME_ALIASES)
                email_idx = _find_column_index(header_strings, EMAIL_ALIASES)
                roll_idx = _find_column_index(header_strings, ROLL_ALIASES)
                if email_idx is not None:
                    header_row_idx = idx
                    break

            if email_idx is None:
                raise HTTPException(
                    status_code=400,
                    detail="Could not detect an 'Email' column in the Excel file. Please ensure columns include 'Name', 'Email', and 'Roll No'."
                )

            if name_idx is None:
                name_idx = 0 if email_idx != 0 else 1
            if roll_idx is None:
                roll_idx = next((i for i in range(len(rows[header_row_idx])) if i not in (name_idx, email_idx)), None)

            for row in rows[header_row_idx + 1:]:
                if not row or not any(c is not None and str(c).strip() for c in row):
                    continue

                email_val = row[email_idx] if email_idx < len(row) else None
                email = str(email_val or "").strip()
                if not email or "@" not in email:
                    continue
                if email.lower() in seen_emails:
                    continue
                seen_emails.add(email.lower())

                name_val = row[name_idx] if name_idx is not None and name_idx < len(row) else None
                name = str(name_val or "").strip()
                if not name:
                    name = email.split("@")[0].replace(".", " ").title()

                roll_val = row[roll_idx] if roll_idx is not None and roll_idx < len(row) else None
                roll_no = str(roll_val or "").strip() if roll_val is not None else f"R{len(students)+1:03d}"

                students.append(RosterEntry(name=name, email=email, roll_no=roll_no))

        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Please upload an Excel (.xlsx, .xls) or CSV (.csv) file.")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error parsing student roster: {str(e)}")

    if not students:
        raise HTTPException(status_code=400, detail="No valid students with email addresses found in the uploaded file.")

    return students
