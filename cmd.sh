# 1. Activate virtual environment
source au_result/bin/activate

# 2. Upgrade pip first (important!)
pip install --upgrade pip setuptools wheel

# 3. Install without opencv first (faster, skip if not using auto-CAPTCHA)
pip install selenium==4.15.0 \
    webdriver-manager==4.0.1 \
    beautifulsoup4==4.12.2 \
    requests==2.31.0 \
    pandas==2.1.4 \
    numpy==1.26.2 \
    Pillow==10.1.0 \
    reportlab==4.0.7 \
    fpdf2==2.7.6 \
    matplotlib==3.8.2 \
    seaborn==0.13.0 \
    python-dateutil==2.8.2 \
    tqdm==4.66.1 \
    urllib3==1.26.18

# 4. Optionally add opencv (only if using auto-CAPTCHA solving)
pip install opencv-python==4.8.1.78
pip install pytesseract==0.3.10

# 5. Verify installation
python -c "import tkinter; import pandas; import selenium; print('✓ All core packages installed!')"