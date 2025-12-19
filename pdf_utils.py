import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
import re

def strip_markdown_links(text: str) -> str:
    """
    Strips markdown links [Text](url) -> Text.
    Also handles standard links <url> -> url.
    """
    # Regex for [Text](Url) -> Text
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return text

def create_pdf(filename: str, content: str, target_pages: int = None):
    """
    Generates a PDF from Markdown text using ReportLab.
    If target_pages is provided, it tries to distribute content across that many pages
    by inserting PageBreak() based on word count.
    """
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Styles
    h1_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        leading=28,
        spaceAfter=20,
        alignment=TA_LEFT,
        textColor='black'
    )
    
    h2_style = ParagraphStyle(
        'CustomH2',
        parent=styles['Heading2'],
        fontSize=18,
        leading=22,
        spaceBefore=15,
        spaceAfter=10,
        textColor='#2c3e50'
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        spaceBefore=6,
        spaceAfter=6,
        alignment=TA_JUSTIFY
    )

    story = []
    
    # Pre-process content into lines
    lines = content.split('\n')
    
    # LOGIC FOR PAGINATION
    # 1. Estimate Total Words in the content
    # We need to construct the flowables first, then decide where to break?
    # Or count words as we build flowables.
    
    # Let's count total words first to calculate threshold
    total_words = 0
    for line in lines:
        clean_line = strip_markdown_links(line.strip())
        if clean_line and not clean_line.startswith('#') and not clean_line.startswith('---'):
             total_words += len(clean_line.split())
    
    words_per_page_limit = 0
    if target_pages and target_pages > 0:
        words_per_page_limit = total_words / target_pages
        # Safety: avoid infinite division if 0
        if words_per_page_limit < 10: words_per_page_limit = 10 
        
    print(f"  > PDF Generation: Total Words={total_words}, Target Pages={target_pages}")
    print(f"  > strict Pagination: Inserting Break every ~{int(words_per_page_limit)} words.")

    current_page_words = 0
    pages_created = 0
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if line.startswith('```'):
            continue
        
        if line.startswith('---'):
            story.append(PageBreak())
            current_page_words = 0
            pages_created += 1
            continue

        # Create the Flowable
        flowable = None
        is_content = False
        
        if line.startswith('# '):
            text = line[2:].strip().replace('**', '').replace('*', '')
            flowable = Paragraph(text, h1_style)
            story.append(flowable)
            story.append(Spacer(1, 12))
            
        elif line.startswith('## '):
            text = line[3:].strip().replace('**', '').replace('*', '')
            story.append(Spacer(1, 12))
            flowable = Paragraph(text, h2_style)
            story.append(flowable)
            
        elif line.startswith('### '):
            text = line[4:].strip().replace('**', '').replace('*', '')
            flowable = Paragraph(text, styles["Heading3"])
            story.append(flowable)
            
        elif line.startswith('- ') or line.startswith('* '):
            text = line[2:].strip()
            text = strip_markdown_links(text)
            text = f"&bull; {text}"
            flowable = Paragraph(text, body_style)
            story.append(flowable)
            is_content = True
            
        else:
            line = strip_markdown_links(line)
            safe_text = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            safe_text = safe_text.replace('**', '<b>').replace('**', '</b>')
            flowable = Paragraph(safe_text, body_style)
            story.append(flowable)
            is_content = True

        # Pagination Logic
        if target_pages and is_content:
            # Count words in this paragraph
            # Approximate by splitting source line (since Paragraph object is complex)
            w_count = len(line.split())
            current_page_words += w_count
            
            # Check threshold
            # We only force break if we haven't reached the last page yet
            if pages_created < target_pages - 1:
                if current_page_words >= words_per_page_limit:
                    story.append(PageBreak())
                    current_page_words = 0
                    pages_created += 1

    try:
        doc.build(story)
        print(f"PDF saved to {filename}")
    except Exception as e:
        print(f"Failed to save PDF {filename}: {e}")
