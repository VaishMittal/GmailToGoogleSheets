# Quick Start Guide

## 🚀 Fast Setup (5 Steps)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get Google Cloud Credentials
1. Go to https://console.cloud.google.com/
2. Create project → Enable Gmail API & Sheets API
3. Create OAuth 2.0 credentials (Desktop app)
4. Download as `credentials.json`
5. Place in `credentials/` folder

### 3. Create Google Sheet
1. Create new Google Sheet
2. Copy Sheet ID from URL
3. Update `config.py` → Set `SPREADSHEET_ID`

### 4. Run Script
```bash
python src/main.py
```

### 5. First Run
- Browser opens for OAuth consent
- Grant permissions
- Script processes emails automatically

## ✅ That's It!

Subsequent runs will use saved tokens (no browser needed).

## 📝 Next Steps

- Read full `README.md` for detailed documentation
- Add your name to `README.md` (replace `[Your Full Name Here]`)
- Take screenshots for `proof/` folder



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


