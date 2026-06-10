import unittest
from utils.skill_checker import match_term, check_resume_skills, extract_keywords_from_jd, detect_sections
from utils.scorer import analyze_resume

class TestResumeAnalyzer(unittest.TestCase):
    
    def setUp(self):
        # Sample mock resume text for a candidate
        self.mock_resume_text = """
        John Doe
        john.doe@email.com | (123) 456-7890 | github.com/johndoe | linkedin.com/in/johndoe
        
        Professional Summary
        Detail-oriented, ambitious and highly motivated Software Engineer with 2 years of professional hands-on experience designing, developing, testing, and deploying scalable web applications. Proven track record of creating efficient REST APIs, managing relational and non-relational database architectures, and engineering responsive user interfaces. Enthusiastic collaborator with a strong foundation in computer science and software development principles, seeking to contribute to high-impact software solutions in a fast-paced development environment.
        
        Education
        Bachelor of Science in Computer Science - State University (2020 - 2024)
        Relevant Coursework: Data Structures, Analysis of Algorithms, Database Systems, Software Engineering, Distributed Systems, Web Development
        
        Technical Skills
        Languages: Python, Java, C++, SQL, HTML, CSS
        Frameworks: Flask, React, Node.js, Tailwind
        Databases: PostgreSQL, MongoDB, Redis
        Tools: Git, GitHub, Docker, Postman, Jenkins
        Cloud: AWS
        Soft Skills: Teamwork, Problem Solving, Communication
        
        Projects
        E-Commerce Web App (Flask & React):
        - Built, structured, and deployed a robust full-stack e-commerce web application using Flask and React, processing over 100 orders daily.
        - Designed and optimized complex database tables in PostgreSQL and minimized query response times by 40% through indexing.
        - Integrated Stripe API for secure credit card payments, managing transaction workflows, refund requests, and webhook notifications.
        - Set up Docker containers for both backend and frontend components, creating local environments that mirror production environments.
        - Handled application deployment on AWS using ECS and load balancers to ensure high availability and horizontal scaling.
        
        Chat Application (Node.js & WebSockets):
        - Created a real-time chat application with group channels and direct messaging capabilities.
        - Designed custom event-driven communication channels using WebSockets to ensure sub-second latency.
        - Stored messaging history and user profiles in MongoDB and integrated Redis for caching active user sessions.
        
        Experience
        Software Engineering Intern - Tech Corp (Summer 2023):
        - Developed and optimized secure REST APIs using Python and Flask to support mobile and web client dashboards.
        - Implemented automated CI/CD pipelines using Jenkins to run unit tests and trigger staging deployments upon pull request approvals.
        - Worked in a collaborative Agile Scrum team, using Git for version control and JIRA for sprint backlog management.
        - Conducted comprehensive code reviews, identified bugs, and wrote unit tests in pytest to increase overall test coverage by 20%.
        - Solved technical debt issues by refactoring legacy code modules, enhancing code readability and processing speed.
        - Designed database migration scripts to transition schema adjustments safely without downtime.
        - Delivered weekly presentations of prototype features to product managers and senior engineering stakeholders.
        """
        
        # Sample Job Description
        self.mock_jd_text = """
        We are seeking a Python Software Engineer with experience in web development.
        Required Skills:
        - Experience with Python, Flask, and React is mandatory.
        - Knowledge of databases like PostgreSQL or MySQL.
        - Git version control and Docker.
        - AWS cloud deployment is a plus.
        - Strong communication and teamwork skills.
        """

    def test_term_matching(self):
        """
        Tests the word boundary term matching, validating standard alphanumeric terms
        and terms containing symbols like C++ or Node.js.
        """
        text = "I am a C++ programmer and work with Node.js and Python."
        self.assertTrue(match_term(text, "C++"))
        self.assertTrue(match_term(text, "Node.js"))
        self.assertTrue(match_term(text, "Python"))
        
        # Test word boundaries
        self.assertFalse(match_term(text, "Go"))  # 'go' is not in text
        self.assertFalse(match_term(text, "Py"))  # 'py' is substring, but shouldn't match due to boundaries

    def test_skill_detection(self):
        """
        Tests that skills are correctly extracted from resume text and categorized.
        """
        matched_by_cat, flat_matched = check_resume_skills(self.mock_resume_text)
        
        self.assertIn("Python", matched_by_cat["Languages"])
        self.assertIn("Java", matched_by_cat["Languages"])
        self.assertIn("C++", matched_by_cat["Languages"])
        
        self.assertIn("Flask", matched_by_cat["Frameworks"])
        self.assertIn("React", matched_by_cat["Frameworks"])
        
        self.assertIn("PostgreSQL", matched_by_cat["Databases"])
        self.assertIn("AWS", matched_by_cat["Cloud"])
        self.assertIn("Teamwork", matched_by_cat["Soft Skills"])
        
        self.assertTrue(len(flat_matched) >= 10)

    def test_jd_keyword_extraction(self):
        """
        Tests that stop words are correctly filtered out and key terms are extracted
        from Job Descriptions.
        """
        keywords = extract_keywords_from_jd(self.mock_jd_text)
        
        # Extracted keywords should contain core skills from the JD
        self.assertIn("python", keywords)
        self.assertIn("flask", keywords)
        self.assertIn("react", keywords)
        self.assertIn("postgresql", keywords)
        self.assertIn("git", keywords)
        self.assertIn("docker", keywords)
        self.assertIn("aws", keywords)
        
        # Common professional terms
        self.assertIn("communication", keywords)
        self.assertIn("teamwork", keywords)
        
        # Filtered stop words should NOT be in keywords
        self.assertNotIn("we", keywords)
        self.assertNotIn("with", keywords)
        self.assertNotIn("and", keywords)

    def test_section_detection(self):
        """
        Tests that headings indicating standard sections are detected.
        """
        sections = detect_sections(self.mock_resume_text)
        
        self.assertTrue(sections["Summary"])
        self.assertTrue(sections["Education"])
        self.assertTrue(sections["Skills"])
        self.assertTrue(sections["Projects"])
        self.assertTrue(sections["Experience"])
        self.assertFalse(sections["Certifications"]) # Not in mock text

    def test_boundary_section_detection(self):
        """
        Tests that section headings are successfully detected even when merged inline
        with surrounding text due to PDF extraction quirks (preceded by spaces/dots/semicolons).
        """
        text = "address real-world issues. Projects Facial Recognition... some text; Certifications Certified in cloud"
        sections = detect_sections(text)
        self.assertTrue(sections["Projects"])
        self.assertTrue(sections["Certifications"])
        self.assertFalse(sections["Experience"])

    def test_resume_scoring_model(self):
        """
        Tests the scoring model math, ensuring it outputs a reasonable score and grade.
        """
        results = analyze_resume(self.mock_resume_text, self.mock_jd_text)
        
        self.assertGreaterEqual(results["ats_score"], 0)
        self.assertLessEqual(results["ats_score"], 100)
        
        # John Doe has a great resume: links, sections, word count, skills.
        # Score should be very high (Grade A or A+)
        self.assertIn(results["grade"], ["A", "A+"])
        
        # Check breakdown existence
        self.assertIn("skill_score", results["metrics"])
        self.assertIn("jd_score", results["metrics"])
        self.assertIn("section_score", results["metrics"])
        self.assertIn("ats_readiness_score", results["metrics"])
        
        # Validate metadata statistics
        self.assertTrue(results["statistics"]["word_count"] > 100)
        self.assertTrue(results["statistics"]["has_jd"])

if __name__ == '__main__':
    unittest.main()
