import os
import shutil
from unittest.mock import MagicMock, patch
from main import main
from model_wrapper import ModelInterface
import sys

# Mock the get_model_handler
class MockHandler(ModelInterface):
    def generate_content(self, prompt: str) -> str:
        if "Generate a list" in prompt:
            return "Physics\nHistory\nBiology"
        if "Table of Contents" in prompt:
            return "Introduction\nPart 1\nPart 2\nConclusion"
        return "This is some dummy content generated for testing purposes. " * 50

def mock_get_handler():
    return MockHandler()

def test_dry_run():
    # Override env vars for test
    os.environ["NUM_SUBJECTS"] = "2"
    os.environ["NUM_PAGES"] = "2" # 2 pages * 300 = 600 words target
    
    # Patch the get_model_handler in main
    with patch('main.get_model_handler', side_effect=mock_get_handler):
         main()

    # Check output
    outputs = os.listdir("outputs")
    outputs.sort()
    latest_run = outputs[-1]
    run_dir = os.path.join("outputs", latest_run)
    files = os.listdir(run_dir)
    print(f"Generated files in {run_dir}: {files}")
    
    if len(files) >= 2 and all(f.endswith('.pdf') for f in files):
        print("SUCCESS: PDFs generated.")
    else:
        print("FAILURE: PDFs not found.")

if __name__ == "__main__":
    test_dry_run()
