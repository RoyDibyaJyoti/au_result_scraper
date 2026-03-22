"""CAPTCHA solver using OCR or 2Captcha API"""

import requests
import base64
import time
import pytesseract
from PIL import Image
import cv2
import numpy as np
from config import TWOCAPTCHA_API_KEY, USE_AUTO_CAPTCHA


class CaptchaSolver:
    def __init__(self):
        self.api_key = TWOCAPTCHA_API_KEY
        self.use_service = USE_AUTO_CAPTCHA and bool(self.api_key)
    
    def solve(self, captcha_image_path):
        """Solve CAPTCHA - returns solution string"""
        if self.use_service:
            return self._solve_with_2captcha(captcha_image_path)
        else:
            return self._solve_with_ocr(captcha_image_path)
    
    def _solve_with_2captcha(self, image_path):
        """Solve using 2Captcha API"""
        try:
            # Read and encode image
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode()
            
            # Send to 2Captcha
            response = requests.post(
                'https://2captcha.com/in.php',
                data={
                    'key': self.api_key,
                    'method': 'base64',
                    'body': image_data,
                    'json': 1
                }
            )
            
            result = response.json()
            if result.get('status') != 1:
                return None
            
            captcha_id = result.get('request')
            
            # Poll for result
            for _ in range(20):  # Wait up to 60 seconds
                time.sleep(3)
                res = requests.get(
                    f'https://2captcha.com/res.php?key={self.api_key}&action=get&id={captcha_id}&json=1'
                )
                data = res.json()
                if data.get('status') == 1:
                    return data.get('request')
            
            return None
            
        except Exception as e:
            print(f"  ✗ 2Captcha error: {e}")
            return None
    
    def _solve_with_ocr(self, image_path):
        """Solve using Tesseract OCR (basic, not very accurate)"""
        try:
            # Load image
            img = cv2.imread(image_path)
            
            # Preprocess
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
            
            # Convert to PIL
            pil_img = Image.fromarray(gray)
            
            # Extract text
            text = pytesseract.image_to_string(
                pil_img, 
                config='--psm 8 -c tessedit_char_whitelist=0123456789'
            )
            
            return text.strip() if text.strip() else None
            
        except Exception as e:
            print(f"  ✗ OCR error: {e}")
            return None


# Note: For best results, use 2Captcha service
# Sign up at: https://2captcha.com/
# Cost: ~$1-3 per 1000 CAPTCHAs