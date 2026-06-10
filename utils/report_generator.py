from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

def generate_pdf_report(pdf_path, results, original_filename):
    """
    Generates a professionally structured PDF analysis report using ReportLab.
    """
    # Create the document layout
    doc = SimpleDocTemplate(
        pdf_path, 
        pagesize=letter,
        rightMargin=54, 
        leftMargin=54,
        topMargin=54, 
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom unique styles to avoid duplicate name crashes
    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#0f172a'),
        spaceAfter=6
    )
    
    meta_style = ParagraphStyle(
        'ReportMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=20
    )
    
    h1_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=17,
        textColor=colors.HexColor('#1e3a8a'), # Dark Navy
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'ReportBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor('#334155') # Dark grey
    )
    
    bullet_style = ParagraphStyle(
        'ReportBullet',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    score_num_style = ParagraphStyle(
        'ScoreNum',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=32,
        leading=36,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#0284c7') # Cyan-Blue
    )
    
    score_lbl_style = ParagraphStyle(
        'ScoreLbl',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=11,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#64748b')
    )

    grade_val_style = ParagraphStyle(
        'GradeVal',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=32,
        leading=36,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#10b981') # Green
    )

    story = []
    
    # 1. Document Title
    story.append(Paragraph("ATS Resume Analysis Report", title_style))
    current_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    story.append(Paragraph(f"Analyzed File: {original_filename}   |   Date: {current_date}", meta_style))
    
    # 2. Main Metrics Table (Score & Grade side-by-side)
    score_p_num = Paragraph(str(results['ats_score']), score_num_style)
    score_p_lbl = Paragraph("ATS SCORE", score_lbl_style)
    grade_p_val = Paragraph(results['grade'], grade_val_style)
    grade_p_lbl = Paragraph("RESUME GRADE", score_lbl_style)
    
    # Nested table for score block
    score_block_table = Table([[score_p_num], [score_p_lbl]], colWidths=[120])
    score_block_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))

    # Nested table for grade block
    grade_block_table = Table([[grade_p_val], [grade_p_lbl]], colWidths=[120])
    grade_block_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))

    metrics_table = Table([[score_block_table, grade_block_table]], colWidths=[250, 250])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#e2e8f0')),
        ('INNERGRID', (0,0), (-1,-1), 1, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0,0), (-1,-1), 16),
        ('BOTTOMPADDING', (0,0), (-1,-1), 16),
    ]))
    story.append(metrics_table)
    story.append(Spacer(1, 15))

    # 3. Score Breakdown Section
    story.append(Paragraph("Category Performance Breakdown", h1_style))
    
    breakdown_data = [
        [
            Paragraph("<b>Category</b>", body_style), 
            Paragraph("<b>Weight</b>", body_style), 
            Paragraph("<b>Score Achieved</b>", body_style)
        ],
        [
            Paragraph("Skill Match Score", body_style), 
            Paragraph("30 Points Max", body_style), 
            Paragraph(f"{results['metrics']['skill_score']} / 30", body_style)
        ],
        [
            Paragraph("JD Keyword Overlap", body_style), 
            Paragraph("30 Points Max", body_style), 
            Paragraph(f"{results['metrics']['jd_score']} / 30", body_style)
        ],
        [
            Paragraph("Resume Sections Found", body_style), 
            Paragraph("20 Points Max", body_style), 
            Paragraph(f"{results['metrics']['section_score']} / 20", body_style)
        ],
        [
            Paragraph("ATS Formatting & Details", body_style), 
            Paragraph("20 Points Max", body_style), 
            Paragraph(f"{results['metrics']['ats_readiness_score']} / 20", body_style)
        ]
    ]
    
    breakdown_table = Table(breakdown_data, colWidths=[200, 150, 150])
    breakdown_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e2e8f0')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(breakdown_table)
    story.append(Spacer(1, 15))

    # 4. Strengths & Weaknesses (Parallel layout)
    story.append(Paragraph("Resume Strength Meter", h1_style))
    
    strength_paragraphs = []
    for s in results['strengths']:
        strength_paragraphs.append(Paragraph(f"&bull; {s}", bullet_style))
    if not strength_paragraphs:
        strength_paragraphs.append(Paragraph("No major strengths detected yet.", body_style))
        
    weakness_paragraphs = []
    for w in results['weak_areas']:
        weakness_paragraphs.append(Paragraph(f"&bull; {w}", bullet_style))
    if not weakness_paragraphs:
        weakness_paragraphs.append(Paragraph("No formatting issues or section omissions detected.", body_style))
        
    # Put lists into columns using a borderless table
    strength_column_cell = []
    for p in strength_paragraphs:
        strength_column_cell.append(p)
        strength_column_cell.append(Spacer(1, 4))
        
    weakness_column_cell = []
    for p in weakness_paragraphs:
        weakness_column_cell.append(p)
        weakness_column_cell.append(Spacer(1, 4))

    # Wrap cells in tables to ensure sizing
    col_data = [
        [
            Paragraph("<b>Identified Strengths</b>", ParagraphStyle('GreenTxt', parent=body_style, textColor=colors.HexColor('#10b981'))),
            Paragraph("<b>Areas for Improvement</b>", ParagraphStyle('RedTxt', parent=body_style, textColor=colors.HexColor('#ef4444')))
        ],
        [
            strength_column_cell,
            weakness_column_cell
        ]
    ]
    
    strength_table = Table(col_data, colWidths=[245, 245])
    strength_table.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f8fafc')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(strength_table)
    story.append(Spacer(1, 15))

    # 5. Categorized Skills Match
    story.append(Paragraph("Detected Skills & Technologies", h1_style))
    
    skills_content = []
    for category, skills in results['matched_skills'].items():
        if skills:
            skills_line = f"<b>{category}:</b> {', '.join(skills)}"
        else:
            skills_line = f"<b>{category}:</b> No skills detected"
        skills_content.append(Paragraph(skills_line, body_style))
        skills_content.append(Spacer(1, 4))
        
    skills_table = Table([[skills_content]], colWidths=[500])
    skills_table.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#e2e8f0')),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(skills_table)
    story.append(Spacer(1, 15))

    # 6. Actionable Suggestions
    story.append(Paragraph("Actionable Improvement Suggestions", h1_style))
    suggestions_list = []
    for idx, suggestion in enumerate(results['suggestions'], 1):
        suggestions_list.append(Paragraph(f"{idx}. {suggestion}", bullet_style))
        suggestions_list.append(Spacer(1, 4))
        
    if not suggestions_list:
        suggestions_list.append(Paragraph("Your resume is well-optimized! No suggestions available.", body_style))
        
    suggestions_table = Table([[suggestions_list]], colWidths=[500])
    suggestions_table.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(suggestions_table)
    
    # Build the document
    doc.build(story)
