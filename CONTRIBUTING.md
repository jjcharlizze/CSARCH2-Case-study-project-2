## Tech Stack
- **Language:** Python
- **Web GUI Framework:** Streamlit
- **Live Deployment:** Render

## Local Setup
1. Clone the repository and create/activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app locally:
   ```bash
   streamlit run app.py
   ```
4. Run tests:
   ```bash
   pytest
   ```

## Project Structure
- `app.py` — Main Streamlit entry point
- `core/` — Pure IEEE 754 / GRS logic (no Streamlit code)
  - `converter.py` — Feature 1: Decimal to Binary64
  - `rounding.py` — Feature 2: Rounding Methods
  - `arithmetic.py` — Feature 3: GRS Arithmetic (Addition & Multiplication)
- `ui/` — Streamlit tab views
  - `tab_converter.py` — Tab 1 UI
  - `tab_rounding.py` — Tab 2 UI
  - `tab_arithmetic.py` — Tab 3 UI
- `tests/` — Unit tests (`test_converter.py`, `test_rounding.py`, `test_arithmetic.py`)
- `screenshots/` — Screenshots of test cases
- `render.yaml` — Render deployment configuration
