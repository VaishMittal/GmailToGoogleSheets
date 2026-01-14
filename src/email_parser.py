import base64
import re
import logging
from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class HTMLToTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []

    def handle_data(self, data):
        self.text.append(data)

    def get_text(self):
        return ' '.join(self.text).strip()


class EmailParser:

    @staticmethod
    def decode_base64(data):
        try:
            missing_padding = len(data) % 4
            if missing_padding:
                data += '=' * (4 - missing_padding)

            decoded_bytes = base64.urlsafe_b64decode(data)
            return decoded_bytes.decode('utf-8', errors='ignore')
        except Exception as e:
            logger.warning(f"Error decoding base64: {e}")
            return ""

    @staticmethod
    def extract_header(message, header_name):
        headers = message.get('payload', {}).get('headers', [])
        for header in headers:
            if header.get('name', '').lower() == header_name.lower():
                return header.get('value', '')
        return ''

    @staticmethod
    def extract_body(message):
        payload = message.get('payload', {})
        body_text = ''

        if 'parts' in payload:
            for part in payload['parts']:
                mime_type = part.get('mimeType', '')
                body_data = part.get('body', {}).get('data', '')

                if mime_type == 'text/plain' and body_data:
                    body_text = EmailParser.decode_base64(body_data)
                    break
                elif mime_type == 'text/html' and body_data and not body_text:
                    html_content = EmailParser.decode_base64(body_data)
                    body_text = EmailParser.html_to_text(html_content)
        else:
            mime_type = payload.get('mimeType', '')
            body_data = payload.get('body', {}).get('data', '')

            if body_data:
                if mime_type == 'text/plain':
                    body_text = EmailParser.decode_base64(body_data)
                elif mime_type == 'text/html':
                    html_content = EmailParser.decode_base64(body_data)
                    body_text = EmailParser.html_to_text(html_content)

        body_text = EmailParser.clean_text(body_text)
        return body_text

    @staticmethod
    def html_to_text(html_content):
        if not html_content:
            return ''

        parser = HTMLToTextParser()
        parser.feed(html_content)
        text = parser.get_text()

        text = unescape(text)
        text = re.sub(r'\s+', ' ', text)

        return text.strip()

    @staticmethod
    def clean_text(text):
        if not text:
            return ''

        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        max_length = 50000
        if len(text) > max_length:
            text = text[:max_length] + '... [truncated]'
            logger.warning(f"Email content truncated to {max_length} characters")

        return text

    @staticmethod
    def format_date(date_string):
        try:
            dt = parsedate_to_datetime(date_string)
            return dt.strftime('%Y-%m-%d %H:%M:%S')
        except Exception as e:
            logger.warning(f"Error parsing date '{date_string}': {e}")
            return date_string

    @staticmethod
    def parse_email(message):
        email_id = message.get('id', '')

        from_header = EmailParser.extract_header(message, 'From')
        from_email = EmailParser.extract_email_address(from_header)

        subject = EmailParser.extract_header(message, 'Subject')
        subject = EmailParser.clean_text(subject)

        date_header = EmailParser.extract_header(message, 'Date')
        formatted_date = EmailParser.format_date(date_header)

        content = EmailParser.extract_body(message)

        return {
            'id': email_id,
            'from': from_email,
            'subject': subject,
            'date': formatted_date,
            'content': content
        }

    @staticmethod
    def extract_email_address(from_string):
        if not from_string:
            return ''

        match = re.search(r'<([^>]+)>', from_string)
        if match:
            return match.group(1)

        match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', from_string)
        if match:
            return match.group(0)

        return from_string.strip()
