import math
import time
from model_wrapper import ModelInterface
import batch_prompts

FIXED_SECTIONS_COUNT = 16
OUTPUT_TOKEN_LIMIT_WORDS = 2500 # Safe limit for a single response (approx 3.5k tokens)

class BatchGenerator:
    def __init__(self, model: ModelInterface, output_dir: str):
        self.model = model
        self.output_dir = output_dir

    def generate_full_doc(self, titles: dict) -> str:
        """
        Orchestrates the batch generation.
        Returns the full stitched markdown.
        """
        total_words = titles['x']
        
        # 1. Strategy: How many calls?
        # We process linearly. Max words per call = 2500.
        # But we align to Sections.
        words_per_section = titles['words_per_section']
        
        # Calculate how many sections fit in one call
        sections_per_call = max(1, math.floor(OUTPUT_TOKEN_LIMIT_WORDS / words_per_section))
        
        # Split 1..16 into chunks
        chunks = []
        for i in range(1, FIXED_SECTIONS_COUNT + 1, sections_per_call):
            start = i
            end = min(i + sections_per_call - 1, FIXED_SECTIONS_COUNT)
            chunks.append((start, end))
            
        print(f"  > Batching Strategy: {len(chunks)} calls. Chunks: {chunks}")
        print(f"  > Target Words/Section: {words_per_section}")

        full_doc = ""

        # 2. Metadata (First Call or appended to first chunk)
        # We'll stick it to the front of the combined doc.
        # Ideally, we can ask the model to generate it, or just generate it statically to save a call.
        # For quality, let's generate it quickly or just use the template.
        # Let's ask the model for the metadata header first to be safe/creative? 
        # Actually, static is safer for format. Let's use the prompt to get it.
        print("  > Batch 0: Metadata...")
        meta_prompt = batch_prompts.get_batch_metadata_prompt(titles)
        meta_content = self.model.generate_content(meta_prompt)
        full_doc += meta_content + "\n\n"

        # 3. Loop Chunks
        for idx, (start, end) in enumerate(chunks):
            print(f"  > Batch {idx+1}/{len(chunks)}: Sections {start}-{end}...")
            
            prompt = batch_prompts.get_batch_section_prompt(titles, start, end)
            
            # Retry logic could be added here
            response = self.model.generate_content(prompt)
            
            full_doc += response + "\n\n"
            
            # Rate limit politeness
            time.sleep(2)

        # 4. Validation Footer
        full_doc += "\n\n## Validation Summary\n"
        full_doc += f"- Target Words: {total_words}\n"
        full_doc += f"- Generated via Batch Processing ({len(chunks)} calls)\n"
        
        return full_doc
