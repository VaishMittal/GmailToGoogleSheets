# Gmail to Google Sheets Automation

**Author:** [Your Full Name Here]

A Python automation system that reads unread emails from Gmail and logs them to a Google Sheet. This system uses OAuth 2.0 authentication and prevents duplicate entries.

---

## 📋 Table of Contents

1. [High-Level Architecture](#high-level-architecture)
2. [Features](#features)
3. [Prerequisites](#prerequisites)
4. [Setup Instructions](#setup-instructions)
5. [Usage](#usage)
6. [OAuth Flow Explanation](#oauth-flow-explanation)
7. [Duplicate Prevention Logic](#duplicate-prevention-logic)
8. [State Persistence Method](#state-persistence-method)
9. [Challenges Faced](#challenges-faced)
10. [Limitations](#limitations)
11. [Project Structure](#project-structure)

---

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User's Gmail Account                      │
│                    (Unread Emails)                           │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        │ Gmail API (OAuth 2.0)
                        ▼
        ┌───────────────────────────────┐
        │      Gmail Service            │
        │  - Authenticate               │
        │  - Fetch Unread Emails        │
        │  - Mark as Read               │
        └───────────────┬───────────────┘
                        │
                        │ Email Messages
                        ▼
        ┌───────────────────────────────┐
        │      Email Parser              │
        │  - Extract From, Subject      │
        │  - Extract Date, Content      │
        │  - HTML to Plain Text         │
        └───────────────┬───────────────┘
                        │
                        │ Parsed Data
                        ▼
        ┌───────────────────────────────┐
        │      Main Script               │
        │  - Load State (processed IDs) │
        │  - Check Duplicates           │
        │  - Orchestrate Flow           │
        └───────────────┬───────────────┘
                        │
                        │ Row Data
                        ▼
        ┌───────────────────────────────┐
        │      Sheets Service            │
        │  - Authenticate                │
        │  - Create Headers              │
        │  - Append Rows                 │
        └───────────────┬───────────────┘
                        │
                        │ Sheets API (OAuth 2.0)
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              Google Sheet (Gmail Logs)                      │
│  ┌──────────┬──────────┬──────────┬──────────┐            │
│  │ From     │ Subject  │ Date     │ Content  │            │
│  ├──────────┼──────────┼──────────┼──────────┤            │
│  │ ...      │ ...      │ ...      │ ...      │            │
└─────────────────────────────────────────────────────────────┘

State File (state.json)
┌─────────────────────────────────────┐
│ {                                    │
│   "processed_emails": [             │
│     "email_id_1",                   │
│     "email_id_2",                   │
│     ...                             │
│   ]                                 │
│ }                                    │
└─────────────────────────────────────┘
```

---

## ✨ Features

- ✅ **OAuth 2.0 Authentication** - Secure authentication without service accounts
- ✅ **Unread Email Processing** - Only processes unread emails from inbox
- ✅ **Automatic Mark as Read** - Marks emails as read after processing
- ✅ **Duplicate Prevention** - Uses state file to prevent reprocessing
- ✅ **HTML to Plain Text** - Converts HTML emails to readable plain text
- ✅ **Error Handling** - Retry logic for API failures
- ✅ **Logging** - Comprehensive logging with timestamps
- ✅ **Clean Code** - Well-commented code for beginners

---

## 📦 Prerequisites

Before you begin, ensure you have:

1. **Python 3.7+** installed on your system
2. **Google Account** with Gmail access
3. **Google Cloud Project** with APIs enabled (setup instructions below)
4. **Google Sheet** created (or we'll guide you)

---

## 🚀 Setup Instructions

### Step 1: Clone/Download the Project

```bash
cd /path/to/your/projects
# If using git:
git clone <repository-url>
cd python-gmail-automation
```

### Step 2: Install Python Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Set Up Google Cloud Project

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Sign in with your Google account

2. **Create a New Project**
   - Click "Select a project" → "New Project"
   - Enter project name (e.g., "Gmail to Sheets Automation")
   - Click "Create"

3. **Enable Required APIs**
   - Go to "APIs & Services" → "Library"
   - Search for "Gmail API" → Click "Enable"
   - Search for "Google Sheets API" → Click "Enable"

4. **Create OAuth 2.0 Credentials**
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - If prompted, configure OAuth consent screen:
     - User Type: External (or Internal if using Google Workspace)
     - App name: "Gmail to Sheets Automation"
     - User support email: Your email
     - Developer contact: Your email
     - Click "Save and Continue"
     - Scopes: Add scopes:
       - `https://www.googleapis.com/auth/gmail.readonly`
       - `https://www.googleapis.com/auth/gmail.modify`
       - `https://www.googleapis.com/auth/spreadsheets`
     - Click "Save and Continue"
     - Test users: Add your email (for testing)
     - Click "Save and Continue"
   - Application type: "Desktop app"
   - Name: "Gmail to Sheets Client"
   - Click "Create"
   - **Download the credentials JSON file**
   - Rename it to `credentials.json`
   - Place it in the `credentials/` folder

### Step 4: Create Google Sheet

1. **Create a New Google Sheet**
   - Go to https://sheets.google.com
   - Create a new blank spreadsheet
   - Name it (e.g., "Gmail Logs")
<!-- https://docs.google.com/spreadsheets/d/1UK8UxViR1DspyQOZeDZh2-uZPmfKWS9kPk5xqxWUxAo/edit?gid=0#gid=0 -->
2. **Get the Sheet ID**
   - Look at the URL: `https://docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit`
   - Copy the `SHEET_ID_HERE` part
   - This is your Spreadsheet ID

3. **Update Config**
   - Open `config.py`
   - Replace `YOUR_SPREADSHEET_ID_HERE` with your actual Sheet ID

### Step 5: Run the Script

```bash
# Make sure you're in the project directory
cd /path/to/python-gmail-automation

# Run the main script
python src/main.py
```

**First Run:**
- A browser window will open
- Sign in with your Google account
- Grant permissions to the app
- The script will process unread emails

**Subsequent Runs:**
- Uses saved tokens (no browser needed)
- Only processes new unread emails
- Skips already processed emails

---
## 🎥 Video Demonstration

Due to GitHub file size limitations, the demo video is hosted externally.

🔗 **Demo Video Link:**  
https://drive.google.com/file/d/1_oUNxnQ0NhmQ3s-oGopyIPvOkVPS00cR/view?usp=sharing
The video demonstrates:
- Gmail inbox with unread emails
- OAuth 2.0 authentication
- Script execution
- Google Sheets population
- Duplicate prevention on re-run

-----

## 💻 Usage

### Basic Usage

```bash
python src/main.py
```

### What Happens:

1. **Authentication** - Uses OAuth 2.0 (browser opens first time)
2. **Load State** - Loads list of processed email IDs
3. **Fetch Emails** - Gets unread emails from inbox
4. **Process Each Email**:
   - Check if already processed (skip if duplicate)
   - Parse email data (From, Subject, Date, Content)
   - Append row to Google Sheet
   - Mark email as read in Gmail
   - Save email ID to state
5. **Save State** - Updates state file with new processed emails

### Running Multiple Times

The script is safe to run multiple times:
- ✅ Won't create duplicate rows
- ✅ Only processes new unread emails
- ✅ Skips already processed emails

### Windows: Recommended (avoid console encoding errors)

If you see Unicode encoding errors in the Windows console when the script logs emojis or special characters, run using one of the launchers included to ensure UTF-8 output:

- Using Command Prompt (double-click or run):

   run.bat

- Using PowerShell:

   .\run.ps1

Or run manually in an elevated/UTF-8-enabled terminal:

```powershell
chcp 65001
python src\main.py
# or in PowerShell
$OutputEncoding = [System.Text.Encoding]::UTF8
python src\main.py
```

These launchers set the terminal encoding to UTF-8 so logging of emojis and other Unicode characters doesn't raise encoding errors in the Windows console.

---

## 🔐 OAuth Flow Explanation

### How OAuth 2.0 Works in This Project

1. **Initial Setup** (One-time):
   - Download `credentials.json` from Google Cloud Console
   - Contains client ID and secret

2. **First Run**:
   - Script checks for `token.json` (doesn't exist yet)
   - Opens browser for user consent
   - User signs in and grants permissions
   - Google returns access token and refresh token
   - Tokens saved to `token.json`

3. **Subsequent Runs**:
   - Script loads `token.json`
   - Uses access token for API calls
   - If token expired, uses refresh token to get new access token
   - No browser needed (unless refresh fails)

4. **Token Storage**:
   - `token.json` - Contains access and refresh tokens
   - **Never commit this file** (in .gitignore)
   - Shared between Gmail and Sheets services

### Why OAuth 2.0 (Not Service Account)?

- **User Data Access**: We need to access user's personal Gmail
- **Service Accounts**: Can't access user's personal Gmail inbox
- **OAuth 2.0**: Allows user to grant permission to their own data
- **Security**: User controls what the app can access

---

## 🔄 Duplicate Prevention Logic

### How We Prevent Duplicates

1. **State File (`state.json`)**:
   - Stores list of processed email IDs
   - Format: `{"processed_emails": ["id1", "id2", ...]}`

2. **Before Processing**:
   - Load state file (if exists)
   - Convert list to set for fast lookup
   - For each email, check if ID exists in set

3. **After Processing**:
   - If successfully added to sheet:
     - Add email ID to processed set
     - Save state file

4. **On Next Run**:
   - Load state file again
   - Skip any email ID that's already in the set

### Why This Approach?

- ✅ **Fast**: Set lookup is O(1) - very fast
- ✅ **Simple**: No database needed
- ✅ **Reliable**: File-based, easy to backup
- ✅ **Transparent**: Human-readable JSON
- ✅ **Lightweight**: Minimal overhead

### Alternative Approaches Considered:

- ❌ **Database**: Overkill for this use case
- ❌ **Check Sheet**: Slow for large sheets
- ❌ **Email Hash**: Less reliable than message ID

---

## 💾 State Persistence Method

### State File: `credentials/state.json`

**Format:**
```json
{
  "processed_emails": [
    "18c1234567890abcdef",
    "18c0987654321fedcba",
    ...
  ]
}
```

**Lifecycle:**

1. **First Run**: File doesn't exist → Empty set → Process all emails
2. **After Processing**: Save email IDs to file
3. **Next Run**: Load file → Skip processed emails → Process only new ones
4. **Continuous**: File grows with each run (only new IDs added)

**Why JSON File?**

- ✅ **No Database**: Simple file-based storage
- ✅ **Portable**: Easy to backup/restore
- ✅ **Readable**: Can inspect/edit manually
- ✅ **Fast**: For typical volumes (< 10,000 emails)
- ✅ **Reliable**: File system is stable

**Limitations:**
- ⚠️ For very large volumes (> 100,000 emails), consider database
- ⚠️ File can grow large (but still manageable)

---

## 🎯 Challenges Faced

### Challenge 1: HTML Email Conversion

**Problem:**
- Many emails are HTML formatted
- Need plain text for Google Sheets
- HTML tags and entities need to be removed

**Solution:**
- Created `HTMLToTextParser` class
- Uses Python's `HTMLParser` to extract text
- Handles HTML entities (`&amp;` → `&`)
- Removes extra whitespace
- Falls back gracefully if parsing fails

### Challenge 2: OAuth Token Expiration

**Problem:**
- Access tokens expire after 1 hour
- Need to refresh without user interaction
- Refresh tokens can also expire

**Solution:**
- Check if token is expired before use
- Use refresh token to get new access token
- Save refreshed token for future use
- If refresh fails, trigger new OAuth flow
- Clear error messages guide user

### Challenge 3: Duplicate Prevention

**Problem:**
- Need to prevent same email from being added twice
- Must work across multiple script runs
- Should be fast and reliable

**Solution:**
- Use email message ID (unique per email)
- Store IDs in JSON state file
- Use Python set for O(1) lookup
- Save state after each successful processing
- Load state at start of each run

### Challenge 4: Base64 Decoding

**Problem:**
- Gmail API returns email body as base64
- Need to decode correctly
- Padding issues can cause errors

**Solution:**
- Check and add padding if needed
- Use `urlsafe_b64decode` (Gmail uses URL-safe base64)
- Handle encoding errors gracefully
- Return empty string if decoding fails

---

## ⚠️ Limitations

1. **Email Volume**:
   - Processes max 50 emails per run (configurable)
   - For large volumes, run script more frequently

2. **State File Size**:
   - Grows with each processed email
   - For 10,000+ emails, consider database

3. **Sheet Cell Limit**:
   - Google Sheets has ~50,000 character limit per cell
   - Long emails are truncated (with warning)

4. **OAuth Token Expiration**:
   - Refresh tokens can expire if unused for 6 months
   - User needs to re-authenticate

5. **Single User**:
   - Designed for single Gmail account
   - Multiple accounts require separate setups

6. **No Real-time Processing**:
   - Script must be run manually or via cron
   - Not a real-time monitoring system

7. **Error Recovery**:
   - If script crashes mid-processing, some emails may be marked as read but not logged
   - State file helps, but not perfect

---

## 📂 Project Structure

```
gmail-to-sheets/
│
├── src/
│   ├── gmail_service.py      # Gmail API interactions
│   ├── sheets_service.py     # Google Sheets API interactions
│   ├── email_parser.py        # Email parsing and HTML conversion
│   └── main.py               # Main orchestration script
│
├── credentials/
│   ├── credentials.json       # OAuth credentials (DO NOT COMMIT)
│   ├── token.json            # OAuth tokens (auto-generated)
│   └── state.json            # Processed email IDs (auto-generated)
│
├── proof/                    # Screenshots and proof of execution
│
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── .gitignore               # Git ignore rules
├── README.md                # This file
└── gmail_to_sheets.log      # Log file (auto-generated)
```

---

## 🔧 Configuration

Edit `config.py` to customize:

- `SPREADSHEET_ID`: Your Google Sheet ID
- `WORKSHEET_NAME`: Sheet tab name
- `MAX_RETRIES`: Retry attempts for API calls
- `RETRY_DELAY`: Delay between retries (seconds)
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

---

## 📝 Logging

Logs are written to:
- **Console**: Real-time output
- **File**: `gmail_to_sheets.log`

Log levels:
- `DEBUG`: Detailed information
- `INFO`: General information (default)
- `WARNING`: Warnings
- `ERROR`: Errors

---

## 🐛 Troubleshooting

### "Credentials file not found"
- Ensure `credentials.json` is in `credentials/` folder
- Download from Google Cloud Console

### "SPREADSHEET_ID not configured"
- Update `config.py` with your Sheet ID
- Get ID from Google Sheet URL

### "Permission denied"
- Check OAuth consent screen is configured
- Ensure your email is added as test user
- Re-authenticate by deleting `token.json`

### "No unread emails found"
- Check your Gmail inbox
- Ensure emails are unread and in inbox

### "Failed to append row"
- Check Sheet ID is correct
- Ensure Sheet is accessible
- Check API quota limits

---

## 📸 Proof of Execution

See the `proof/` folder for:
- Screenshots of Gmail inbox
- Screenshots of Google Sheet with data
- OAuth consent screen

---

## 📄 License

This project is for educational purposes.

---

## 👤 Author

[Your Full Name Here]

---

## 🙏 Acknowledgments

- Google Gmail API Documentation
- Google Sheets API Documentation
- Python Google API Client Libraries

---

**Last Updated:** January 2025

