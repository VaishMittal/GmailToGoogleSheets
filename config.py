"""
Configuration file for Gmail to Google Sheets automation

This file contains all the configuration settings needed for the application.
You need to update the SPREADSHEET_ID with your own Google Sheet ID.
"""

# Google Sheet ID - You'll get this from your Google Sheet URL
# Example URL: https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit
# Copy the SPREADSHEET_ID part and paste it here
SPREADSHEET_ID = '1UK8UxViR1DspyQOZeDZh2-uZPmfKWS9kPk5xqxWUxAo'

# Name of the worksheet/tab in your Google Sheet
# If the sheet doesn't exist, it will be created automatically
WORKSHEET_NAME = 'Gmail Logs'

# OAuth 2.0 Scopes - These define what permissions our app needs
# Gmail scope: Read and modify emails
# Sheets scope: Read and write to spreadsheets
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',  # Read emails
    'https://www.googleapis.com/auth/gmail.modify',    # Mark emails as read
    'https://www.googleapis.com/auth/spreadsheets'     # Read/write to sheets
]

# Path to OAuth credentials file (downloaded from Google Cloud Console)
CREDENTIALS_FILE = 'credentials/credentials.json'

# Path to store OAuth tokens (auto-generated after first authentication)
TOKEN_FILE = 'credentials/token.json'

# Path to store state (processed email IDs to prevent duplicates)
STATE_FILE = 'credentials/state.json'

# Column headers for the Google Sheet
SHEET_HEADERS = ['From', 'Subject', 'Date', 'Content']

# Retry configuration for API calls
MAX_RETRIES = 3  # Maximum number of retry attempts
RETRY_DELAY = 2  # Delay in seconds between retries

# Logging configuration
LOG_LEVEL = 'INFO'  # Options: DEBUG, INFO, WARNING, ERROR
LOG_FILE = 'gmail_to_sheets.log'  # Log file name

