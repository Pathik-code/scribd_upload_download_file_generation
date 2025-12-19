# Batch Generation Implementation Plan

## Overview
We are shifting from a simplified single-call logic to a robust strict-batching system for high-volume content.

## New File Structure

### 1. `batch_prompts.py`
This file will handle the prompts specifically for partial generation. It needs to know:
- **Which sections** are we generating right now? (e.g., Sections 1-5).
- **Context** from previous sections (optional, but good for continuity).
- **Format**: It must output ONLY those sections in Markdown.

### 2. `batch_processor.py`
This will contain the core logic class `BatchGenerator`.
- **Inputs**: `topic`, `total_pages`, `total_words`.
- **Logic**:
    1.  Calculate total words -> verify against `OUTPUT_LIMIT`.
    2.  Split the 16 sections into chunks (e.g., `[[1..5], [6..10], [11..p16]]`).
    3.  Loop through chunks:
        *   Call LLM with `batch_prompts.get_partial_prompt()`.
        *   Store response.
        *   Wait (rate limit).
    4.  **Stitching**: Combine `Response 1 + Response 2 + ...` into one definitive Markdown string.
    5.  Pass to `pdf_utils` to save.

## Changes in `main.py`
- We will import `BatchGenerator` from `batch_processor`.
- Based on the word count, `main.py` will decide:
    - If words < 4000: Use Simple Single Call (fast).
    - If words > 4000: Use `BatchGenerator` (safe).

## Why this approach?
- **Safety**: Prevents timeouts on 8000+ word requests.
- **Quality**: Each chunk gets focused attention (2000 words per call is better than 8000 squeezed into one).
- **Modularity**: Keeps the complex batching logic separate from the simple main loop.
