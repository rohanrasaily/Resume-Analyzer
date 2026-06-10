# AI Resume Analyzer & ATS Optimizer

A high-fidelity, premium web application built with Python, Flask, SQLite, and modern PDF utilities. It analyzes uploaded resume PDFs against industry standards and optional Job Descriptions, evaluating them for Applicant Tracking System (ATS) compatibility.

The system evaluates word count, formatting indicators, contact sections, and professional links, and uses optimized regular expressions to detect and categorize skills. It displays an interactive dashboard with detailed scores, grades, and a dynamic "Resume Strength Meter" before offering printable PDF reports and storing past results.

---

## Key Features

1. **Robust Security Boundaries**
   - Strictly validates `.pdf` file types.
   - Enforces a **5 MB max file size** directly on the server.
   - Checks for and rejects encrypted or password-protected PDFs.
   - Sanitizes all uploaded filenames.
2. **Dynamic Keyword & Skill Detection**
   - Scans resumes using robust word boundary regex patterns (`r"\b...\b"`) to eliminate false positives.
   - Groups matched skills into **Languages**, **Frameworks**, **Databases**, **Tools**, **Cloud**, and **Soft Skills**.
   - Filters out English stop-words when parsing Job Descriptions to dynamically extract required keywords.
3. **Comprehensive ATS Scoring Model**
   - **Skill Match (30 pts)**: Technical keywords overlap.
   - **JD Match (30 pts)**: Overlap against custom Job Description (or default parameters).
   - **Resume Sections (20 pts)**: Detects Summary, Education, Skills, Projects, Experience, Certifications, and Achievements.
   - **ATS Readiness (20 pts)**: Validates word count (450–800 words), professional links (GitHub, LinkedIn), and contact details (email, phone).
4. **Interactive Dashboard & Grade Card**
   - Displays a clean visual progress ring showing the final score.
   - Computes a letter grade (`A+`, `A`, `B`, `C`, or `D`).
   - Uses a **Resume Strength Meter** to contrast strengths vs. weak areas.
   - Displays word-length recommendations and categorized tags.
5. **PDF Report Export**
   - Dynamically compiles details into a printable, beautifully structured report named dynamically (`resume_report_YYYYMMDD_HHMMSS.pdf`) using `reportlab`.
6. **SQLite History Logging**
   - Logs metrics from past runs to a local database (`database/history.db`) so users can check past analyses.

---

## Directory Structure

```text
resume-analyzer/
│
├── app.py                  # Main Flask entrypoint, routes, and DB initialization
├── config.py               # Central configuration settings
├── requirements.txt        # Project dependencies (Flask, pypdf, reportlab)
├── README.md               # Project documentation
│
├── database/               # Local SQLite database folder
│   └── history.db
│
├── uploads/                # Directory for temporary file uploads (auto-cleaned)
│
├── static/                 # Static asset files
│   ├── style.css           # Premium Dark Glassmorphism CSS variables & layout
│   └── script.js           # Client-side file validation & drag-and-drop triggers
│
├── templates/              # HTML layout structures
│   ├── index.html          # Main form & history explorer page
│   ├── result.html         # Analysis dashboard metrics page
│   └── error.html          # Custom error boundary alerts page
│
├── utils/                  # Core utility algorithms
│   ├── pdf_reader.py       # Reads PDF text, checks encryption, counts words
│   ├── skill_checker.py    # Matches categorized skills and JDs using regex
│   ├── scorer.py           # Calculates scores, grades, and suggestions
│   └── report_generator.py # Generates printable PDF reports via reportlab
│
└── tests/                  # Mock testing assets
    └── test_resume.py      # Automated test runner verifying core components
```

---

## Technology Stack

- **Backend**: Python 3, Flask
- **Text Processing**: `pypdf`, Regex (`re`)
- **PDF Generation**: `reportlab`
- **Database**: SQLite3
- **Frontend**: HTML5, Vanilla CSS3 (Custom Variables, CSS Grid/Flexbox, Keyframes), JavaScript (ES6)

---

## Getting Started

### Prerequisites

Make sure you have **Python 3.8+** installed.

### Installation

1. Clone or open the repository files.
2. Open your terminal in the project directory and install the requirements:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

1. Launch the Flask server:
   ```bash
   python app.py
   ```
2. Open your web browser and navigate to:
   ```text
   http://127.0.0.1:5000/
   ```

---

## Testing Core Logic

We have included an automated test suite under `tests/test_resume.py` that checks:
1. PDF extraction and sanitization.
2. Categorized regex skill matching.
3. Scoring math transparency.
4. Stop-words filtering.

You can execute the test suite by running:
```bash
python -m unittest tests.test_resume
```

---

## Future Roadmap

- **Resume vs Job Description Similarity**: Add Cosine Similarity matching algorithms to show direct semantic matches.
- **Resume Keyword Highlighting**: Visually highlight where key terms appear on the screen.
- **AI-Powered Review Enhancements**: Hook in LLMs (e.g. Gemini, OpenAI) to generate personalized rewrites for weak bullets.
- **Deployment**: Configured to run on platforms like Render, Railway, or Heroku.
