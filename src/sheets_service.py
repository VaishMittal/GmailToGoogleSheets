import os
import json
import logging
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import time
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def _safe_preview(text, length=50):
    try:
        if not isinstance(text, str):
            text = str(text)
        return text[:length].encode('ascii', 'replace').decode('ascii')
    except Exception:
        return ''


class SheetsService:

    def __init__(self):
        self.service = None
        self.credentials = None
        self._authenticate()

    def _authenticate(self):
        logger.info("Starting Google Sheets authentication...")

        if os.path.exists(config.TOKEN_FILE):
            self.credentials = Credentials.from_authorized_user_file(
                config.TOKEN_FILE,
                config.SCOPES
            )

        if not self.credentials or not self.credentials.valid:
            if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                try:
                    self.credentials.refresh(Request())
                except Exception:
                    self.credentials = None

            if not self.credentials or not self.credentials.valid:
                if not os.path.exists(config.CREDENTIALS_FILE):
                    raise FileNotFoundError(
                        f"Credentials file not found at {config.CREDENTIALS_FILE}"
                    )

                flow = InstalledAppFlow.from_client_secrets_file(
                    config.CREDENTIALS_FILE,
                    config.SCOPES
                )
                self.credentials = flow.run_local_server(port=0)

            os.makedirs(os.path.dirname(config.TOKEN_FILE), exist_ok=True)
            with open(config.TOKEN_FILE, 'w') as token:
                token.write(self.credentials.to_json())

        self.service = build('sheets', 'v4', credentials=self.credentials)
        logger.info("Google Sheets service initialized successfully")

    def ensure_headers_exist(self, retries=config.MAX_RETRIES):
        for attempt in range(retries):
            try:
                result = self.service.spreadsheets().values().get(
                    spreadsheetId=config.SPREADSHEET_ID,
                    range=f"'{config.WORKSHEET_NAME}'!A1:D1"
                ).execute()

                values = result.get('values', [])

                if values and len(values) > 0:
                    existing_headers = values[0]
                    if (len(existing_headers) >= len(config.SHEET_HEADERS) and
                        all(h.lower() in [eh.lower() for eh in existing_headers[:len(config.SHEET_HEADERS)]]
                            for h in config.SHEET_HEADERS)):
                        return True

                self.service.spreadsheets().values().update(
                    spreadsheetId=config.SPREADSHEET_ID,
                    range=f"'{config.WORKSHEET_NAME}'!A1",
                    valueInputOption='RAW',
                    body={'values': [config.SHEET_HEADERS]}
                ).execute()

                return True

            except HttpError as error:
                try:
                    err_str = str(error)
                except Exception:
                    err_str = ''

                if 'Unable to parse range' in err_str:
                    try:
                        self.service.spreadsheets().batchUpdate(
                            spreadsheetId=config.SPREADSHEET_ID,
                            body={
                                'requests': [
                                    {'addSheet': {'properties': {'title': config.WORKSHEET_NAME}}}
                                ]
                            }
                        ).execute()
                        time.sleep(config.RETRY_DELAY)
                        continue
                    except Exception:
                        pass

                if attempt < retries - 1:
                    time.sleep(config.RETRY_DELAY)
                else:
                    return False

        return False

    def append_row(self, row_data, retries=config.MAX_RETRIES):
        for attempt in range(retries):
            try:
                self.service.spreadsheets().values().append(
                    spreadsheetId=config.SPREADSHEET_ID,
                    range=f"'{config.WORKSHEET_NAME}'!A:D",
                    valueInputOption='RAW',
                    insertDataOption='INSERT_ROWS',
                    body={'values': [row_data]}
                ).execute()
                return True

            except HttpError:
                if attempt < retries - 1:
                    time.sleep(config.RETRY_DELAY)
                else:
                    return False

        return False

    def check_duplicate(self, email_id, retries=config.MAX_RETRIES):
        return False
