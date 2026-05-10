import os
import csv
import base64
import mimetypes
from email.message import EmailMessage
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.compose"]
CREDENTIALS_FILE = "client_secrets.json"
TOKEN_FILE = "token.json"
CSV_PATH = r"D:\AutoApply\Job Spy\Germany_output_with_emails.csv"
SENDER = None  # None = use the authenticated account
SUBJECT_FALLBACK = "Hello {name}"
def BODY_FALLBACK(title):
#     return f"""Hi,

# I’m excited to apply for the {title} role. I have 4 years of experience in data, business and product analysis.

# At Start.io (US-based), I work remotely from India across time zones and help drive product outcomes. Previously at Kantar, I led a team and turned complex data into clear, actionable product strategies.

# I’d love to bring that same rigour and ownership to Rhythm Energy. For transparency, my current compensation is $28,600 annually.

# I’d welcome the chance to speak. Thank you for your time.

# Best,
# Sarthak Khokhar
# """

    return f'''Hi,

I was excited to see the opening for the {title} role. With my 4 years of experience in data, business, and product analysis, the position seems like a great match for my skills.

Currently, I work remotely from India for the US-based company Start.io, where I help drive product outcomes across different time zones. Before this, I was at Kantar, leading a team to turn complex data into clear, actionable product strategies.

I am confident I can bring this same focus and ownership to your team. While I am very comfortable working remotely, I am also open to relocating for the right opportunity. For the sake of transparency, my current annual compensation is $28,600.

I would welcome the chance to chat more about how I can contribute to Rhythm Energy. Thank you for your time.

Best,
Sarthak Khokhar
'''

def get_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)

def build_mime(to_email, subject, body, sender=None, attachment_path=None):
    msg = EmailMessage()
    msg["To"] = to_email
    if sender:
        msg["From"] = sender
    msg["Subject"] = subject
    msg.set_content(body)

    # Attach the file if a path is provided and the file exists
    if attachment_path and os.path.exists(attachment_path):
        ctype, encoding = mimetypes.guess_type(attachment_path)
        if ctype is None or encoding is not None:
            ctype = "application/octet-stream"  # Default MIME type
        maintype, subtype = ctype.split("/", 1)
        with open(attachment_path, "rb") as fp:
            msg.add_attachment(fp.read(),
                               maintype=maintype,
                               subtype=subtype,
                               filename=os.path.basename(attachment_path))
    return msg

def create_draft(service, mime_message):
    raw = base64.urlsafe_b64encode(mime_message.as_bytes()).decode()
    draft_body = {"message": {"raw": raw}}
    return service.users().drafts().create(userId="me", body=draft_body).execute()

def main():
    service = get_service()
    created = 0
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            to_email = (row.get("recruiter_email") or "").strip()
            # name = (row.get("name") or "there").strip()
            subject = f'Job application for {(row.get("title") or SUBJECT_FALLBACK)}'
            body = (BODY_FALLBACK(row.get("title") or SUBJECT_FALLBACK))
            resume_location = row.get("resume_location")  # Get the resume file path

            if not to_email:
                continue

            # Pass the resume location to the build_mime function
            mime = build_mime(to_email, subject, body, sender=SENDER, attachment_path=resume_location)
            draft = create_draft(service, mime)
            print(f"Created draft id={draft.get('id')} for {to_email}")
            created += 1
            if created > 300:
                break
    print(f"Done. Created {created} drafts.")

if __name__ == "__main__":
    main()
