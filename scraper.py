"""Background scraping engine"""

import os
import time
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options as ChromeOptions
from webdriver_manager.chrome import ChromeDriverManager
import config


class ResultScraper:
    def __init__(self, start_reg, end_reg, notice_index, headless=True,
                 html_folder=None, progress_callback=None, log_callback=None, captcha_callback=None):
        self.start_reg = start_reg
        self.end_reg = end_reg
        self.notice_index = notice_index
        self.headless = headless
        self.html_folder = html_folder or config.HTML_FOLDER
        self.progress_callback = progress_callback
        self.log_callback = log_callback
        self.captcha_callback = captcha_callback
        
        self.driver: WebDriver | None = None
        self.wait: WebDriverWait | None = None
        self.short_wait: WebDriverWait | None = None
        self.running = False
        self.results = []
    
    def _setup_driver(self):
        """Setup Chrome driver"""
        options = ChromeOptions()
        if self.headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--disable-gpu')
        
        chromedriver_path = '/opt/homebrew/bin/chromedriver'
        if os.path.exists(chromedriver_path):
            service = Service(executable_path=chromedriver_path)
            self.driver = webdriver.Chrome(service=service, options=options)
        else:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
        
        self.wait = WebDriverWait(self.driver, 15)
        self.short_wait = WebDriverWait(self.driver, config.SUBMIT_LOCATOR_WAIT)
    
    def _navigate_to_form(self):
        """Navigate to result form"""
        driver = self.driver
        wait = self.wait
        short_wait = self.short_wait
        if driver is None or wait is None:
            raise RuntimeError("Driver not initialized")
        if short_wait is None:
            short_wait = wait

        driver.get(config.BASE_URL)
        
        # Click Engineering
        eng_btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Engineering')]"))
        )
        eng_btn.click()
        
        # Click Show for notice
        show_inputs = wait.until(
            EC.presence_of_all_elements_located((
                By.XPATH,
                "//a[contains(@href, 'show-results.php')]//input[@value='Show']"
            ))
        )
        
        if self.notice_index <= len(show_inputs):
            target = show_inputs[self.notice_index - 1]
            parent_link = target.find_element(By.XPATH, "./ancestor::a")
            parent_link.click()
            wait.until(
                EC.presence_of_element_located((
                    By.XPATH,
                    "//input[@placeholder='Enter Registration Number' or @name='regno']"
                ))
            )
            return True
        
        return False
    
    def _submit_form(self, reg_no, captcha):
        """Submit form with registration number and CAPTCHA"""
        driver = self.driver
        wait = self.wait
        short_wait = self.short_wait
        if driver is None or wait is None:
            raise RuntimeError("Driver not initialized")
        if short_wait is None:
            short_wait = wait

        # Find registration field
        reg_input = wait.until(
            EC.presence_of_element_located((
                By.XPATH,
                "//input[@placeholder='Enter Registration Number' or @name='regno']"
            ))
        )
        reg_input.clear()
        reg_input.send_keys(reg_no)
        
        # Find CAPTCHA field
        captcha_input = driver.find_element(
            By.XPATH,
            "//input[@placeholder='Security Code' or @name='captcha']"
        )
        captcha_input.clear()
        captcha_input.send_keys(captcha)
        
        # Click submit with resilient selectors; fallback to Enter key.
        submit_locators = [
            (By.XPATH, "//button[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'submit') ]"),
            (By.XPATH, "//button[@type='submit']"),
            (By.XPATH, "//input[@type='submit']"),
            (By.XPATH, "//button[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'search') ]"),
            (By.XPATH, "//button[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'view') ]"),
        ]

        submit_clicked = False
        for by, locator in submit_locators:
            try:
                submit_btn = short_wait.until(EC.element_to_be_clickable((by, locator)))
                submit_btn.click()
                submit_clicked = True
                break
            except TimeoutException:
                continue

        if not submit_clicked:
            captcha_input.send_keys(Keys.ENTER)

        time.sleep(config.POST_SUBMIT_WAIT)
    
    def _save_result(self, reg_no):
        """Save result HTML"""
        driver = self.driver
        if driver is None:
            raise RuntimeError("Driver not initialized")

        os.makedirs(self.html_folder, exist_ok=True)
        filepath = os.path.join(self.html_folder, f"{reg_no}.html")
        page_source = driver.page_source
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(page_source)
        
        # Check for errors
        if 'error in vrifying g-recaptcha' in page_source.lower():
            return 'captcha_error'
        elif reg_no in page_source:
            return 'success'
        else:
            return 'not_found'
    
    def run(self):
        """Run scraping process"""
        self.running = True
        self._setup_driver()
        
        try:
            start_num = int(self.start_reg)
            end_num = int(self.end_reg)
            all_regs = [str(i) for i in range(start_num, end_num + 1)]
            
            # Skip already scraped
            os.makedirs(self.html_folder, exist_ok=True)
            existing = {
                f.replace('.html', '')
                for f in os.listdir(self.html_folder)
                if os.path.exists(os.path.join(self.html_folder, f))
            }
            regs_to_process = [r for r in all_regs if r not in existing]
            
            total = len(regs_to_process)
            
            if self.log_callback:
                self.log_callback(f"Starting to process {total} students...")
            
            for i, reg_no in enumerate(regs_to_process, 1):
                if not self.running:
                    break
                
                if self.progress_callback:
                    self.progress_callback(i, total, f"Processing {reg_no}")
                
                # Fresh navigation
                self._navigate_to_form()
                
                # Get CAPTCHA (manual or auto)
                if self.captcha_callback:
                    wait = self.wait
                    if wait is None:
                        raise RuntimeError("Driver wait not initialized")

                    # Save CAPTCHA and wait for input
                    captcha_img = wait.until(
                        EC.presence_of_element_located((
                            By.XPATH,
                            "//img[contains(@src, 'captcha')]"
                        ))
                    )
                    captcha_path = "current_captcha.png"
                    captcha_img.screenshot(captcha_path)
                    
                    captcha = self.captcha_callback(captcha_path)
                    if captcha:
                        self._submit_form(reg_no, captcha)
                        status = self._save_result(reg_no)
                        self.results.append({
                            'reg_no': reg_no,
                            'status': status
                        })
                
                time.sleep(config.DELAY_BETWEEN_REQUESTS)
            
            return self.results
            
        finally:
            if self.driver:
                self.driver.quit()
    
    def stop(self):
        """Stop scraping"""
        self.running = False