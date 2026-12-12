# Moroccan Mosques (Massajid) Project

This project is a dynamic web application and a static site generator for an annuary of Moroccan mosques.

## Project Structure
- `app.py`: Flask dynamic web application.
- `generate_website.py`: Static site generator that creates `index.html`.
- `massajid.db`: SQLite database containing the mosque data.
- `templates/`: HTML templates for the Flask app.
- `static/`: (Optional) Static assets like images or CSS.

## Getting Started

### Prerequisites
- Python 3.x
- Flask

### Installation
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd AI_Project
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Dynamic Web App (Local)
```bash
python app.py
```
Then visit `http://localhost:5000` in your browser.

### Generating the Static Site
If you want to update the static `index.html`:
```bash
python generate_website.py
```

## Deployment

### Dynamic (Flask)
To run this dynamically on the web, you can deploy it to:
- **Render** / **Railway** / **Heroku**: Connect your GitHub repository and it will auto-deploy using the `requirements.txt` and `app.py`.

### Static (GitHub Pages)
The generated `index.html` can be hosted for free on **GitHub Pages**.

## Data Source
The data is stored in `massajid.db` (SQLite).
- Regions
- Provinces
- Masjids (with coordinates, Facebook links, and Maps iframes)
