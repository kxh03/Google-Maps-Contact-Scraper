# Google Maps Scraper with Flask and Playwright

This project scrapes Google Maps data using Playwright and provides both a Flask API and a console-based interface.

## Setup

### 1. Activate Virtual Environment

```bash
# On Windows
venv\Scripts\Activate.ps1

# On macOS/Linux
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
playwright install
```

### 3. Configure .env File

Update `.env` with your Google Maps URL (already configured):

```
GOOGLE_MAPS_URL=https://www.google.com/maps/@41.3082331,19.8179657,7449m/data=!3m1!1e3?entry=ttu&g_ep=EgoyMDI2MDIwOS4wIKXMDSoASAFQAw%3D%3D
```

## Usage

### Option 1: Flask API Server

Start the Flask server:

```bash
python app.py
```

The server will run on `http://localhost:5000`.

Make a POST request to scrape:

```bash
curl -X POST http://localhost:5000/scrape \
  -H "Content-Type: application/json" \
  -d '{"search_text": "restaurants"}'
```

### Option 2: Console-Based Scraper

Run the console script directly:

```bash
python scraper.py
```

You'll be prompted to enter search text:

```
Enter search text: restaurants
```

The script will:
1. Open the Google Maps page
3. Enter your search text
4. Wait for the page to redirect/load
6. Display results as JSON
7. Save results to a JSON file

## Output Format

The results are returned as JSON with the following structure:

```json
{
  "search_text": "restaurants",
  "fontHeadlineSmall": ["Element 1", "Element 2", ...],
  "fontBodyMedium": ["Element 1", "Element 2", ...],
  "UsdlK": ["Element 1", "Element 2", ...],
  "error": null
}
```
