# Scribd Document Generator

Automated tool to generate high-quality, professional, and academic PDF documents (Case Studies, Research Papers). 

**Purpose**: This tool is specifically designed to create valid, substantial content to upload to Scribd (or similar platforms) to unlock download capabilities (Upload-to-Download method).

## Features
- **Professional Formatting**: Generates clean, well-structured PDFs with headers and formatting.
- **Configurable Length**: Set target page counts (`NUM_PAGES`) or specific word counts (`MIN_TOTAL_WORDS`).
- **Dual Constraint Logic**: Ensures document meets both page count AND section depth requirements.
- **Auto-Pagination**: Physically enforces page breaks to ensure your PDF meets the page count requirement regardless of word density.
- **Multi-Model Support**: Works with Gemini and OpenAI APIs.

## ⚠️ Note on Batch Processing
**Batch Processing (handling extremely large documents > 5000 words logic) is currently in the PENDING phase.**
It is implemented in the codebase but considered experimental. A stable version will be released in an upcoming update. Currently, the tool works best with the Single-Call strategy (up to ~3500 words).

## Setup

1.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Configuration (.env)**
    ```ini
    API_TYPE=gemini              # or openai
    GEMINI_API_KEY=...
    NUM_SUBJECTS=5               # Number of PDFs to generate
    NUM_PAGES=15                 # Target page count (Physical PDF pages)
    MIN_WORDS_PER_PAGE=20        # Minimum word density (low density = more filler/spacing)
    MIN_WORDS_PER_SECTION=19     # Minimum words per section
    ```

## Usage
```bash
python main.py
```
Output files are saved in `outputs/run_{timestamp}/`.
