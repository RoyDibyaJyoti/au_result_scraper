"""Extract structured data from result HTML"""

from bs4 import BeautifulSoup
import re
from datetime import datetime


class ResultDataExtractor:
    def __init__(self, html_content):
        self.soup = BeautifulSoup(html_content, 'html.parser')
        self.data = {}
    
    def extract_all(self):
        """Extract all available data"""
        self.data = {
            'registration_number': self._extract_reg_no(),
            'abc_id': self._extract_abc_id(),
            'name': self._extract_name(),
            'course': self._extract_course(),
            'semester': self._extract_semester(),
            'subjects': self._extract_subjects(),
            'gpa': self._extract_gpa(),
            'cgpa': self._extract_cgpa(),
            'remark': self._extract_remark(),
            'revaluation_info': self._extract_revaluation(),
            'extraction_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        return self.data

    def _extract_labeled_value(self, label_keywords):
        """Extract value from 2-column label/value rows using th/td cells."""
        try:
            keywords = [k.lower() for k in label_keywords]
            for row in self.soup.find_all('tr'):
                cells = row.find_all(['th', 'td'])
                if len(cells) < 2:
                    continue

                label = cells[0].get_text(' ', strip=True).lower()
                if any(keyword in label for keyword in keywords):
                    value = cells[1].get_text(' ', strip=True)
                    return value.lstrip(':').strip() or None
        except:
            pass
        return None
    
    def _extract_reg_no(self):
        """Extract registration number"""
        return self._extract_labeled_value(['regd. no', 'registration no'])
    
    def _extract_abc_id(self):
        """Extract ABC ID"""
        return self._extract_labeled_value(['abc id'])
    
    def _extract_name(self):
        """Extract student name"""
        return self._extract_labeled_value(['name'])
    
    def _extract_course(self):
        """Extract course name"""
        return self._extract_labeled_value(['course'])
    
    def _extract_semester(self):
        """Extract semester"""
        return self._extract_labeled_value(['semester'])
    
    def _extract_subjects(self):
        """Extract all subjects with grades"""
        subjects = []
        try:
            # Find the marks table
            tables = self.soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all('td')
                    if len(cells) >= 5:
                        # Check if this row has subject data
                        try:
                            s_no = cells[0].get_text().strip()
                            if s_no.isdigit():
                                subject = {
                                    'serial': int(s_no),
                                    'paper_name': cells[1].get_text().strip(),
                                    'grade': cells[3].get_text().strip(),
                                    'points': cells[4].get_text().strip()
                                }
                                subjects.append(subject)
                        except:
                            continue
        except:
            pass
        return subjects
    
    def _extract_gpa(self):
        """Extract semester GPA"""
        try:
            text = self.soup.get_text(' ', strip=True)
            match = re.search(
                r"Semester Grade Point Average\s*([0-9]+(?:\.[0-9]+)?)",
                text,
                re.IGNORECASE,
            )
            if match:
                return float(match.group(1))

            pair = re.search(
                r"Semester Grade Point Average\s*Cumulative Grade Point Average\s*([0-9]+(?:\.[0-9]+)?)\s*([0-9]+(?:\.[0-9]+)?)",
                text,
                re.IGNORECASE,
            )
            if pair:
                return float(pair.group(1))
        except:
            pass
        return None
    
    def _extract_cgpa(self):
        """Extract cumulative GPA"""
        try:
            text = self.soup.get_text(' ', strip=True)
            match = re.search(
                r"Cumulative Grade Point Average\s*([0-9]+(?:\.[0-9]+)?)",
                text,
                re.IGNORECASE,
            )
            if match:
                return float(match.group(1))

            pair = re.search(
                r"Semester Grade Point Average\s*Cumulative Grade Point Average\s*([0-9]+(?:\.[0-9]+)?)\s*([0-9]+(?:\.[0-9]+)?)",
                text,
                re.IGNORECASE,
            )
            if pair:
                return float(pair.group(2))
        except:
            pass
        return None
    
    def _extract_remark(self):
        """Extract remark (PASSED/FAILED)"""
        return self._extract_labeled_value(['remarks', 'remark'])
    
    def _extract_revaluation(self):
        """Extract revaluation details"""
        reval = {}
        try:
            for row in self.soup.find_all('tr'):
                cells = row.find_all('td')
                if len(cells) >= 3:
                    if 'Apply Revaluation' in cells[0].get_text():
                        reval['fee'] = cells[1].get_text().strip()
                        reval['last_date'] = cells[2].get_text().strip()
        except:
            pass
        return reval


def extract_from_html_file(html_file):
    """Extract data from HTML file"""
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    extractor = ResultDataExtractor(html_content)
    return extractor.extract_all()