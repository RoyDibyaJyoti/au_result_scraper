# AU Result Scraper (Andhra University)

A desktop app to scrape Andhra University result pages, save HTML result pages, extract structured student data, generate individual PDF marksheets, and run analytics.

## What This Project Does

- Scrapes AU result pages for a registration number range.
- Supports manual CAPTCHA entry in-app.
- Saves raw result HTML files.
- Extracts fields like registration number, name, course, semester, subjects, GPA/CGPA, remarks.
- Builds a structured CSV from scraped HTML.
- Generates:
  - Individual PDF marksheets
  - Combined summary Excel/CSV
  - Optional merged PDF (if `pypdf` is installed)
- Runs analytics and saves charts + summary JSON.

## Main Features

- Tkinter-based GUI (dark/light themes).
- Notice-based result grouping:
  - Example: `results/1-2 Regular Students/`
- Stats tab with quick metrics from current data.
- Faster browser flow with configurable delays.
- Backward compatibility for older HTML path (`results/html`).

## Tech Stack

- Python 3.11
- Selenium + webdriver-manager
- BeautifulSoup4
- pandas, numpy, openpyxl
- reportlab / fpdf2
- matplotlib / seaborn
- Tkinter (built-in)

## Project Structure

- `main.py`: GUI app and orchestration
- `scraper.py`: Selenium scraper engine
- `data_extractor.py`: HTML -> structured data extraction
- `pdf_generator.py`: PDF generation
- `analytics.py`: chart and summary generation
- `config.py`: base URL, timing, and app settings
- `requirements.txt`: dependencies

Outputs are stored under `results/`:

- `results/<Notice Name>/data.csv`
- `results/<Notice Name>/html/*.html`
- `results/<Notice Name>/PDFs/*.pdf`
- `results/<Notice Name>/analytics/*`
- `results/<Notice Name>/All_Results_Summary.xlsx` (or `.csv` fallback)
- `results/<Notice Name>/All_Marksheets_Combined.pdf` (optional)

## Setup

### 1. Create and activate virtual environment

Recommended (project currently uses `au_result`):

```bash
python3.11 -m venv au_result
source au_result/bin/activate
```

If `python3.11` is not available, use your available Python 3.x:

```bash
python3 -m venv au_result
source au_result/bin/activate
```

### 2. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## How To Use

1. Enter start and end registration numbers.
2. Enter notice index.
3. Click **START SCRAPING**.
4. Solve CAPTCHA when prompted in the CAPTCHA tab.
5. After scraping:
   - Click **Generate PDFs**
   - Click **Run Analytics**

## Important Notes

- `0 results processed` can still appear when no *new* HTML files are scraped.
- Even then, CSV/PDF/analytics can still be generated from existing HTML files in selected range.
- The app supports both:
  - New notice-based folders (`results/<Notice>/html`)
  - Legacy folder (`results/html`)

## Configuration

Edit `config.py`:

- `START_REG_NO`, `END_REG_NO`, `RESULT_NOTICE_INDEX`
- `DELAY_BETWEEN_REQUESTS`
- `POST_SUBMIT_WAIT`
- `SUBMIT_LOCATOR_WAIT`
- `HEADLESS_BROWSER`

## Troubleshooting

### 1) `No module named 'openpyxl'`

Install in the same environment used to run app:

```bash
pip install openpyxl
```

(`requirements.txt` already includes openpyxl now.)

### 2) Tkinter errors (`_tkinter` missing)

Use a Python build with Tk support (common on macOS system Python or Homebrew Python with tkinter package).

### 3) PDF merge not available

Install optional package:

```bash
pip install pypdf
```

### 4) No statistics shown

Ensure a valid `data.csv` exists in your active results folder by running scrape/build first.

## Verification (Optional)

```bash
bash verify.sh
```

## License

This project currently has no explicit license file.
