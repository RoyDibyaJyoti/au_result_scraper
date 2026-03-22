"""Generate PDF marksheets"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os


class MarksheetPDFGenerator:
    def __init__(self, output_folder="results/pdf"):
        self.output_folder = output_folder
        os.makedirs(output_folder, exist_ok=True)
        self.styles = getSampleStyleSheet()
    
    def generate(self, data, filename=None):
        """Generate PDF marksheet"""
        if not filename:
            filename = f"{data['registration_number']}_marksMemo.pdf"
        
        filepath = os.path.join(self.output_folder, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4,
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=72)
        
        elements = []
        
        # Header
        elements.append(self._create_header())
        elements.append(Spacer(1, 0.3*inch))
        
        # Exam title
        elements.append(self._create_exam_title(data))
        elements.append(Spacer(1, 0.3*inch))
        
        # Student details
        elements.append(self._create_student_table(data))
        elements.append(Spacer(1, 0.3*inch))
        
        # Marks table
        elements.append(self._create_marks_table(data))
        elements.append(Spacer(1, 0.3*inch))
        
        # GPA and remarks
        elements.append(self._create_gpa_table(data))
        elements.append(Spacer(1, 0.3*inch))
        
        # Revaluation info
        elements.append(self._create_revaluation_table(data))
        elements.append(Spacer(1, 0.2*inch))
        
        # Footer note
        elements.extend(self._create_footer())
        
        # Build PDF
        doc.build(elements)
        return filepath
    
    def _create_header(self):
        """Create university header"""
        styles = self.styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            alignment=1,  # Center
            spaceAfter=12
        )
        
        return Paragraph("ANDHRA UNIVERSITY", title_style)
    
    def _create_exam_title(self, data):
        """Create exam title"""
        # Extract title from HTML or use default
        title = "Examination Results"
        if 'semester' in data and data['semester']:
            title = f"{data['semester']} {title}"
        
        style = ParagraphStyle(
            'ExamTitle',
            fontSize=12,
            alignment=1,
            spaceAfter=10
        )
        return Paragraph(title, style)
    
    def _create_student_table(self, data):
        """Create student details table"""
        details = [
            ['Registration Number', ':', data.get('registration_number', 'N/A')],
            ['ABC ID', ':', data.get('abc_id', 'N/A')],
            ['Name', ':', data.get('name', 'N/A')],
            ['Course', ':', data.get('course', 'N/A')],
            ['Semester', ':', data.get('semester', 'N/A')],
        ]
        
        table = Table(details, colWidths=[2*inch, 0.3*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.white),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (2, 0), (2, -1), 'LEFT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        return table
    
    def _create_marks_table(self, data):
        """Create subjects and marks table"""
        subjects = data.get('subjects', [])
        
        # Table header
        table_data = [['S.No', 'Paper Name', 'Grade', 'Points']]
        
        # Add subjects
        for subj in subjects:
            table_data.append([
                str(subj.get('serial', '')),
                subj.get('paper_name', ''),
                subj.get('grade', ''),
                subj.get('points', '')
            ])
        
        # Create table
        table = Table(table_data, colWidths=[0.5*inch, 3.5*inch, 1*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        return table
    
    def _create_gpa_table(self, data):
        """Create GPA and remarks table"""
        gpa = data.get('gpa', 'N/A')
        cgpa = data.get('cgpa', 'N/A')
        remark = data.get('remark', 'N/A')
        
        details = [
            ['Semester GPA', ':', str(gpa)],
            ['Cumulative GPA', ':', str(cgpa)],
            ['Result', ':', remark],
        ]
        
        table = Table(details, colWidths=[2*inch, 0.3*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        return table
    
    def _create_revaluation_table(self, data):
        """Create revaluation info table"""
        reval = data.get('revaluation_info', {})
        
        if not reval:
            return Paragraph("", self.styles['Normal'])
        
        details = [
            ['Revaluation Fee', ':', reval.get('fee', 'N/A')],
            ['Last Date', ':', reval.get('last_date', 'N/A')],
        ]
        
        table = Table(details, colWidths=[2*inch, 0.3*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.white),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        
        return table
    
    def _create_footer(self):
        """Create footer notes"""
        notes = [
            "1. This is Electronically Generated Marks Memo.",
            "2. Minimum of 'P' Grade in Theory for Qualifying of Exam.",
            "3. Consolidated Marks List (CMM) and Original Degree (OD) can be Obtained from Controller of Examinations Office."
        ]
        
        style = ParagraphStyle(
            'FooterNote',
            fontSize=7,
            textColor=colors.grey
        )
        
        elements = []
        for note in notes:
            elements.append(Paragraph(note, style))
            elements.append(Spacer(1, 4))
        
        return elements