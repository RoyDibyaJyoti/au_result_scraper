"""Configuration settings"""

BASE_URL = "https://results.andhrauniversity.edu.in"
START_REG_NO = "325106410001"
END_REG_NO = "325106410124"
RESULT_NOTICE_INDEX = 2

# Paths
OUTPUT_FOLDER = "results"
HTML_FOLDER = f"{OUTPUT_FOLDER}/html"
PDF_FOLDER = f"{OUTPUT_FOLDER}/pdf"

# Scraping
DELAY_BETWEEN_REQUESTS = 0.2
POST_SUBMIT_WAIT = 0.5
SUBMIT_LOCATOR_WAIT = 1.2
MAX_RETRIES = 3
HEADLESS_BROWSER = True  # Run Chrome in background

# CAPTCHA
USE_AUTO_CAPTCHA = False  # Set True to use 2Captcha service
TWOCAPTCHA_API_KEY = ""  # Your 2Captcha API key

# Data Extraction
EXTRACT_SUBJECTS = True
EXTRACT_GRADES = True
EXTRACT_GPA = True

# Analytics
GENERATE_CHARTS = True
EXPORT_EXCEL = True