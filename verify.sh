# Test all imports
python -c "
import tkinter
import pandas as pd
import numpy as np
from selenium import webdriver
from bs4 import BeautifulSoup
from reportlab.lib.pagesizes import A4
import matplotlib.pyplot as plt
print('✓ All packages imported successfully!')
print(f'  - Tk: {tkinter.TkVersion}')
print(f'  - Pandas: {pd.__version__}')
print(f'  - NumPy: {np.__version__}')
print(f'  - Selenium: {webdriver.__version__}')
"