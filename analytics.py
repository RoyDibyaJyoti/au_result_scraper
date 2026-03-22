"""Data analysis and visualization"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json
import os
from datetime import datetime


class ResultAnalytics:
    def __init__(self, data_file="results/data.csv"):
        self.data_file = data_file
        self.df = None
        self.output_folder = "results/analytics"
        os.makedirs(self.output_folder, exist_ok=True)
    
    def load_data(self):
        """Load extracted data from CSV"""
        if os.path.exists(self.data_file):
            self.df = pd.read_csv(self.data_file)
            print(f"✓ Loaded {len(self.df)} records")
            return True
        return False
    
    def generate_all_analytics(self):
        """Generate all analytics"""
        if self.df is None or self.df.empty:
            print("✗ No data to analyze")
            return
        
        print("\n📊 Generating Analytics...")
        
        # Basic statistics
        self._basic_stats()
        
        # Grade distribution
        self._grade_distribution()
        
        # GPA analysis
        self._gpa_analysis()
        
        # Subject-wise analysis
        self._subject_analysis()
        
        # Performance categories
        self._performance_categories()
        
        # Save summary JSON
        self._save_summary()
        
        print("✓ All analytics generated!")
    
    def _basic_stats(self):
        """Generate basic statistics"""
        total = len(self.df)
        passed = len(self.df[self.df['remark'].str.contains('PASSED', na=False)])
        failed = total - passed
        pass_percentage = (passed / total * 100) if total > 0 else 0
        
        stats = {
            'total_students': total,
            'passed': passed,
            'failed': failed,
            'pass_percentage': round(pass_percentage, 2)
        }
        
        print(f"\n📈 Basic Statistics:")
        print(f"  Total Students: {total}")
        print(f"  Passed: {passed}")
        print(f"  Failed: {failed}")
        print(f"  Pass %: {pass_percentage:.2f}%")
        
        return stats
    
    def _grade_distribution(self):
        """Analyze grade distribution"""
        # Flatten all grades
        all_grades = []
        for idx, row in self.df.iterrows():
            if 'subjects' in row and pd.notna(row['subjects']):
                try:
                    import ast
                    subjects = ast.literal_eval(row['subjects'])
                    for subj in subjects:
                        if 'grade' in subj:
                            all_grades.append(subj['grade'])
                except:
                    pass
        
        if not all_grades:
            return
        
        # Count grades
        grade_counts = pd.Series(all_grades).value_counts().sort_index()
        
        # Plot
        plt.figure(figsize=(10, 6))
        grade_counts.plot(kind='bar', color='skyblue', edgecolor='navy')
        plt.title('Grade Distribution Across All Students', fontsize=14, fontweight='bold')
        plt.xlabel('Grade')
        plt.ylabel('Number of Occurrences')
        plt.xticks(rotation=0)
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        plt.savefig(f"{self.output_folder}/grade_distribution.png", dpi=300)
        plt.close()
        
        print("✓ Grade distribution chart saved")
    
    def _gpa_analysis(self):
        """Analyze GPA distribution"""
        if 'gpa' not in self.df.columns:
            return
        
        gpa_data = self.df['gpa'].dropna()
        
        if len(gpa_data) == 0:
            return
        
        # Statistics
        mean_gpa = gpa_data.mean()
        median_gpa = gpa_data.median()
        std_gpa = gpa_data.std()
        
        print(f"\n📊 GPA Analysis:")
        print(f"  Mean GPA: {mean_gpa:.2f}")
        print(f"  Median GPA: {median_gpa:.2f}")
        print(f"  Std Deviation: {std_gpa:.2f}")
        
        # Plot histogram
        plt.figure(figsize=(10, 6))
        plt.hist(gpa_data, bins=10, edgecolor='black', alpha=0.7, color='lightgreen')
        plt.axvline(mean_gpa, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_gpa:.2f}')
        plt.title('GPA Distribution', fontsize=14, fontweight='bold')
        plt.xlabel('GPA')
        plt.ylabel('Number of Students')
        plt.legend()
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        plt.savefig(f"{self.output_folder}/gpa_distribution.png", dpi=300)
        plt.close()
        
        print("✓ GPA distribution chart saved")
    
    def _subject_analysis(self):
        """Analyze subject-wise performance"""
        # This requires parsing subjects from each student
        subject_grades = {}
        
        for idx, row in self.df.iterrows():
            if 'subjects' in row and pd.notna(row['subjects']):
                try:
                    import ast
                    subjects = ast.literal_eval(row['subjects'])
                    for subj in subjects:
                        name = subj.get('paper_name', '')
                        grade = subj.get('grade', '')
                        if name and grade:
                            if name not in subject_grades:
                                subject_grades[name] = []
                            subject_grades[name].append(grade)
                except:
                    pass
        
        if not subject_grades:
            return
        
        # Calculate average grade points per subject
        grade_to_points = {'O': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C': 5, 'P': 4, 'F': 0}
        
        subject_avg = {}
        for subject, grades in subject_grades.items():
            points = [grade_to_points.get(g, 0) for g in grades]
            subject_avg[subject] = sum(points) / len(points) if points else 0
        
        # Sort by average
        sorted_subjects = sorted(subject_avg.items(), key=lambda x: x[1], reverse=True)
        
        # Plot top 10 subjects
        top_subjects = sorted_subjects[:10]
        names = [s[0][:30] for s in top_subjects]  # Truncate long names
        avgs = [s[1] for s in top_subjects]
        
        plt.figure(figsize=(12, 6))
        plt.barh(names, avgs, color='coral', edgecolor='darkred')
        plt.title('Top 10 Best Performing Subjects (Average Points)', fontsize=14, fontweight='bold')
        plt.xlabel('Average Grade Points')
        plt.xlim(0, 10)
        plt.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        plt.savefig(f"{self.output_folder}/subject_performance.png", dpi=300)
        plt.close()
        
        print("✓ Subject analysis chart saved")
    
    def _performance_categories(self):
        """Categorize students by performance"""
        if 'gpa' not in self.df.columns:
            return
        
        def categorize(gpa):
            if pd.isna(gpa):
                return 'Unknown'
            elif gpa >= 9:
                return 'Outstanding (9-10)'
            elif gpa >= 8:
                return 'Excellent (8-9)'
            elif gpa >= 7:
                return 'Very Good (7-8)'
            elif gpa >= 6:
                return 'Good (6-7)'
            elif gpa >= 5:
                return 'Average (5-6)'
            else:
                return 'Below Average (<5)'
        
        self.df['performance_category'] = self.df['gpa'].apply(categorize)
        
        category_counts = self.df['performance_category'].value_counts()
        
        # Plot pie chart
        plt.figure(figsize=(10, 8))
        category_counts.plot(kind='pie', autopct='%1.1f%%', startangle=90, 
                           colors=plt.cm.Pastel1.colors)
        plt.title('Student Performance Categories', fontsize=14, fontweight='bold')
        plt.ylabel('')
        plt.tight_layout()
        plt.savefig(f"{self.output_folder}/performance_categories.png", dpi=300)
        plt.close()
        
        print("✓ Performance categories chart saved")
    
    def _save_summary(self):
        """Save analytics summary as JSON"""
        summary = {
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_students': len(self.df),
            'average_gpa': float(self.df['gpa'].mean()) if 'gpa' in self.df.columns else None,
            'pass_percentage': float((self.df['remark'].str.contains('PASSED').sum() / len(self.df) * 100)) if 'remark' in self.df.columns else None
        }
        
        with open(f"{self.output_folder}/summary.json", 'w') as f:
            json.dump(summary, f, indent=2)
        
        print("✓ Summary saved as JSON")