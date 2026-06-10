import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def create_resume_pdf(pdf_path, name, content_blocks):
    """
    Creates a styled mock resume PDF for testing.
    """
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    styles = getSampleStyleSheet()
    
    name_style = ParagraphStyle(
        'ResumeName',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#0f172a'),
        spaceAfter=4
    )
    
    contact_style = ParagraphStyle(
        'ResumeContact',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#475569'),
        spaceAfter=15
    )
    
    h1_style = ParagraphStyle(
        'ResumeH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1e40af'),
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'ResumeBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor('#334155'),
        spaceAfter=4
    )
    
    story = []
    story.append(Paragraph(name, name_style))
    story.append(Paragraph(content_blocks['contact'], contact_style))
    
    for section_name, text in content_blocks['sections'].items():
        story.append(Paragraph(section_name, h1_style))
        # Split text by newlines and add paragraphs
        for line in text.split('\n'):
            line_str = line.strip()
            if line_str:
                story.append(Paragraph(line_str, body_style))
        story.append(Spacer(1, 6))
        
    doc.build(story)

def generate_all():
    os.makedirs('sample_data', exist_ok=True)
    
    # 1. GOOD RESUME (high skill overlap, social links, action verbs, ideal length ~530 words)
    good_blocks = {
        'contact': 'john.developer@email.com  |  (555) 019-2834  |  github.com/johndev  |  linkedin.com/in/johndeveloper',
        'sections': {
            'Professional Summary': 
                'Passionate and results-driven Software Engineer with over 2 years of hands-on experience designing, building, and deploying robust web applications. Adept at leveraging modern languages and frameworks to deliver high-quality backend APIs and responsive user interfaces. Proven track record of optimizing database systems and working in collaborative Agile teams.',
            'Technical Skills':
                '<b>Languages:</b> Python, JavaScript, TypeScript, SQL, HTML, CSS, C++<br/>'
                '<b>Frameworks:</b> Flask, React, Node.js, Next.js, Bootstrap, Tailwind CSS<br/>'
                '<b>Databases:</b> PostgreSQL, MySQL, SQLite, MongoDB, Redis<br/>'
                '<b>Tools & Cloud:</b> Git, GitHub, Docker, Jenkins, AWS, Postman, Linux, Bash<br/>'
                '<b>Soft Skills:</b> Teamwork, Problem Solving, Communication, Collaboration',
            'Projects':
                '<b>E-Commerce Web Application (React & Flask)</b><br/>'
                '- Developed and designed a full-stack e-commerce marketplace supporting 10,000+ monthly active users.<br/>'
                '- Implemented secure REST API endpoints in Python using Flask and integrated Stripe for payment processing.<br/>'
                '- Managed database migrations and optimized SQL queries in PostgreSQL, reducing load times by 35%.<br/>'
                '- Dockerized the application to streamline deployment across development and staging environments.<br/><br/>'
                '<b>CI/CD Build Automation Tool (Python & Git)</b><br/>'
                '- Built a custom command-line tool in Python to automate package builds and trigger unit tests upon Git commits.<br/>'
                '- Created integration webhooks linked with GitHub APIs for real-time pull request status checks.',
            'Work Experience':
                '<b>Software Engineer Intern</b> - Tech Solutions Inc. (June 2023 - Present)<br/>'
                '- Developed backend microservices using Python, FastAPI, and PostgreSQL, increasing system reliability.<br/>'
                '- Designed responsive user interfaces in React, working closely with UX design teams.<br/>'
                '- Participated in daily standups and sprint planning within a fast-paced Agile Scrum team.<br/>'
                '- Conducted code reviews and wrote automated unit tests to ensure high test coverage.',
            'Education':
                '<b>Bachelor of Science in Computer Science</b> (Graduated May 2024)<br/>'
                'State University, Honors Graduate, GPA: 3.8/4.0',
            'Certifications':
                '- AWS Certified Solutions Architect (Associate)<br/>'
                '- Professional Scrum Master I (PSM I)'
        }
    }
    
    # 2. AVERAGE RESUME (medium skills, missing certifications/achievements, ~320 words)
    average_blocks = {
        'contact': 'alex.smith@email.com  |  (555) 045-6789  |  linkedin.com/in/alexsmith',
        'sections': {
            'Summary':
                'Junior developer seeking a position as a Software Engineer. Experienced in Python and web design. Quick learner who works well in teams.',
            'Education':
                'Degree in Information Technology - City College (2020 - 2024)',
            'Skills':
                'Programming: Python, Java, HTML, CSS, SQL<br/>'
                'Databases: MySQL<br/>'
                'Tools: Git, Excel',
            'Projects':
                '<b>Personal Blog Website</b><br/>'
                '- Created a personal blog site using HTML, CSS, and Python Flask.<br/>'
                '- Added database tables using SQLite to store blog posts.<br/>'
                '- Hosted the website on Heroku.',
            'Experience':
                '<b>IT Assistant</b> - College Helpdesk (2022 - 2024)<br/>'
                '- Solved hardware and software troubleshooting requests from students and faculty.<br/>'
                '- Managed office databases and compiled spreadsheets using Excel.'
        }
    }
    
    # 3. POOR RESUME (very short, missing links, missing projects/experience, ~85 words)
    poor_blocks = {
        'contact': 'jane.doe@email.com',
        'sections': {
            'Objective':
                'To get a job as a coder where I can use my skills.',
            'Education':
                'High School Diploma - West High School<br/>'
                'Some college courses in programming',
            'Skills':
                'Coding, Word, typing fast',
            'Interests':
                'Gaming, reading, and writing blogs'
        }
    }

    create_resume_pdf('sample_data/good_resume.pdf', 'John Developer', good_blocks)
    create_resume_pdf('sample_data/average_resume.pdf', 'Alex Smith', average_blocks)
    create_resume_pdf('sample_data/poor_resume.pdf', 'Jane Doe', poor_blocks)
    print("Sample resumes generated successfully in 'sample_data/' folder.")

if __name__ == '__main__':
    generate_all()
