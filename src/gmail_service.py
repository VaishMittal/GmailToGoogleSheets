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


class GmailService:

    def __init__(self):
        self.service = None
        self.credentials = None
        self._authenticate()

    def _authenticate(self):
        logger.info("Starting Gmail authentication...")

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

        self.service = build('gmail', 'v1', credentials=self.credentials)
        logger.info("Gmail service initialized successfully")

    def get_unread_emails(self, max_results=50):
        try:
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread in:inbox',
                maxResults=max_results
            ).execute()

            messages = results.get('messages', [])
            if not messages:
                return []

            email_list = []
            for msg in messages:
                try:
                    message = self.service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='full'
                    ).execute()
                    email_list.append(message)
                except HttpError:
                    continue

            return email_list

        except HttpError as error:
            logger.error(f"Error fetching emails: {error}")
            raise

    def mark_as_read(self, message_id, retries=config.MAX_RETRIES):
        for attempt in range(retries):
            try:
                self.service.users().messages().modify(
                    userId='me',
                    id=message_id,
                    body={'removeLabelIds': ['UNREAD']}
                ).execute()
                return True
            except HttpError:
                if attempt < retries - 1:
                    time.sleep(config.RETRY_DELAY)
                else:
                    return False

        return False
