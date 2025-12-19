import os
import time
import math
from datetime import datetime
from dotenv import load_dotenv
from model_wrapper import get_model_handler
from pdf_utils import create_pdf
import prompts
from batch_processor import BatchGenerator

# Load environment variables
load_dotenv()

def main():
    # 0. Setup
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = os.path.join("outputs", f"run_{timestamp}")
    os.makedirs(output_dir, exist_ok=True)

    try:
        model = get_model_handler()
    except ValueError as e:
        print(f"Error initializing model: {e}")
        return
    
    batch_gen = BatchGenerator(model, output_dir)

    # 1. Config & Constraints
    SAFE_SINGLE_CALL_LIMIT = 3200 # User requested limit

    num_subjects = int(os.getenv("NUM_SUBJECTS", 1))
    target_pages = int(os.getenv("NUM_PAGES", 15))
    
    # Dual Constraints
    min_wpp = int(os.getenv("MIN_WORDS_PER_PAGE", 20))
    min_wps = int(os.getenv("MIN_WORDS_PER_SECTION", 19))
    min_total_words_env = os.getenv("MIN_TOTAL_WORDS")
    
    # Requirement A: Pages * WPP
    req_pages = target_pages * min_wpp
    
    # Requirement B: Sections * WPS
    FIXED_SECTIONS = 16
    req_sections = FIXED_SECTIONS * min_wps
    
    # Requirement C: User Override
    req_user = int(min_total_words_env) if min_total_words_env else 0
    
    # Final Pool = MAX(A, B, C)
    target_words = max(req_pages, req_sections, req_user)
    
    # Densities Calculation
    words_per_page = math.ceil(target_words / target_pages)
    words_per_section = math.ceil(target_words / FIXED_SECTIONS)
    
    # Determine Strategy
    use_batching = target_words > SAFE_SINGLE_CALL_LIMIT

    print(f"=== Configuration (Robust Logic) ===")
    print(f"Req A (Pages*{min_wpp})    : {req_pages}")
    print(f"Req B (Sections*{min_wps}): {req_sections}")
    print(f"Req C (Total Override) : {req_user}")
    print(f"------------------------------------")
    print(f"FINAL TARGET WORDS     : {target_words}")
    print(f"------------------------------------")
    print(f"Run Density (W/Page)   : {words_per_page}")
    print(f"Run Density (W/Section): {words_per_section}")
    print(f"Strategy               : {'BATCH PROCESSING' if use_batching else 'SINGLE CALL'}")
    print(f"Output Dir             : {output_dir}")
    print(f"====================================")

    # 2. Generate Subjects
    print("\nGenerating subject list...")
    subjects_prompt = prompts.get_subject_list_prompt(num_subjects)
    try:
        subjects_text = model.generate_content(subjects_prompt)
    except Exception as e:
        print(f"Error calling model for subjects: {e}")
        return
        
    # Cleanup subjects
    subjects = [s.strip() for s in subjects_text.split('\n') if s.strip()]
    cleaned_subjects = []
    for s in subjects:
        clean = s.lstrip("0123456789.- ")
        if clean:
            cleaned_subjects.append(clean)
    subjects = cleaned_subjects[:num_subjects]
    
    print(f"Subjects: {subjects}")

    # 3. Processing Loop
    for i, subject in enumerate(subjects):
        print(f"\n[{i+1}/{len(subjects)}] Processing: {subject}")
        
        prompt_data = {
            'topic': subject,
            'n': target_pages,
            'x': target_words,
            'm': FIXED_SECTIONS,
            'words_per_section': words_per_section,
            'words_per_page': words_per_page,
            'subject_area': 'Research Case Study',
            'domain': 'General',
            'date': datetime.now().strftime("%Y-%m-%d"),
            'target_audience': 'Professional & Academic'
        }
        
        if use_batching:
            # === BATCH MODE ===
            print("  > Mode: Batch Generation")
            full_response = batch_gen.generate_full_doc(prompt_data)
        else:
            # === SINGLE CALL MODE ===
            print("  > Mode: Single Call")
            full_prompt = prompts.get_master_prompt(prompt_data)
            start_time = time.time()
            try:
                full_response = model.generate_content(full_prompt)
                print(f"  > Received response in {time.time() - start_time:.2f}s")
            except Exception as e:
                print(f"  > Error calling model: {e}")
                continue

        # Save Raw Markdown
        md_filename = os.path.join(output_dir, f"{i+1}_{subject[:20].replace(' ','_')}.md")
        with open(md_filename, 'w') as f:
            f.write(full_response)

        # Convert to PDF
        pdf_filename = os.path.join(output_dir, f"{subject}.pdf")
        
        # Pass target_pages to enforce our python-side pagination logic
        create_pdf(pdf_filename, full_response, target_pages)
        print(f"  > PDF Saved: {pdf_filename}")

if __name__ == "__main__":
    main()
