# EIB Pro Ad Hoc Toolbox

A Flask web application for uploading Excel files, setting up a SQL database, and performing various operations like searching, clustering, and finding overlaps for course sections.

## Features

- Upload Excel files to create a SQLite database
- Search for section information by course section name
- Cluster sections with customizable groups
- Find overlapping sections with specific formatting
- Persistent storage for clusters and overlaps

## Setup

1. Clone the repository:
   ```
   git clone <repository-url>
   cd EIB_PRO
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Run the application:
   ```
   python app.py
   ```

5. Open your browser to `http://127.0.0.1:5000/`

## Usage

- Navigate to the home page and choose a tool.
- Upload an Excel file to set up the database.
- Use search, cluster, or overlap sections as needed.

## Project Structure

- `app.py`: Main Flask application
- `templates/`: HTML templates
- `static/`: Static files (JS, CSS)
- `uploads/`: Uploaded files (ignored by Git)
- `requirements.txt`: Python dependencies
- `.gitignore`: Files to ignore in Git

## Notes

- Database files and uploads are ignored by Git.
- The app uses SQLite for data storage.