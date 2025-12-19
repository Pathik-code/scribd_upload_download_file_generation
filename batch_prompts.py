
# 16 Fixed Sections Map
SECTIONS_MAP = {
    1: "Title & Executive Summary",
    2: "Background & Context",
    3: "Problem Statement",
    4: "Objectives & Success Criteria",
    5: "Stakeholders & Constraints",
    6: "Data / Inputs Description",
    7: "Assumptions & Scope",
    8: "Solution Architecture / Approach",
    9: "Methodology / Process Flow",
    10: "Implementation Details",
    11: "Challenges & Risks",
    12: "Results & Outcomes",
    13: "Impact Analysis",
    14: "Learnings & Key Takeaways",
    15: "Conclusion",
    16: "Future Scope & Recommendations"
}

def get_batch_metadata_prompt(titles: dict) -> str:
    """
    Returns the Metadata section (Author, Subject, etc.)
    This is usually requested with the first batch or independently.
    """
    return f"""
You are a professional technical writer.
Generate the METADATA SECTION for a case study on: "{titles['topic']}".

Output in MARKDOWN format:
# {titles['topic']}

## Author
Pathik Raw Saurav

## Document Metadata
- Subject Area: {titles.get('subject_area', 'General Analysis')}
- Industry / Domain: {titles.get('domain', 'Professional Services')}
- Target Audience: {titles.get('target_audience', 'Professional & Academic')}
- Created On: {titles['date']}
- Version: 1.0

## Table of Contents
(List the 16 standard sections as plain text. No links.)

---
"""

def get_batch_section_prompt(titles: dict, start_sec: int, end_sec: int) -> str:
    """
    Prompt to generate ONLY a specific range of sections (e.g., 1 to 5).
    """
    
    # Build list of sections to generate
    sections_block = ""
    for i in range(start_sec, end_sec + 1):
        if i in SECTIONS_MAP:
            sections_block += f"{i}. {SECTIONS_MAP[i]}\n"

    prompt = f"""
You are writing a DETAILED PART of a comprehensive case study on: "{titles['topic']}".
Your task is to write ONLY the following sections:

{sections_block}

**CONSTRAINTS:**
- Total words for THIS BATCH: Approximately {titles['words_per_section'] * (end_sec - start_sec + 1)} words.
- Each section must meet the depth requirement of ~{titles['words_per_section']} words.
- Tone: Professional, Academic, rigorous.
- Format: MARKDOWN. Use `## Section Name` for headers.
- Do NOT write an introduction or conclusion unless it is in the list above.
- Do NOT write sections outside this list.

**START DIRECTLY with the first header (## {SECTIONS_MAP[start_sec]}).**
"""
    return prompt
