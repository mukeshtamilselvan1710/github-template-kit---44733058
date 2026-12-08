# Hotel Review Complaint Extractor

Extract and summarize guest complaints from hotel reviews to help hospitality teams quickly spot recurring operational issues and prioritize improvements.

## Overview

Guest reviews often mix praise, neutral feedback, and specific complaints into long blocks of text. This project processes hotel review data and extracts structured complaint information—such as complaint categories, issue summaries, and sentiment/severity context—so teams can analyze trends instead of reading every review manually.


https://github.com/user-attachments/assets/ec373c48-be15-4ea9-859b-7d74b9b28c40


## Features

- **Complaint Identification:** Detects and isolates negative feedback and service/facility issues from hotel reviews.
- **Categorization & Summarization:** Groups or summarizes recurring complaints (e.g., cleanliness, noise, check-in/front desk, room maintenance, amenities, billing).
- **Batch Processing:** Processes single reviews or datasets and exports structured results for analysis or reporting.

## Project Structure

```text
hotel-review-complaint-extractor/
├── data/               # Sample or input hotel review datasets (add your files here)
├── src/                # Core extraction, preprocessing, and analysis modules
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

## Setup & Installation

1. **Clone or open the project directory**
   ```bash
   cd hotel-review-complaint-extractor
   ```

2. **Create and activate a virtual environment**
   * **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   * **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables (if using an API key)**
   Create a `.env` file in the project root if your extractor calls an external LLM or NLP API:
   ```env
   API_KEY=your_api_key_here
   ```

## Usage

Run your main script or notebook from the project root with the virtual environment activated:

```bash
python main.py
```

*(Replace `main.py` with your actual entry-point script or app command, such as `streamlit run app.py` or `python src/extract.py`.)*

## Example Output

```json
{
  "review_id": "1042",
  "has_complaint": true,
  "categories": ["Cleanliness", "Noise"],
  "complaints": [
    "Bathroom sink drained slowly on arrival",
    "Loud hallway noise late at night"
  ]
}
```

## Notes for Sharing / Packaging

- Keep `venv/`, `.venv/`, `__pycache__/`, and `.env` out of archives and version control (`git`) to keep file sizes small and protect API keys.
