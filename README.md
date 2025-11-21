# Vyas Puja Spellchecker

A Python script to proofread and correct spiritual birthday glorification messages (Vyas Puja offerings) using Google's Gemini AI.

## Features

- ✅ Automated spelling and grammar correction
- ✅ Preserves Sanskrit/Vedic terms and devotional expressions
- ✅ Progress saving (auto-resume if interrupted)
- ✅ Rate limit handling with exponential backoff
- ✅ Time estimation and progress tracking
- ✅ Graceful keyboard interrupt handling

## Prerequisites

- Python 3.7+
- Google Gemini API key

## Installation

1. Clone this repository:
```bash
git clone <your-repo-url>
cd vyasPujaProject
```

2. Create a virtual environment:
```bash
python -m venv .venv
```

3. Activate the virtual environment:
   - Windows: `.venv\Scripts\activate`
   - Linux/Mac: `source .venv/bin/activate`

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Get your Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

## Configuration

Edit the config section in `spellcheck_vyas_puja.py`:

```python
API_KEY = "your-gemini-api-key-here"
INPUT_FILE = "vyasPuja.xlsx"
OUTPUT_FILE = "vyasPuja_corrected.xlsx"
TEXT_COLUMN = "Your Offering"
MODEL_NAME = "gemini-2.5-flash-lite"
SAVE_INTERVAL = 10  # Save progress every N rows
```

## Usage

1. Place your Excel file in the project directory
2. Update the configuration as needed
3. Run the script:
```bash
python spellcheck_vyas_puja.py
```

### Resume Feature

If the script is interrupted:
- Progress is automatically saved to `vyasPuja_progress.xlsx`
- Simply run the script again to resume from where it stopped

### Stopping Gracefully

Press `Ctrl+C` to stop the script at any time. Progress will be saved automatically.

## Input File Format

Your Excel file should have a column named "Your Offering" (or update `TEXT_COLUMN` config) containing the text to be proofread.

## Output

The script creates an output file with two new columns:
- `Your Offering - Corrected`: All text with corrections applied
- `Your Offering - Changes Only`: Only rows where changes were made (empty if no changes)

## Protected Terms

The following terms and their variants are preserved:
- Krishna, Krsna, Kṛṣṇa
- Caitanya, Chaitanya, Mahaprabhu
- Radharani, Srimati Radharani
- Srila Prabhupada
- Gurudev
- Bhakti, Bhagavad-gita, Srimad-Bhagavatam
- Harinam, Japa, Kirtan

## License

MIT License

## Security Note

**Never commit your API key to Git!** Always use environment variables or a `.env` file for sensitive data.
