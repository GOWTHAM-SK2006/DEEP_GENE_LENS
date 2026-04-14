import os
from datetime import datetime
from fpdf import FPDF
from backend.app.schemas.clinical import DiagnosticReport

class GenomicReportPDF(FPDF):
    def header(self):
        # Header with branding
        self.set_fill_color(13, 148, 136) # Teal-600
        self.rect(0, 0, 210, 40, 'F')
        
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 24)
        self.cell(0, 10, "OFFICIAL GENOMIC REPORT", ln=True, align='C')
        
        self.set_font("Helvetica", "", 10)
        self.cell(0, 8, "Deep GeneLens Diagnostic Platform | CLIA-Compliant Mock Rendering", ln=True, align='C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()} | Deep GeneLens Verification ID: {datetime.now().strftime('%Y%m%d%H%M%S')}", align='C')

    def add_section_header(self, title):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(13, 148, 136) # Teal-600
        self.cell(0, 10, title.upper(), border="B", ln=True)
        self.ln(4)

    def add_field(self, label, value):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(51, 65, 85) # Slate-700
        self.cell(45, 8, f"{label}:", ln=False)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(15, 23, 42) # Slate-900
        self.cell(0, 8, str(value), ln=True)

def generate_clinical_pdf(report: DiagnosticReport, metrics: dict) -> bytes:
    pdf = GenomicReportPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=20)

    # 1. Subject & Report Summary
    pdf.add_section_header("Report Overview")
    pdf.add_field("Report ID", report.report_id)
    pdf.add_field("Subject Identifier", f"SUBJ-{report.subject_id}")
    pdf.add_field("Date Generated", report.generated_at.strftime("%Y-%m-%d %H:%M:%S"))
    pdf.add_field("Clinical Status", "FINAL (CERTIFIED)")
    pdf.ln(6)

    # 2. Genomic Sequence Metrics
    pdf.add_section_header("Sequence Data Summary")
    pdf.add_field("Base Count", f"{metrics.get('length', 0):,} bp")
    pdf.add_field("GC Concentration", f"{metrics.get('gc_percent', 0):.2f}%")
    pdf.add_field("Data Source", metrics.get("source", "Direct Lab Input"))
    pdf.ln(6)

    # 3. Diagnostic Finding (The Core result)
    pdf.add_section_header("Primary Diagnostic Finding")
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(225, 29, 72) # Rose-600 for attention
    pdf.multi_cell(0, 8, report.primary_finding.upper())
    
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(51, 65, 85)
    pdf.cell(45, 8, "Confidence Score:", ln=False)
    
    # Confidence Color Coding
    if report.confidence_score > 0.7:
        pdf.set_text_color(190, 18, 60) # High Risk Red
    elif report.confidence_score > 0.3:
        pdf.set_text_color(217, 119, 6) # Moderate Risk Amber
    else:
        pdf.set_text_color(5, 150, 105) # Low Risk Green
        
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 8, f"{report.confidence_score*100:.1f}%", ln=True)
    pdf.ln(4)

    # 4. Detected Genomic Markers
    pdf.add_section_header("Detailed Variant Findings")
    if not report.findings:
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 8, "No significant categorical markers detected.", ln=True)
    else:
        for f in report.findings:
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(0, 0, 0)
            pdf.cell(50, 8, f"Pattern: {f.marker}", ln=False)
            pdf.set_font("Helvetica", "I", 9)
            pdf.set_text_color(100, 116, 139)
            pdf.cell(0, 8, f"({f.significance} Significance)", ln=True)
            
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(51, 65, 85)
            pdf.multi_cell(0, 6, f.description)
            pdf.ln(2)

    # 5. Interpretation & Recommendations
    pdf.add_section_header("Clinical Interpretation")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(0, 6, report.clinical_interpretation)
    pdf.ln(6)

    # 6. Disclaimer
    pdf.set_fill_color(248, 250, 252)
    pdf.rect(10, pdf.get_y(), 190, 40, 'F')
    pdf.set_y(pdf.get_y() + 5)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(225, 29, 72)
    pdf.cell(0, 5, "IMPORTANT CLINICAL DISCLAIMER", ln=True, align='C')
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(51, 65, 85)
    pdf.multi_cell(0, 4, f"{report.disclaimer}\nModel: {report.model_version}\nThis report is for informational purposes only. No medical decisions should be made based on these toy results.")

    return pdf.output()
