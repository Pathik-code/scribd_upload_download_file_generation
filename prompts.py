def get_subject_list_prompt(num_subjects: int) -> str:
    return (
        f"Generate a list of {num_subjects} distinct, complex, and rigorous Case Study topics "
        "suitable for a professional technical or business documentation. "
        "Return ONLY the list, one subject per line."
    )

def get_master_prompt(titles: dict) -> str:
    """
    titles: dict containing 'topic', 'n' (pages), 'x' (words), 'm' (sections), 'words_per_section',
            'subject_area', 'domain', 'date', 'target_audience'
    """
    
    # 16 Fixed Sections
    sections_list = """
1. Title & Executive Summary
2. Background & Context
3. Problem Statement
4. Objectives & Success Criteria
5. Stakeholders & Constraints
6. Data / Inputs Description
7. Assumptions & Scope
8. Solution Architecture / Approach
9. Methodology / Process Flow
10. Implementation Details
11. Challenges & Risks
12. Results & Outcomes
13. Impact Analysis
14. Learnings & Key Takeaways
15. Conclusion
16. Future Scope & Recommendations
    """.strip()

    prompt = f"""
You are a professional case study writer and technical documentation expert.
You must strictly follow formatting, structure, and constraints.
Do not summarize. Do not skip sections.
Ensure minimum word and page requirements are met.
Output must be clean, structured, and PDF-ready.

Create a professional case study document with the following strict requirements.

=====================
DOCUMENT METADATA
=====================
Title: {titles['topic']}
Author: Pathik Raw Saurav
Subject Area: {titles.get('subject_area', 'General Analysis')}
Industry / Domain: {titles.get('domain', 'Professional Services')}
Document Type: Case Study
Language: English
Tone: Professional, analytical, clear
Target Audience: {titles.get('target_audience', 'Professional & Academic')}

=====================
CONTENT CONSTRAINTS (MANDATORY)
=====================
- Minimum total words: {titles['x']}
- Total sections: {titles['m']} (fixed list below)
- Each section must contain AT LEAST {titles['words_per_section']} words
- Content must be non-repetitive, factual, and well-structured
- Use clear headings exactly as provided
- Output must be in MARKDOWN format only

=====================
DOCUMENT STRUCTURE (DO NOT CHANGE)
=====================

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
(Generate automatically based on sections. List chapters as plain text. Do NOT use markdown links like [Title](#link).)

---

## 1. Title & Executive Summary
## 2. Background & Context
## 3. Problem Statement
## 4. Objectives & Success Criteria
## 5. Stakeholders & Constraints
## 6. Data / Inputs Description
## 7. Assumptions & Scope
## 8. Solution Architecture / Approach
## 9. Methodology / Process Flow
## 10. Implementation Details
## 11. Challenges & Risks
## 12. Results & Outcomes
## 13. Impact Analysis
## 14. Learnings & Key Takeaways
## 15. Conclusion
## 16. Future Scope & Recommendations

=====================
VALIDATION (MANDATORY)
=====================
At the end of the document, include a section:

## Validation Summary
- Total words written:
- Words per section:
- Estimated total pages:
- Confirmation that all constraints are met (YES/NO)

Failure to meet any constraint is unacceptable.
"""
    return prompt
