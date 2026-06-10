"""
ml_engine.py
============
NLP and ML analysis engine for the Resume Analyzer.

Contains three analysis systems:

1. TF-IDF Cosine Similarity — semantic overlap between resume and JD text
2. Domain Scoring Engine    — keyword-density scoring across 4 tech domains
3. MultinomialNB Classifier — scikit-learn text classification pipeline
4. Skill Gap Analysis       — JD vs resume skill diffing
"""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import numpy as np

# ---------------------------------------------------------------------------
# Domain keyword dictionaries
# These represent the honest signal of domain strength.
# Each list is intentionally broad to maximize recall.
# ---------------------------------------------------------------------------
DOMAIN_KEYWORDS = {
    "Web Development": [
        "html", "css", "javascript", "typescript", "react", "angular", "vue",
        "flask", "django", "fastapi", "node", "express", "next", "tailwind",
        "bootstrap", "jquery", "php", "ruby", "rails", "rest api", "graphql",
        "webpack", "vite", "sass", "less", "web", "frontend", "backend",
        "full stack", "fullstack", "responsive", "ui", "ux", "dom", "http",
        "websocket", "oauth", "jwt", "nginx", "apache", "heroku", "netlify",
        "vercel", "asp.net", "spring boot"
    ],
    "Data Science & AI": [
        "machine learning", "deep learning", "neural network", "nlp",
        "natural language processing", "computer vision", "pandas", "numpy",
        "scikit-learn", "sklearn", "tensorflow", "keras", "pytorch",
        "matplotlib", "seaborn", "plotly", "data analysis", "data science",
        "feature engineering", "model training", "regression", "classification",
        "clustering", "random forest", "gradient boosting", "xgboost",
        "jupyter", "notebook", "r", "rstudio", "statistics", "probability",
        "bigquery", "spark", "hadoop", "airflow", "mlops", "huggingface",
        "transformers", "llm", "generative ai", "openai", "gemini"
    ],
    "DevOps & Cloud": [
        "docker", "kubernetes", "k8s", "jenkins", "ci/cd", "github actions",
        "gitlab ci", "terraform", "ansible", "chef", "puppet", "aws",
        "azure", "gcp", "google cloud", "cloudformation", "helm",
        "prometheus", "grafana", "elk", "elasticsearch", "logstash",
        "kibana", "linux", "bash", "shell", "scripting", "nginx", "apache",
        "microservices", "service mesh", "istio", "devops", "sre",
        "reliability", "monitoring", "alerting", "infrastructure",
        "deployment", "pipeline", "argocd", "vault", "networking",
        "vpc", "load balancer", "auto scaling", "lambda", "serverless"
    ],
    "Mobile Development": [
        "android", "ios", "swift", "kotlin", "flutter", "dart", "react native",
        "expo", "xcode", "android studio", "mobile", "app", "play store",
        "app store", "firebase", "push notification", "offline", "sqlite",
        "realm", "mvvm", "mvc", "jetpack", "compose", "swiftui", "objective-c",
        "phonegap", "cordova", "capacitor", "pwa", "progressive web"
    ]
}

# ---------------------------------------------------------------------------
# MultinomialNB Training Corpus
# Each entry is a realistic job description / profile paragraph.
# Using paragraph-length examples rather than single keywords so
# the TF-IDF vocabulary is meaningful.
# ---------------------------------------------------------------------------
NB_TRAINING_CORPUS = [
    # Web Development (label=0)
    ("Developed full-stack web applications using React for the frontend and Django REST framework for the backend. "
     "Built responsive UI components in HTML, CSS, JavaScript, and Tailwind CSS. Managed REST APIs, JWT authentication, "
     "and deployed on Heroku. Used Git and GitHub for version control.", 0),

    ("Created and maintained multiple Flask microservices with PostgreSQL databases. "
     "Implemented OAuth2 login flows, GraphQL APIs, and WebSocket real-time notifications. "
     "Designed responsive layouts with Bootstrap and Vanilla CSS. Worked in Agile sprints.", 0),

    ("Frontend developer experienced in React, Angular, and Vue.js. Built dynamic SPAs with TypeScript, "
     "Webpack, and Vite. Collaborated with UX designers to implement Figma mockups using Tailwind CSS. "
     "Worked on SEO optimization, lazy loading, and Core Web Vitals.", 0),

    ("Backend Engineer with strong experience in Node.js, Express, and MongoDB. "
     "Designed scalable REST APIs, handled authentication with JWT, rate limiting, and caching with Redis. "
     "Containerized services with Docker and deployed on AWS EC2 instances.", 0),

    ("Full stack developer building SaaS platforms with Next.js and FastAPI. Implemented server-side rendering, "
     "API routes, and Stripe payment integration. Used PostgreSQL with SQLAlchemy ORM and deployed to Vercel.", 0),

    # Data Science & AI (label=1)
    ("Data scientist with expertise in machine learning, deep learning, and NLP. "
     "Built classification and regression models using scikit-learn, XGBoost, and TensorFlow. "
     "Performed feature engineering, hyperparameter tuning with GridSearchCV, and model evaluation.", 1),

    ("Trained transformer-based NLP models using HuggingFace for sentiment analysis and named entity recognition. "
     "Used PyTorch for fine-tuning LLMs. Processed large datasets in Pandas and NumPy. "
     "Visualised insights with Matplotlib and Seaborn in Jupyter Notebooks.", 1),

    ("Applied machine learning to predict customer churn using Random Forest and Gradient Boosting. "
     "Conducted exploratory data analysis (EDA) using statistical methods. "
     "Built interactive dashboards with Plotly and deployed models via Flask APIs.", 1),

    ("Computer vision engineer implementing object detection with YOLO and image segmentation with U-Net. "
     "Trained convolutional neural networks using TensorFlow and Keras on GPU clusters. "
     "Processed image datasets using OpenCV and Albumentations for augmentation.", 1),

    ("MLOps engineer managing the end-to-end ML lifecycle using MLflow for experiment tracking and Airflow for pipelines. "
     "Deployed models using Kubernetes and monitored drift with Prometheus and Grafana. "
     "Used BigQuery and Spark for large-scale data processing.", 1),

    # DevOps & Cloud (label=2)
    ("DevOps engineer managing CI/CD pipelines using Jenkins and GitHub Actions. "
     "Containerized applications with Docker and orchestrated with Kubernetes (k8s). "
     "Provisioned cloud infrastructure on AWS using Terraform and CloudFormation.", 2),

    ("Site Reliability Engineer (SRE) responsible for service uptime, incident response, and automation. "
     "Maintained Prometheus and Grafana monitoring dashboards. Managed Kubernetes clusters, "
     "Helm charts, and deployed using ArgoCD GitOps workflows.", 2),

    ("Cloud engineer specializing in AWS services: EC2, S3, Lambda, RDS, VPC, ECS, and Load Balancers. "
     "Used Ansible and Puppet for configuration management. Managed networking, security groups, and IAM policies. "
     "Built serverless architectures using AWS Lambda and Step Functions.", 2),

    ("Infrastructure engineer building secure Azure DevOps pipelines with automated testing gates. "
     "Deployed microservices on AKS (Azure Kubernetes Service). Used Terraform for IaC and Vault for secrets management. "
     "Set up ELK stack (Elasticsearch, Logstash, Kibana) for log aggregation.", 2),

    ("Linux system administrator with strong Bash and Python scripting skills. "
     "Configured Nginx reverse proxies, managed SSL/TLS certificates, and automated backups. "
     "Monitored system health with Grafana and set up alerting with PagerDuty.", 2),

    # Mobile Development (label=3)
    ("Android developer building native apps in Kotlin using Jetpack Compose, MVVM architecture, and Room database. "
     "Integrated Firebase for push notifications, analytics, and authentication. "
     "Published apps to the Google Play Store with 50,000+ downloads.", 3),

    ("iOS developer with 3 years of Swift and SwiftUI experience. Built iPad and iPhone apps following "
     "Apple Human Interface Guidelines. Used CoreData, CloudKit, and Combine framework. "
     "Submitted apps to the App Store with App Store Connect.", 3),

    ("Cross-platform mobile developer using Flutter and Dart. Built beautiful, performant UIs for Android and iOS "
     "from a single codebase. Integrated REST APIs, local SQLite storage with sqflite, and Firebase services. "
     "Published to both Google Play and App Store.", 3),

    ("React Native developer building hybrid mobile applications with Expo. "
     "Implemented offline-first architecture with Redux, AsyncStorage, and background sync. "
     "Used CodePush for over-the-air updates and integrated native modules.", 3),

    ("Mobile engineer experienced in both Android (Kotlin/Java) and iOS (Swift/Objective-C). "
     "Worked on e-commerce apps with payment gateways, push notifications, and deep linking. "
     "Used Fastlane for CI/CD automation of mobile builds.", 3),
]

DOMAIN_LABELS = {0: "Web Development", 1: "Data Science & AI", 2: "DevOps & Cloud", 3: "Mobile Development"}

# ---------------------------------------------------------------------------
# Build and cache the MultinomialNB pipeline at import time
# This avoids re-training on every request
# ---------------------------------------------------------------------------
def _build_nb_pipeline():
    texts = [t for t, _ in NB_TRAINING_CORPUS]
    labels = [l for _, l in NB_TRAINING_CORPUS]
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', ngram_range=(1, 2), min_df=1)),
        ('clf', MultinomialNB(alpha=0.1))
    ])
    pipeline.fit(texts, labels)
    return pipeline

_NB_PIPELINE = _build_nb_pipeline()

# ---------------------------------------------------------------------------
# 1. TF-IDF Cosine Similarity
# ---------------------------------------------------------------------------
def calculate_cosine_similarity(resume_text, jd_text):
    """
    Computes semantic similarity between resume and job description
    using TF-IDF vectorisation and cosine similarity.

    Returns:
        float: similarity percentage (0-100)
    """
    if not resume_text or not jd_text:
        return 0.0
    try:
        vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform([resume_text.lower(), jd_text.lower()])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
        return round(float(similarity[0][0]) * 100, 1)
    except Exception:
        return 0.0

# ---------------------------------------------------------------------------
# 2. Domain Scoring Engine (honest, keyword-density based)
# ---------------------------------------------------------------------------
def predict_domain_scores(resume_text):
    """
    Scores the resume against each domain using keyword density analysis.
    More honest and often more accurate than a small handcrafted ML model.

    Returns:
        dict: {
            'domain_scores': {'Web Development': 82, ...},
            'primary_domain': 'Web Development',
            'confidence': 82,
            'all_domains_ranked': [('Web Development', 82), ...]
        }
    """
    text_lower = resume_text.lower()
    words = set(re.findall(r'\b\w+\b', text_lower))
    
    # Add bigrams (two-word phrases) for multi-word terms like "machine learning"
    bigrams = set()
    word_list = re.findall(r'\b\w+\b', text_lower)
    for i in range(len(word_list) - 1):
        bigrams.add(f"{word_list[i]} {word_list[i+1]}")
    all_tokens = words | bigrams

    raw_scores = {}
    for domain, keywords in DOMAIN_KEYWORDS.items():
        matched = sum(1 for kw in keywords if kw in all_tokens)
        raw_scores[domain] = matched

    total_hits = sum(raw_scores.values())
    if total_hits == 0:
        # No domain keywords found at all
        return {
            'domain_scores': {d: 0 for d in DOMAIN_KEYWORDS},
            'primary_domain': 'General Software Engineering',
            'confidence': 0,
            'all_domains_ranked': []
        }

    # Convert to percentage of total domain hits
    percentages = {
        domain: round((score / total_hits) * 100)
        for domain, score in raw_scores.items()
    }

    ranked = sorted(percentages.items(), key=lambda x: x[1], reverse=True)
    primary_domain, confidence = ranked[0]

    return {
        'domain_scores': percentages,
        'primary_domain': primary_domain,
        'confidence': confidence,
        'all_domains_ranked': ranked
    }

# ---------------------------------------------------------------------------
# 3. MultinomialNB Text Classification
# ---------------------------------------------------------------------------
def classify_domain_nb(resume_text):
    """
    Uses the pre-trained TF-IDF + MultinomialNB pipeline to classify
    the resume into a primary domain.

    Returns:
        dict: {
            'predicted_label': 'Web Development',
            'probabilities': {'Web Development': 45.2, ...}
        }
    """
    if not resume_text or len(resume_text.strip()) < 30:
        return {'predicted_label': 'Unknown', 'probabilities': {}}

    try:
        probs = _NB_PIPELINE.predict_proba([resume_text])[0]
        label_idx = int(np.argmax(probs))
        predicted_label = DOMAIN_LABELS[label_idx]
        prob_dict = {
            DOMAIN_LABELS[i]: round(float(p) * 100, 1)
            for i, p in enumerate(probs)
        }
        return {
            'predicted_label': predicted_label,
            'probabilities': prob_dict
        }
    except Exception as e:
        return {'predicted_label': 'Unknown', 'probabilities': {}, 'error': str(e)}

# ---------------------------------------------------------------------------
# 4. Skill Gap Analysis
# ---------------------------------------------------------------------------
def compute_skill_gap(resume_text, jd_text, matched_skills_flat):
    """
    Compares skills extracted from the Job Description against those
    found in the resume to highlight critical missing skills.

    Returns:
        dict: {
            'jd_skills_found': ['Python', 'SQL', ...],
            'resume_has': ['Python', 'SQL'],
            'critical_missing': ['Docker', 'AWS'],
            'gap_percentage': 40.0
        }
    """
    if not jd_text or not jd_text.strip():
        return {
            'jd_skills_found': [],
            'resume_has': [],
            'critical_missing': [],
            'gap_percentage': 0.0
        }

    jd_lower = jd_text.lower()
    all_skills_flat = [
        kw.lower()
        for domain_kws in DOMAIN_KEYWORDS.values()
        for kw in domain_kws
    ]

    # Detect which skills appear in the JD (by presence, not full TF-IDF)
    word_list = re.findall(r'\b\w+\b', jd_lower)
    jd_bigrams = set()
    for i in range(len(word_list) - 1):
        jd_bigrams.add(f"{word_list[i]} {word_list[i+1]}")
    jd_tokens = set(word_list) | jd_bigrams

    jd_skills = [skill for skill in all_skills_flat if skill in jd_tokens]
    jd_skills = sorted(set(jd_skills))  # Deduplicate

    # Which of those does the resume have?
    resume_lower = resume_text.lower()
    resume_word_list = re.findall(r'\b\w+\b', resume_lower)
    resume_bigrams = set()
    for i in range(len(resume_word_list) - 1):
        resume_bigrams.add(f"{resume_word_list[i]} {resume_word_list[i+1]}")
    resume_tokens = set(resume_word_list) | resume_bigrams

    resume_has = [skill for skill in jd_skills if skill in resume_tokens]
    critical_missing = [skill for skill in jd_skills if skill not in resume_tokens]

    gap_pct = round((len(critical_missing) / len(jd_skills)) * 100, 1) if jd_skills else 0.0

    return {
        'jd_skills_found': jd_skills,
        'resume_has': resume_has,
        'critical_missing': critical_missing[:12],  # Cap at 12 most relevant
        'gap_percentage': gap_pct
    }
