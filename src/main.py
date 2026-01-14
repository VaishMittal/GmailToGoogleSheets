import os
import json
import logging
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

from src.gmail_service import GmailService
from src.sheets_service import SheetsService
from src.email_parser import EmailParser

if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

file_handler = logging.FileHandler(config.LOG_FILE)
try:
    import io
    stream_wrapper = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    stream_handler = logging.StreamHandler(stream_wrapper)
except Exception:
    stream_handler = logging.StreamHandler()

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[file_handler, stream_handler]
)
logger = logging.getLogger(__name__)


class GmailToSheetsAutomation:

    def __init__(self):
        self.gmail_service = None
        self.sheets_service = None
        self.processed_emails = set()
        self.state_file = config.STATE_FILE

    def load_state(self):
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                    self.processed_emails = set(state.get('processed_emails', []))
            except Exception:
                self.processed_emails = set()
        else:
            self.processed_emails = set()

    def save_state(self):
        os.makedirs(os.path.dirname(self.state_file), exist_ok=True)
        state = {'processed_emails': list(self.processed_emails)}
        with open(self.state_file, 'w') as f:
            json.dump(state, f, indent=2)

    def is_duplicate(self, email_id):
        return email_id in self.processed_emails

    def mark_as_processed(self, email_id):
        self.processed_emails.add(email_id)

    def run(self):
        logger.info("=" * 60)
        logger.info("Starting Gmail to Google Sheets Automation")
        logger.info("=" * 60)

        self.load_state()

        self.gmail_service = GmailService()
        self.sheets_service = SheetsService()

        if not self.sheets_service.ensure_headers_exist():
            return

        emails = self.gmail_service.get_unread_emails(max_results=50)
        if not emails:
            return

        processed_count = 0
        skipped_count = 0
        error_count = 0

        for email in emails:
            email_id = email.get('id', '')

            if self.is_duplicate(email_id):
                skipped_count += 1
                continue

            try:
                parsed_email = EmailParser.parse_email(email)

                row_data = [
                    parsed_email['from'],
                    parsed_email['subject'],
                    parsed_email['date'],
                    parsed_email['content']
                ]

                if self.sheets_service.append_row(row_data):
                    # Only mark as processed after the message is successfully marked as read.
                    # If marking as read fails, do not record the ID so it can be retried.
                    try:
                        marked = self.gmail_service.mark_as_read(email_id)
                        if marked:
                            self.mark_as_processed(email_id)
                            # persist state immediately to avoid re-processing on crash
                            try:
                                self.save_state()
                            except Exception:
                                logger.exception(f"Failed to save state after processing {email_id}")
                            processed_count += 1
                        else:
                            logger.error(f"Failed to mark email as read: {email_id}; will retry later")
                            error_count += 1
                    except Exception:
                        logger.exception(f"Error while marking email as read: {email_id}")
                        error_count += 1
                else:
                    logger.error(f"Failed to append row for email: {email_id}")
                    error_count += 1

            except Exception:
                logger.exception(f"Error processing email: {email_id}")
                error_count += 1
                continue

        self.save_state()

        logger.info("=" * 60)
        logger.info("Processing Complete")
        logger.info(f"Total emails found: {len(emails)}")
        logger.info(f"Processed: {processed_count}")
        logger.info(f"Skipped: {skipped_count}")
        logger.info(f"Errors: {error_count}")
        logger.info("=" * 60)


def main():
    if config.SPREADSHEET_ID == 'YOUR_SPREADSHEET_ID_HERE':
        logger.error("SPREADSHEET_ID not configured")
        return

    automation = GmailToSheetsAutomation()
    automation.run()


if __name__ == '__main__':
    main()
