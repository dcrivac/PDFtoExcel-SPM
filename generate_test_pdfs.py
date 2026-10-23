#!/usr/bin/env python3
"""
Test PDF Generator for PDFtoExcel App
======================================

Generates sample PDFs with various table structures for testing the PDFtoExcel application.

Requirements:
    pip install reportlab

Usage:
    python3 generate_test_pdfs.py

This will create a 'test_pdfs/' directory with various test PDF files.
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.pdfgen import canvas
from datetime import datetime, timedelta
import os
import random


def create_output_directory():
    """Create the output directory for test PDFs"""
    output_dir = "test_pdfs"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    return output_dir


def generate_simple_table_pdf(output_dir):
    """Generate a PDF with a simple 3x5 table"""
    filename = os.path.join(output_dir, "01_simple_table.pdf")
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []

    # Title
    styles = getSampleStyleSheet()
    title = Paragraph("<b>Simple Sales Report</b>", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 0.3*inch))

    # Simple table data
    data = [
        ['Product', 'Quantity', 'Price'],
        ['Widget A', '100', '$25.00'],
        ['Widget B', '250', '$15.50'],
        ['Widget C', '75', '$42.00'],
        ['Widget D', '150', '$8.99'],
    ]

    # Create table
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    story.append(table)
    doc.build(story)
    print(f"✓ Generated: {filename}")


def generate_invoice_pdf(output_dir):
    """Generate a PDF that looks like a typical invoice"""
    filename = os.path.join(output_dir, "02_invoice.pdf")
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()

    # Invoice header
    title = Paragraph("<b>INVOICE</b>", styles['Title'])
    story.append(title)

    # Invoice details
    info_style = ParagraphStyle('info', parent=styles['Normal'], fontSize=10)
    story.append(Paragraph("Invoice #: INV-2025-001", info_style))
    story.append(Paragraph("Date: January 15, 2025", info_style))
    story.append(Paragraph("Due Date: February 14, 2025", info_style))
    story.append(Spacer(1, 0.3*inch))

    # Line items table
    data = [
        ['Item', 'Description', 'Qty', 'Unit Price', 'Total'],
        ['1', 'Professional Services', '40', '$150.00', '$6,000.00'],
        ['2', 'Software License', '5', '$299.00', '$1,495.00'],
        ['3', 'Support Package', '1', '$500.00', '$500.00'],
        ['4', 'Training Session', '2', '$750.00', '$1,500.00'],
    ]

    table = Table(data, colWidths=[0.5*inch, 3*inch, 0.7*inch, 1*inch, 1*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    story.append(table)
    story.append(Spacer(1, 0.2*inch))

    # Summary table
    summary_data = [
        ['Subtotal:', '$9,495.00'],
        ['Tax (8.5%):', '$806.58'],
        ['Total Due:', '$10,301.58'],
    ]

    summary_table = Table(summary_data, colWidths=[1.5*inch, 1*inch], hAlign='RIGHT')
    summary_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 12),
        ('LINEABOVE', (0, -1), (-1, -1), 2, colors.black),
    ]))

    story.append(summary_table)
    doc.build(story)
    print(f"✓ Generated: {filename}")


def generate_multi_page_pdf(output_dir):
    """Generate a multi-page PDF with different tables on each page"""
    filename = os.path.join(output_dir, "03_multi_page_report.pdf")
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()

    # Page 1: Quarterly Sales
    story.append(Paragraph("<b>Quarterly Sales Report - Q1 2025</b>", styles['Title']))
    story.append(Spacer(1, 0.2*inch))

    q1_data = [
        ['Month', 'Region', 'Sales', 'Target', 'Achievement'],
        ['January', 'North', '$125,450', '$120,000', '104.5%'],
        ['January', 'South', '$98,320', '$100,000', '98.3%'],
        ['February', 'North', '$142,880', '$130,000', '109.9%'],
        ['February', 'South', '$115,600', '$110,000', '105.1%'],
        ['March', 'North', '$138,940', '$135,000', '102.9%'],
        ['March', 'South', '$122,750', '$115,000', '106.7%'],
    ]

    table1 = Table(q1_data)
    table1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#70AD47')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    story.append(table1)
    story.append(PageBreak())

    # Page 2: Product Performance
    story.append(Paragraph("<b>Product Performance Analysis</b>", styles['Title']))
    story.append(Spacer(1, 0.2*inch))

    product_data = [
        ['Product ID', 'Product Name', 'Units Sold', 'Revenue', 'Profit Margin'],
        ['PRD-001', 'Premium Widget', '1,245', '$124,500', '32%'],
        ['PRD-002', 'Standard Widget', '3,890', '$194,500', '28%'],
        ['PRD-003', 'Budget Widget', '7,650', '$229,500', '18%'],
        ['PRD-004', 'Deluxe Widget', '892', '$133,800', '35%'],
        ['PRD-005', 'Mini Widget', '5,430', '$108,600', '22%'],
    ]

    table2 = Table(product_data)
    table2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FFC000')),
        ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    story.append(table2)
    doc.build(story)
    print(f"✓ Generated: {filename}")


def generate_empty_pdf(output_dir):
    """Generate a PDF with no tables (for error testing)"""
    filename = os.path.join(output_dir, "04_no_tables.pdf")
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()

    story.append(Paragraph("<b>Document Without Tables</b>", styles['Title']))
    story.append(Spacer(1, 0.3*inch))

    story.append(Paragraph(
        "This is a PDF document that contains no tables at all. "
        "It should trigger the 'noTablesFound' error when attempting conversion. "
        "This is useful for testing error handling in the PDFtoExcel application.",
        styles['Normal']
    ))

    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph(
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit. "
        "Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. "
        "Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris.",
        styles['Normal']
    ))

    doc.build(story)
    print(f"✓ Generated: {filename}")


def main():
    """Main function to generate all test PDFs"""
    print("=" * 60)
    print("PDFtoExcel Test PDF Generator")
    print("=" * 60)
    print()

    output_dir = create_output_directory()
    print(f"Creating test PDFs in: {output_dir}/\n")

    # Generate all test PDFs
    generate_simple_table_pdf(output_dir)
    generate_invoice_pdf(output_dir)
    generate_multi_page_pdf(output_dir)
    generate_empty_pdf(output_dir)

    print()
    print("=" * 60)
    print(f"✓ Successfully generated 4 test PDFs in {output_dir}/")
    print("=" * 60)
    print()
    print("Test Files Created:")
    print("  1. 01_simple_table.pdf      - Basic 3x5 table")
    print("  2. 02_invoice.pdf            - Realistic invoice format")
    print("  3. 03_multi_page_report.pdf  - Multiple pages with tables")
    print("  4. 04_no_tables.pdf          - No tables (error test)")
    print()
    print("You can now use these PDFs to test your PDFtoExcel app!")
    print()


if __name__ == "__main__":
    main()
