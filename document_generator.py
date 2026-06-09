from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from datetime import datetime
from io import BytesIO
import os

# ==========================================
# SAAF DOCUMENT GENERATION
# ==========================================

def generate_saaf_document(saaf_data, year, location):
    """
    Generate SAAF form as Word document matching government form layout
    """
    doc = Document()
    
    # Set up document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    
    # Header
    add_saaf_header(doc, location, year)
    
    # Main Table
    add_saaf_table(doc, saaf_data)
    
    # Footer with certification
    add_saaf_footer(doc, location, year)
    
    # Save to BytesIO and return
    doc_file = BytesIO()
    doc.save(doc_file)
    doc_file.seek(0)
    
    return doc_file

def add_saaf_header(doc, location, year):
    """Add header section to SAAF document"""
    
    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("STATEMENT OF ACCOUNTABILITY FOR ACCOUNTABLE FORMS")
    run.bold = True
    run.font.size = Pt(12)
    
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run(f"WITHOUT MONEY VALUE - As of December 31, {year}")
    run.font.size = Pt(10)
    
    # Officer Information Table
    info_table = doc.add_table(rows=3, cols=2)
    info_table.style = 'Light Grid Accent 1'
    
    # Row 1: Accountable Officer
    info_table.cell(0, 0).text = "Accountable Officer:"
    info_table.cell(0, 1).text = "[Leave blank for manual entry]"
    
    # Row 2: Designation
    info_table.cell(1, 0).text = "Designation:"
    info_table.cell(1, 1).text = "[Leave blank for manual entry]"
    
    # Row 3: Agency
    info_table.cell(2, 0).text = "Agency:"
    info_table.cell(2, 1).text = f"Municipality/City: {location}"
    
    doc.add_paragraph()

def add_saaf_table(doc, saaf_data):
    """Add main SAAF data table"""
    
    # Create table with columns: Form Type, Balance Range, Received Range, Issued Range, Checks Range, Address Range
    table = doc.add_table(rows=1, cols=8)
    table.style = 'Light Grid Accent 1'
    
    # Header row
    header_cells = table.rows[0].cells
    headers = [
        "Name of Forms",
        "Balance (From-To)",
        "Qty",
        "Received (From-To)",
        "Qty",
        "Issued (From-To)",
        "Qty",
        "Balance of Accountability"
    ]
    
    for i, header in enumerate(headers):
        header_cells[i].text = header
        # Bold header
        for paragraph in header_cells[i].paragraphs:
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(9)
    
    # Add data rows
    if saaf_data:
        for entry in saaf_data:
            row_cells = table.add_row().cells
            
            row_cells[0].text = entry.get('formType', '')
            row_cells[1].text = f"{entry.get('balanceFrom', '')}-{entry.get('balanceTo', '')}"
            row_cells[2].text = str(entry.get('balanceQty', ''))
            row_cells[3].text = f"{entry.get('receivedFrom', '')}-{entry.get('receivedTo', '')}"
            row_cells[4].text = str(entry.get('receivedQty', ''))
            row_cells[5].text = f"{entry.get('issuedFrom', '')}-{entry.get('issuedTo', '')}"
            row_cells[6].text = str(entry.get('issuedQty', ''))
            row_cells[7].text = str(entry.get('balanceOfAccountability', ''))
    
    # Add total row
    total_row = table.add_row()
    total_cells = total_row.cells
    total_cells[0].text = "TOTAL"
    total_cells[0].paragraphs[0].runs[0].bold = True
    
    # Calculate totals
    total_balance_qty = sum(int(e.get('balanceQty', 0)) for e in saaf_data) if saaf_data else 0
    total_received_qty = sum(int(e.get('receivedQty', 0)) for e in saaf_data) if saaf_data else 0
    total_issued_qty = sum(int(e.get('issuedQty', 0)) for e in saaf_data) if saaf_data else 0
    
    total_cells[2].text = str(total_balance_qty)
    total_cells[4].text = str(total_received_qty)
    total_cells[6].text = str(total_issued_qty)

def add_saaf_footer(doc, location, year):
    """Add footer with certification section"""
    
    doc.add_paragraph()
    
    cert_para = doc.add_paragraph()
    cert_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cert_para.add_run("I HEREBY CERTIFY that the above Statement of Accountable Forms Without Money Value is true and correct.")
    run.font.size = Pt(9)
    run.italic = True
    
    doc.add_paragraph()
    
    # Signature block table
    sig_table = doc.add_table(rows=3, cols=2)
    sig_table.style = 'Light Grid Accent 1'
    
    # Left side - Accountable Officer
    sig_table.cell(0, 0).text = "[Signature]\nAccountable Officer"
    sig_table.cell(1, 0).text = "[Printed Name]\n[Position]"
    sig_table.cell(2, 0).text = "[Date]"
    
    # Right side - Auditor
    sig_table.cell(0, 1).text = "[Signature]\nAuditor/Examiner"
    sig_table.cell(1, 1).text = "[Printed Name]\n[Position]"
    sig_table.cell(2, 1).text = "[Date]"

# ==========================================
# 74A DOCUMENT GENERATION
# ==========================================

def generate_74a_document(data_74a, year, location):
    """
    Generate 74A form as Word document matching government form layout
    """
    doc = Document()
    
    # Set up document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    
    # Header
    add_74a_header(doc, location, year)
    
    # Main Table
    add_74a_table(doc, data_74a, year)
    
    # Footer
    add_74a_footer(doc, location, year)
    
    # Save to BytesIO and return
    doc_file = BytesIO()
    doc.save(doc_file)
    doc_file.seek(0)
    
    return doc_file

def add_74a_header(doc, location, year):
    """Add header section to 74A document"""
    
    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("STATEMENT OF ACCOUNTABILITY")
    run.bold = True
    run.font.size = Pt(12)
    
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run(f"For the Year Ended December 31, {year}")
    run.font.size = Pt(10)
    
    # Officer Information
    info_para = doc.add_paragraph()
    info_para.add_run("Accountable Officer: ").bold = True
    info_para.add_run("[Leave blank for manual entry]")
    
    info_para = doc.add_paragraph()
    info_para.add_run("Agency/Station: ").bold = True
    info_para.add_run(f"{location}")
    
    doc.add_paragraph()

def add_74a_table(doc, data_74a, year):
    """Add main 74A data table with monthly breakdown"""
    
    # Create table: Month, Cash in Local Treasury GL, GF, TT, TOTAL
    table = doc.add_table(rows=1, cols=5)
    table.style = 'Light Grid Accent 1'
    
    # Header row
    header_cells = table.rows[0].cells
    headers = [
        "Nature of Funds",
        "Cash in Local Treasury (GL)",
        "Cash in Local Treasury (GF)",
        "Cash in Local Treasury (TT)",
        "TOTAL"
    ]
    
    for i, header in enumerate(headers):
        header_cells[i].text = header
        # Bold header and set font size
        for paragraph in header_cells[i].paragraphs:
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(9)
    
    # Months
    months = [
        "BALANCE OF LAST EXAMINATION",
        "January 1-31",
        "February 1-28/29",
        "March 1-31",
        "April 1-30",
        "May 1-31",
        "June 1-30",
        "July 1-31",
        "August 1-31",
        "September 1-30",
        "October 1-31",
        "November 1-30",
        "December 1-31",
        "TOTAL DEBIT TO ACCOUNTABILITY"
    ]
    
    # Create dictionary for quick lookup of monthly data
    data_dict = {}
    if data_74a:
        for entry in data_74a:
            month = entry.get('month', '')
            data_dict[month] = entry.get('cashInLocalTreasuryGF', 0)
    
    # Add data rows
    for month in months:
        row_cells = table.add_row().cells
        row_cells[0].text = month
        
        if month != "TOTAL DEBIT TO ACCOUNTABILITY":
            # Get data for this month
            amount = data_dict.get(month, 0)
            row_cells[2].text = f"₱ {float(amount):,.2f}"
            row_cells[4].text = f"₱ {float(amount):,.2f}"
        else:
            # Calculate totals
            total = sum(data_dict.values())
            row_cells[4].text = f"₱ {float(total):,.2f}"
            # Bold total row
            for cell in row_cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.bold = True

def add_74a_footer(doc, location, year):
    """Add footer with certification and signature block"""
    
    doc.add_paragraph()
    
    # Instructions
    instructions = doc.add_paragraph()
    instructions.add_run("INSTRUCTIONS:").bold = True
    doc.add_paragraph("1. This form will be used for the examination of all cash accountable officers.")
    doc.add_paragraph("2. Before proceeding to conduct an examination, the examiner should thoroughly familiarize himself with the revised manual.")
    doc.add_paragraph("3. The six (6) columns on the face hereof are left blank to meet all fund requirements.")
    
    doc.add_paragraph()
    
    # Certification
    cert_para = doc.add_paragraph()
    cert_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cert_para.add_run("I HEREBY CERTIFY that my accountability for the above funds of the Municipality/City of __________ at the time of\n")
    run.font.size = Pt(9)
    run = cert_para.add_run("examination on __________ is correctly stated above totaling ₱__________.")
    run.font.size = Pt(9)
    
    doc.add_paragraph()
    
    # Signature block table
    sig_table = doc.add_table(rows=3, cols=2)
    sig_table.style = 'Light Grid Accent 1'
    
    # Set column widths
    for row in sig_table.rows:
        row.cells[0].width = Inches(3)
        row.cells[1].width = Inches(3)
    
    # Left column
    sig_table.cell(0, 0).text = "[Signature]\nAccountable Officer"
    sig_table.cell(1, 0).text = "[Printed Name]\n[Position/Designation]"
    sig_table.cell(2, 0).text = "[Date]"
    
    # Right column
    sig_table.cell(0, 1).text = "[Signature]\nAuditor/Examiner"
    sig_table.cell(1, 1).text = "[Printed Name]\n[Position]"
    sig_table.cell(2, 1).text = "[Date]"
    
    # Remarks section
    doc.add_paragraph()
    remarks = doc.add_paragraph()
    remarks.add_run("REMARKS:").bold = True
    doc.add_paragraph("Balance of Accountability/Inventory of cash on hand as of examination date was deposited as shown above.")

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def set_cell_background(cell, fill):
    """Set cell background color"""
    shading_elm = OxmlElement('w:shd')
    shading_elm.set(qn('w:fill'), fill)
    cell._element.get_or_add_tcPr().append(shading_elm)
