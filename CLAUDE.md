# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

- **Build/Generate Website**: `python generate_website.py` (Updates `index.html` from `massajid.db`)
- **Inspect Database**: `python inspect_db.py` (Shows schema and sample rows)
- **Export Data**: `python export_data.py` (Exports database to `db_data.json`)
- **Debug Specific Data**: `python check_laayoune.py` or `python debug_db.py`
- **Test Python**: `python hello_claude.py`

## Architecture Overview

This project is a static site generator for an annuary of Moroccan mosques (Massajid).

### Data Flow
1.  **Source**: `massajid.db` is a SQLite database containing the core data.
    - `massajid_app_masjid`: Primary table for mosque details.
    - `massajid_app_regions`, `massajid_app_provinces`, `massajid_app_villes`: Geographic hierarchy.
2.  **Transformation**: `generate_website.py` queries the SQLite database, joins geographic tables, and prepares the data for the frontend.
3.  **Output**: `index.html` is a standalone, interactive HTML file with embedded CSS and JavaScript for filtering and searching.

### Frontend Structure
- **Styling**: Uses a modern UI with Google Fonts (Amiri, Outfit) and Font Awesome icons.
- **Interactivity**: Vanilla JavaScript `filterMasjids()` function handles real-time search and regional filtering.
- **Maps**: Uses Google Maps iframes embedded in the database.

### Key Files
- `massajid.db`: The source of truth for all data.
- `generate_website.py`: The main orchestration script.
- `index.html`: The user-facing portal.
