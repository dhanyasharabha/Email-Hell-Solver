# Email Hell Solver

AI-powered email management assistant that connects to Gmail, sorts your emails, drafts replies to common messages, and identifies what's actually urgent.

## Stack
- **Gmail API** - Email fetching and management
- **Gemini AI** - Email analysis and reply generation
- **Flask** - Web interface
- **Python** - Backend logic

## Features
- 📧 Automated email processing and categorization
- 🤖 AI-powered email analysis using Gemini
- ⚡ Smart prioritization (Urgent/Normal/Low)
- ✍️ Automatic draft reply generation
- 🌐 Beautiful web dashboard
- ⏰ Scheduled processing
- 📊 Email statistics and insights

## Prerequisites
- Python 3.8 or higher
- Gmail account
- Google Cloud Project with Gmail API enabled
- Gemini API key

## Setup Instructions

### Phase 1: Project Setup

1. **Clone or download this project**
```bash
cd Email-Hell-Solver
```

2. **Create virtual environment**
```bash
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

### Phase 2: Google Cloud Setup (Already Completed)

You've already completed this! Make sure you have:
- ✅ Google Cloud Project created
- ✅ Gmail API enabled
- ✅ OAuth credentials downloaded as `credentials.json`

**Important:** Place your `credentials.json` file in the `config/` directory.

### Phase 3: Gemini API Key (Already Completed)

You've already obtained your Gemini API key and added it to `.env`!
https://aistudio.google.com/app/api-keys

### Phase 4: Environment Configuration

1. **Verify .env file exists** (should already be created)
```bash
# The .env file should contain:
GEMINI_API_KEY=your_actual_key_here
FLASK_SECRET_KEY=your_random_secret_key
FLASK_PORT=5000
EMAIL_CHECK_INTERVAL=3600
MAX_EMAILS_TO_FETCH=50
```

2. **Generate a Flask secret key** (optional but recommended)
```bash
python -c "import secrets; print(secrets.token_hex(32))"
# Copy the output and replace FLASK_SECRET_KEY in .env
```

### Phase 5: First Run

1. **Test the setup**
```bash
python test_setup.py
```

This will verify:
- ✅ All required Python packages are installed
- ✅ Environment variables are set
- ✅ Project structure is correct
- ✅ credentials.json exists

2. **Run the application**
```bash
python main.py
```

3. **First-time Gmail authentication**
- A browser window will open automatically
- Log in to your Google account
- Grant permissions to the app
- The token will be saved for future use

4. **Access the web interface**
- Open your browser to: http://localhost:5000
- Click "Process Emails Now"
- View your categorized emails!

## Usage

### Web Dashboard
1. Navigate to http://localhost:5000
2. Select time range (24 hours, 3 days, 1 week, etc.)
3. Click "Process Emails Now"
4. View categorized emails:
   - 🔴 **Urgent** - High priority, requires immediate attention
   - 🟡 **Normal** - Medium priority
   - 🟢 **Low** - Low priority, FYI
5. Click on any email to:
   - View detailed analysis
   - See key points and summary
   - Generate AI reply
   - Copy reply to clipboard

### Features in Detail

**Email Analysis includes:**
- Urgency score (1-10)
- Category (work, personal, promotional, etc.)
- Action needed (reply_required, action_item, fyi, none)
- Sentiment analysis
- Key points extraction
- Deadline detection
- Quick action suggestions

**Automatic Draft Creation:**
- Creates draft replies for urgent emails
- Professional tone
- Context-aware responses
- Saved directly to Gmail

## Project Structure
```
email-hell-solver/
├── src/
│   ├── __init__.py
│   ├── gmail_client.py      # Gmail API integration
│   ├── email_analyzer.py    # Gemini AI analysis
│   ├── email_processor.py   # Main processing logic
│   └── web_app.py          # Flask web interface
├── config/
│   ├── __init__.py
│   ├── settings.py         # Configuration
│   └── credentials.json    # Gmail OAuth credentials (you add this)
├── templates/
│   └── dashboard.html      # Web dashboard
├── static/                 # Static files (CSS, JS)
├── data/                   # Data storage
├── main.py                 # Application entry point
├── test_setup.py          # Setup verification
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
└── README.md             # This file
```

## Troubleshooting

### Gmail API Authentication Fails
- Ensure `credentials.json` is in the `config/` folder
- Check that Gmail API is enabled in Google Cloud Console
- Try deleting `config/token.pickle` and re-authenticating

### Gemini API Errors
- Verify API key is correct in `.env`
- Check API quotas and limits at https://makersuite.google.com
- Ensure you're using the correct model name

### No Emails Being Fetched
- Check the query string in fetch_emails
- Verify Gmail permissions are granted
- Try with a smaller date range

### Web Interface Not Loading
- Check Flask is running on the correct port
- Verify no other application is using port 5000
- Check browser console for errors

### Import Errors
```bash
# Make sure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

## Next Steps

### Enhancements you can add:
1. **Notifications** - Add Slack/Discord notifications for urgent emails
2. **Custom Rules** - Create custom categorization rules
3. **Auto-labeling** - Automatically label emails in Gmail
4. **Calendar Integration** - Auto-schedule meetings from emails
5. **Batch Operations** - Handle similar emails in bulk
6. **Learning** - Machine learning to improve over time

## Security Notes
- ⚠️ Keep your `.env` file secure and never commit it to git
- ⚠️ Monitor API usage to avoid hitting limits
- ⚠️ Review draft emails before sending
- ⚠️ Regularly review Gmail API permissions

## Support
If you encounter issues:
1. Run `python test_setup.py` to diagnose
2. Check the logs in `email_hell_solver.log`
3. Verify all API keys and credentials

## License
MIT License - Feel free to use and modify!

---

**Built with ❤️ using Gmail API, Gemini AI, and Flask**
