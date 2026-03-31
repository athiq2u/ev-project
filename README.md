# EV Charging AI Analyzer

A modern, cloud-native web application for analyzing EV charging station data using Google Cloud Run and PostgreSQL.

## Features
- Ask natural language questions about EV charging data
- Interactive charts: busiest stations, energy usage by city
- Fast, responsive UI with example queries
- Secure: all secrets via environment variables
- Cloud Run auto-deployment via GitHub Actions

## Demo
Live: [https://ev-api-84207912967.asia-south2.run.app](https://ev-api-84207912967.asia-south2.run.app)

## Quick Start
1. Clone the repo:
   ```sh
   git clone https://github.com/YOUR_USERNAME/ev-project.git
   cd ev-project
   ```
2. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```
3. Set environment variables for DB connection:
   - `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASS`, `DB_PORT`
4. Run locally:
   ```sh
   python app.py
   ```

## Cloud Run Deployment
- Push to `main` branch auto-deploys to Cloud Run via GitHub Actions.
- Requires `GCP_SA_KEY` secret in GitHub repo settings.

## Project Structure
- `app.py` — Flask app and API
- `requirements.txt` — Python dependencies
- `.github/workflows/cloudrun-deploy.yml` — GitHub Actions workflow

## Example Queries
- Which station is busiest?
- Which city consumed the most energy?
- Show all fast chargers
- Top 3 stations by usage
- What is the peak hour?

## License
MIT
