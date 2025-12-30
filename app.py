from flask import Flask, request, render_template, redirect, url_for, flash, jsonify

import os
import pandas as pd
import sqlite3
import json
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'xls', 'xlsx'}
DATABASE = 'database.db'

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = 'your_secret_key'  # Replace with a secure key

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/setup_database', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            try:
                df = pd.read_excel(filepath)
                conn = sqlite3.connect(DATABASE)
                df.to_sql('uploaded_data', conn, if_exists='replace', index=False)
                conn.close()
                flash('Database created successfully from Excel file!')
            except Exception as e:
                flash(f'Error processing file: {e}')
            return redirect(url_for('upload_file'))
        else:
            flash('Invalid file type. Please upload an Excel file.')
            return redirect(request.url)
    # Do not load/display the database table here to keep page load fast.
    table_data = None
    columns = []
    return render_template('upload.html', table_data=table_data, columns=columns)

@app.route('/search_section', methods=['GET'])
def search_section():
    section_name = request.args.get('name', '').strip()
    grouped = {}
    group_field = 'section'  # Change to a more meaningful field if needed
    columns = []
    if section_name:
        try:
            conn = sqlite3.connect(DATABASE)
            query = "SELECT * FROM uploaded_data WHERE section LIKE ?"
            df = pd.read_sql_query(query, conn, params=(f"%{section_name}%",))
            if not df.empty:
                columns = df.columns.tolist()
                for _, row in df.iterrows():
                    key = row.get(group_field, 'Unknown')
                    if key not in grouped:
                        grouped[key] = []
                    grouped[key].append(row)
            conn.close()
        except Exception as e:
            flash(f'Error searching for section: {e}')
    return render_template('search_section.html', grouped=grouped, columns=columns, section_name=section_name)



# Persistent storage for clustering session
CLUSTER_GROUPS_FILE = 'clustering_groups.json'

def load_clustering_groups():
    if os.path.exists(CLUSTER_GROUPS_FILE):
        with open(CLUSTER_GROUPS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_clustering_groups(groups):
    with open(CLUSTER_GROUPS_FILE, 'w') as f:
        json.dump(groups, f)

clustering_groups = load_clustering_groups()

@app.route('/cluster_sections', methods=['GET', 'POST'])
def cluster_sections():
    global clustering_groups
    if request.method == 'POST':
        data = request.get_json()
        academic_period = data.get('academic_period', '').strip()
        section_names = data.get('section_names', '').strip().splitlines()
        group_number = len(clustering_groups) + 1
        group_rows = []
        course_section_plus = []
        for section in section_names:
            section = section.strip()
            if not section:
                continue
            course_section_plus.append(f"{academic_period[:6]}-{section.replace(' ', '-')}" )
        for idx, section in enumerate(section_names):
            section = section.strip()
            if not section:
                continue
            row = {
                'Spreadsheet Key': group_number,
                'Add Only': '',
                'Course Section Cluster': '',
                'ID': '',
                'Academic Period': '',
                'Course Sections +': f"{academic_period[:6]}-{section.replace(' ', '-')}"
            }
            if idx == 0:
                row['ID'] = f"STUDENT_COURSE_SECTION_CLUSTER-{academic_period[:6]}-{section.replace(' ', '-')}"
                row['Academic Period'] = academic_period
            group_rows.append(row)
        clustering_groups.append(group_rows)
        save_clustering_groups(clustering_groups)
        return jsonify({'success': True, 'groups': clustering_groups})
    # For GET, always reload from file in case of external changes
    clustering_groups = load_clustering_groups()
    return render_template('cluster_sections.html', groups=clustering_groups)

@app.route('/cluster_sections/start_over', methods=['POST'])
def cluster_sections_start_over():
    global clustering_groups
    clustering_groups = []
    # Remove the file if it exists
    try:
        os.remove('clustering_groups.json')
    except Exception:
        pass
    return ('', 204)


# Persistent storage for overlap session
OVERLAP_GROUPS_FILE = 'overlap_groups.json'

def load_overlap_groups():
    if os.path.exists(OVERLAP_GROUPS_FILE):
        with open(OVERLAP_GROUPS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_overlap_groups(groups):
    with open(OVERLAP_GROUPS_FILE, 'w') as f:
        json.dump(groups, f)

overlap_groups = load_overlap_groups()


@app.route('/overlap_sections', methods=['GET', 'POST'])
def overlap_sections():
    global overlap_groups
    if request.method == 'POST':
        data = request.get_json()
        academic_period = data.get('academic_period', '').strip()
        share_capacity = data.get('share_capacity', '').strip().lower() or 'n'
        section_names = [s.strip() for s in data.get('section_names', '').strip().splitlines() if s.strip()]
        # For each ordered pair (src, tgt) where src != tgt, create a row.
        # Spreadsheet Key is assigned per source within the group (same key for all rows from the same source)
        # and the first group's keys continue from the current max key on disk.
        group_rows = []
        # Determine current max key across existing groups
        max_key = 0
        for g in overlap_groups:
            for r in g:
                try:
                    k = int(r.get('Spreadsheet Key', 0))
                    if k > max_key:
                        max_key = k
                except Exception:
                    pass
        base_key = max_key + 1
        # For each source, assign a key = base_key + (source_index-1)
        for src_index, src in enumerate(section_names, start=1):
            key_for_src = base_key + (src_index - 1)
            formatted_src = f"{academic_period[:6]}-{src.replace(' ', '-')}" if academic_period else src
            for tgt in section_names:
                if src == tgt:
                    continue
                formatted_tgt = f"{academic_period[:6]}-{tgt.replace(' ', '-')}" if academic_period else tgt
                row = {
                    'Spreadsheet Key': key_for_src,
                    'Course Section*': formatted_src,
                    'Course Section Colocation+': formatted_tgt,
                    'Share Roster': 'n',
                    'Share Grade Roster': 'n',
                    'Share Participation': 'n',
                    'Share Capacity': 'y' if share_capacity.startswith('y') else 'n'
                }
                group_rows.append(row)
        # Each POST creates a group (list of rows)
        overlap_groups.append(group_rows)
        save_overlap_groups(overlap_groups)
        return jsonify({'success': True, 'groups': overlap_groups})
    # GET: reload from disk
    overlap_groups = load_overlap_groups()
    return render_template('overlap_sections.html', groups=overlap_groups)


@app.route('/overlap_sections/start_over', methods=['POST'])
def overlap_sections_start_over():
    global overlap_groups
    overlap_groups = []
    try:
        os.remove(OVERLAP_GROUPS_FILE)
    except Exception:
        pass
    return ('', 204)


@app.route('/favicon.ico')
def favicon():
    # Return no content for favicon requests to avoid browsers hanging waiting for it
    return ('', 204)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')



