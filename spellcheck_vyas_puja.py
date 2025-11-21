import pandas as pd
import google.generativeai as genai
import time
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ---------- CONFIG ----------
API_KEY = os.getenv("GEMINI_API_KEY", "")  # Load from environment variable
if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found. Please set it in .env file or environment variables.")
    
INPUT_FILE = "vyasPuja.xlsx"   # your Excel file
OUTPUT_FILE = "vyasPuja_corrected.xlsx"
PROGRESS_FILE = "vyasPuja_progress.xlsx"  # Save progress here

TEXT_COLUMN = "Your Offering"  # exact column name
CORRECTED_COLUMN = TEXT_COLUMN + " - Corrected"
CHANGES_ONLY_COLUMN = TEXT_COLUMN + " - Changes Only"

MODEL_NAME = "gemini-2.5-flash-lite"  # or gemini-1.5-pro for better quality if available
SAVE_INTERVAL = 10  # Save progress every N rows
MAX_RETRIES = 5
BASE_DELAY = 2  # seconds
REQUEST_DELAY = 1  # delay between requests to avoid rate limits
# ----------------------------

genai.configure(api_key=API_KEY)


def proofread_text(text: str) -> str:
    """Send one offering to the model and get corrected text with retry logic."""
    if not isinstance(text, str) or text.strip() == "":
        return text

    system_prompt = (
        "You are proofreading spiritual birthday glorification messages for a guru.\n"
        "- Correct spelling and basic grammar only.\n"
        "- Do NOT change Sanskrit/vedic names, mantras, or devotional expressions.\n"
        "- Preserve the original tone, mood, and meaning.\n"
        "- Keep line breaks and formatting as close to original as possible.\n"
        "- These words and similar variants are already correct and should not be changed: "
        "Krishna, Krsna, Kṛṣṇa, Caitanya, Chaitanya, Mahaprabhu, Radharani, "
        "Srimati Radharani, Srila Prabhupada, Gurudev, Bhakti, Bhagavad-gita, "
        "Srimad-Bhagavatam, Harinam, Japa, Kirtan, etc.\n"
        "- Return only the corrected text."
    )
    
    model = genai.GenerativeModel(MODEL_NAME)
    
    for attempt in range(MAX_RETRIES):
        try:
            response = model.generate_content(
                f"{system_prompt}\n\nText to proofread:\n{text}"
            )
            return response.text.strip()
        
        except Exception as e:
            error_str = str(e).lower()
            if "rate_limit" in error_str or "429" in error_str or "quota" in error_str or "resource_exhausted" in error_str:
                if attempt < MAX_RETRIES - 1:
                    wait_time = BASE_DELAY * (2 ** attempt)  # Exponential backoff
                    print(f"  Rate limit hit. Waiting {wait_time} seconds before retry {attempt + 1}/{MAX_RETRIES}...")
                    time.sleep(wait_time)
                else:
                    print(f"  Max retries reached. Error: {e}")
                    raise
            else:
                # Different error, raise immediately
                print(f"  API Error: {e}")
                raise


def main():
    # Check if progress file exists and use it instead
    if os.path.exists(PROGRESS_FILE):
        print(f"Found progress file: {PROGRESS_FILE}")
        print("Resuming from previous run...")
        df = pd.read_excel(PROGRESS_FILE)
    else:
        print(f"Starting fresh with: {INPUT_FILE}")
        df = pd.read_excel(INPUT_FILE)

    if TEXT_COLUMN not in df.columns:
        raise ValueError(f"Column '{TEXT_COLUMN}' not found in file.")

    # Initialize columns if they don't exist
    if CORRECTED_COLUMN not in df.columns:
        df[CORRECTED_COLUMN] = ""
    if CHANGES_ONLY_COLUMN not in df.columns:
        df[CHANGES_ONLY_COLUMN] = ""

    total_rows = len(df)
    processed_count = 0
    skipped_count = 0
    start_time = time.time()

    try:
        for i, original in enumerate(df[TEXT_COLUMN]):
            # Skip if already processed (has corrected text)
            if pd.notna(df.at[i, CORRECTED_COLUMN]) and str(df.at[i, CORRECTED_COLUMN]).strip() != "":
                print(f"Skipping row {i + 1}/{total_rows} (already processed)...")
                skipped_count += 1
                continue
            
            print(f"Processing row {i + 1}/{total_rows}...")
            corrected = proofread_text(original)

            df.at[i, CORRECTED_COLUMN] = corrected
            processed_count += 1

            # Decide "changes only"
            if isinstance(original, str) and isinstance(corrected, str):
                # Normalize a bit for comparison
                orig_norm = original.strip()
                corr_norm = corrected.strip()
                if orig_norm == corr_norm:
                    # No change: keep empty
                    df.at[i, CHANGES_ONLY_COLUMN] = ""
                else:
                    # Changed: store corrected text
                    df.at[i, CHANGES_ONLY_COLUMN] = corrected
            else:
                # Non-string or empty case
                df.at[i, CHANGES_ONLY_COLUMN] = ""
            
            # Save progress periodically
            if (i + 1) % SAVE_INTERVAL == 0:
                df.to_excel(PROGRESS_FILE, index=False)
                elapsed = time.time() - start_time
                avg_time = elapsed / processed_count if processed_count > 0 else 0
                remaining = (total_rows - i - 1) * avg_time
                print(f"  Progress saved. Processed: {processed_count}, Elapsed: {elapsed:.1f}s, Est. remaining: {remaining:.1f}s")
            
            # Add delay between requests to avoid rate limits
            if i < total_rows - 1:
                time.sleep(REQUEST_DELAY)

    except KeyboardInterrupt:
        print(f"\n\nInterrupted by user. Saving progress...")
        df.to_excel(PROGRESS_FILE, index=False)
        print(f"Progress saved to {PROGRESS_FILE}")
        print(f"Processed {processed_count} rows. Run again to resume.")
        return
    except Exception as e:
        print(f"\nError occurred at row {i + 1}. Saving progress...")
        df.to_excel(PROGRESS_FILE, index=False)
        print(f"Progress saved to {PROGRESS_FILE}")
        raise

    # Save final output
    df.to_excel(OUTPUT_FILE, index=False)
    elapsed = time.time() - start_time
    print(f"\n{'='*50}")
    print(f"Done! Saved corrected file to: {OUTPUT_FILE}")
    print(f"Total rows: {total_rows}")
    print(f"Processed: {processed_count}")
    print(f"Skipped: {skipped_count}")
    print(f"Total time: {elapsed:.1f} seconds ({elapsed/60:.1f} minutes)")
    print(f"{'='*50}")
    
    # Clean up progress file on successful completion
    if os.path.exists(PROGRESS_FILE):
        os.remove(PROGRESS_FILE)
        print(f"Cleaned up progress file.")


if __name__ == "__main__":
    main()
