import os
import json
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, abort
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

from config import Config
from utils.pdf_reader import extract_text_from_pdf
from utils.scorer import analyze_resume
from utils.report_generator import generate_pdf_report

app = Flask(__name__)
app.config.from_object(Config)

# Ensure required folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['DATABASE_FOLDER'], exist_ok=True)

def get_db_connection():
    """
    Returns an active connection to the SQLite database.
    """
    conn = sqlite3.connect(app.config['DATABASE_PATH'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """
    Initializes the SQLite database schema and creates indices.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            ats_score INTEGER NOT NULL,
            skill_match REAL NOT NULL,
            jd_match REAL NOT NULL,
            word_count INTEGER NOT NULL,
            result_json TEXT NOT NULL,
            analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_analysis_date
        ON analysis_history(analysis_date)
    ''')
    conn.commit()
    conn.close()

# Initialize DB on start
init_db()

def allowed_file(filename):
    """
    Checks if the uploaded file has a permitted extension.
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    """
    Renders the upload form and past analysis history list.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    # Fetch recent analyses (limited to 10)
    cursor.execute('''
        SELECT id, filename, ats_score, skill_match, jd_match, word_count, analysis_date 
        FROM analysis_history 
        ORDER BY analysis_date DESC 
        LIMIT 10
    ''')
    history = cursor.fetchall()
    conn.close()
    
    # Process history dates for user-friendly display
    formatted_history = []
    for row in history:
        # Convert SQLite timestamp to clean string
        try:
            date_obj = datetime.strptime(row['analysis_date'], '%Y-%m-%d %H:%M:%S')
            formatted_date = date_obj.strftime('%b %d, %Y %I:%M %p')
        except Exception:
            formatted_date = row['analysis_date']
            
        formatted_history.append({
            'id': row['id'],
            'filename': row['filename'],
            'ats_score': row['ats_score'],
            'skill_match': round(row['skill_match']),
            'jd_match': round(row['jd_match']),
            'word_count': row['word_count'],
            'analysis_date': formatted_date
        })
        
    return render_template('index.html', history=formatted_history)

@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Accepts PDF upload, sanitizes name, extracts text, scores resume, and commits to DB.
    """
    # Check if files parameter exists
    if 'resume' not in request.files:
        return render_template('error.html', error_message="No resume file uploaded."), 400
        
    file = request.files['resume']
    jd_text = request.form.get('job_description', '').strip()
    
    if file.filename == '':
        return render_template('error.html', error_message="No file selected for upload."), 400
        
    if not allowed_file(file.filename):
        return render_template('error.html', error_message="Unsupported file type. Only PDF (.pdf) files are allowed."), 400

    try:
        # Sanitize filename and save it temporarily
        orig_filename = file.filename
        safe_filename = secure_filename(orig_filename)
        
        # In case secure_filename makes it empty (e.g. only special characters)
        if not safe_filename:
            safe_filename = f"resume_{int(datetime.utcnow().timestamp())}.pdf"
            
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_filename)
        file.save(upload_path)
        
        # Step 1 & 2: Extract text
        resume_text = extract_text_from_pdf(upload_path)
        
        # Step 3, 4, 5, 6: Perform analysis and scoring
        results = analyze_resume(resume_text, jd_text)
        
        # Save results to SQLite
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO analysis_history (filename, ats_score, skill_match, jd_match, word_count, result_json)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            safe_filename, 
            results['ats_score'], 
            results['metrics']['skill_score'], 
            results['metrics']['jd_score'], 
            results['statistics']['word_count'], 
            json.dumps(results)
        ))
        conn.commit()
        analysis_id = cursor.lastrowid
        conn.close()
        
        # Remove uploaded file to save disk space after successful analysis
        try:
            if os.path.exists(upload_path):
                os.remove(upload_path)
        except Exception:
            pass # Non-blocking cleanup error
            
        return redirect(url_for('result', analysis_id=analysis_id))

    except ValueError as e:
        # Handles empty/corrupt/encrypted PDF errors
        return render_template('error.html', error_message=str(e)), 400
    except Exception as e:
        # Handles unexpected processing failures
        return render_template('error.html', error_message=f"An unexpected error occurred: {str(e)}"), 500

@app.route('/result/<int:analysis_id>')
def result(analysis_id):
    """
    Renders the detailed dashboard for a specific analysis record.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT filename, result_json, analysis_date FROM analysis_history WHERE id = ?', (analysis_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return render_template('error.html', error_message="Analysis report not found."), 404
        
    results = json.loads(row['result_json'])
    
    # Format date
    try:
        date_obj = datetime.strptime(row['analysis_date'], '%Y-%m-%d %H:%M:%S')
        formatted_date = date_obj.strftime('%B %d, %Y %I:%M %p')
    except Exception:
        formatted_date = row['analysis_date']
        
    return render_template('result.html', results=results, filename=row['filename'], date=formatted_date, analysis_id=analysis_id)

@app.route('/export/<int:analysis_id>')
def export(analysis_id):
    """
    Generates and downloads a professionally styled PDF report.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT filename, result_json, analysis_date FROM analysis_history WHERE id = ?', (analysis_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return render_template('error.html', error_message="Report details not found. Cannot export."), 404
        
    results = json.loads(row['result_json'])
    
    # Format current date to build report naming syntax: resume_report_YYYYMMDD_HHMM.pdf
    date_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_filename = f"resume_report_{date_str}.pdf"
    
    # Temporary directory path within the workspace
    reports_dir = os.path.join(app.config['BASE_DIR'], 'scratch')
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, report_filename)
    
    try:
        generate_pdf_report(report_path, results, row['filename'])
        return send_file(report_path, as_attachment=True, download_name=report_filename)
    except Exception as e:
        return render_template('error.html', error_message=f"Failed to generate PDF report: {str(e)}"), 500

@app.errorhandler(413)
@app.errorhandler(RequestEntityTooLarge)
def file_too_large(e):
    """
    Custom handler for files exceeding the 5 MB limit.
    """
    return render_template('error.html', error_message="File size limit exceeded. Max size allowed is 5 MB."), 413

if __name__ == '__main__':
    app.run(debug=True)
