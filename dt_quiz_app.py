import streamlit as st
import json
import random
import datetime
import pandas as pd
from io import BytesIO
import time
import zipfile
import io

# --- Third-party libraries ---
import gspread
from streamlit_js_eval import streamlit_js_eval
from streamlit_autorefresh import st_autorefresh

# --- PDF Generation Libraries ---
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY

# =====================================================================================
# --- 📝 CONFIGURATION & CONSTANTS ---
# =====================================================================================
APP_TITLE = "Design Thinking Quiz"
COURSE_NAME = "Design Thinking Assessment"
QUESTIONS_PER_QUIZ = 20
QUIZ_DURATION_SECONDS = 90  # 90 seconds as requested
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "dt2024"

# Venue options
VENUES = ["HIVE", "COE EV", "COE AR/VR"]

# =====================================================================================
# --- 🧠 DESIGN THINKING QUESTION BANK (70 Questions from PDF) ---
# =====================================================================================

DESIGN_THINKING_QUESTIONS = [
    # Data Synthesis & Pattern Recognition (10 questions)
    {"id": 1, "question": "What is the primary difference between analysis and synthesis in Design Thinking?", 
     "options": ["Analysis breaks down, synthesis pieces together", "Analysis is qualitative, synthesis is quantitative", 
                 "Analysis is first, synthesis is last", "Analysis is creative, synthesis is logical"], "correct": 0},
    
    {"id": 2, "question": "What are the three stages of synthesis in the Analyse phase?", 
     "options": ["Research, Design, Test", "Learnings, Themes, Insights", 
                 "Empathize, Define, Ideate", "Observe, Interpret, Ideate"], "correct": 1},
    
    {"id": 3, "question": "In the synthesis process, what is a 'Learning'?", 
     "options": ["A final conclusion", "An initial observation or quote", 
                 "A problem statement", "A solution idea"], "correct": 1},
    
    {"id": 4, "question": "What is a 'Theme' in data synthesis?", 
     "options": ["A single user quote", "A cluster of similar observations", 
                 "A final insight", "A problem statement"], "correct": 1},
    
    {"id": 5, "question": "How do insights typically emerge during synthesis?", 
     "options": ["From single observations", "From contradictions in the data", 
                 "From stakeholder requests", "From technical constraints"], "correct": 1},
    
    {"id": 6, "question": "What is deductive thinking in synthesis?", 
     "options": ["Specific to general reasoning", "General to specific reasoning", 
                 "Creative leaps to explanations", "Random pattern recognition"], "correct": 1},
    
    {"id": 7, "question": "What is inductive thinking in synthesis?", 
     "options": ["General to specific reasoning", "Specific to general reasoning", 
                 "Testing hypotheses", "Creative guessing"], "correct": 1},
    
    {"id": 8, "question": "What is abductive thinking?", 
     "options": ["Logical deduction", "Statistical analysis", 
                 "Creative leap to best explanation", "Linear reasoning"], "correct": 2},
    
    {"id": 9, "question": "What type of data is most important in the Analyse phase?", 
     "options": ["Only quantitative data", "Only qualitative data", 
                 "Both qualitative and quantitative", "Neither, only assumptions"], "correct": 2},
    
    {"id": 10, "question": "Pattern recognition in synthesis helps to:", 
     "options": ["Make data look organized", "Identify recurring themes across observations", 
                 "Create random groupings", "Avoid user feedback"], "correct": 1},
    
    # Root Cause Analysis & 5 Whys (10 questions)
    {"id": 11, "question": "What is the purpose of the 5 Whys technique?", 
     "options": ["To annoy users", "To identify root causes, not symptoms", 
                 "To create more questions", "To delay the project"], "correct": 1},
    
    {"id": 12, "question": "Do you always ask exactly 5 'Why' questions in the 5 Whys technique?", 
     "options": ["Yes, always exactly 5", "No, it depends on the problem complexity", 
                 "Yes, but sometimes 6", "No, always 3"], "correct": 1},
    
    {"id": 13, "question": "Who developed the 5 Whys technique?", 
     "options": ["Steve Jobs", "Sakichi Toyoda", "Henry Ford", "Thomas Edison"], "correct": 1},
    
    {"id": 14, "question": "The 5 Whys technique was originally used in:", 
     "options": ["Software development", "Healthcare", "Toyota Production System", "Education"], "correct": 2},
    
    {"id": 15, "question": "What is the difference between a symptom and a root cause?", 
     "options": ["They are the same", "Symptom is observable, root cause is underlying", 
                 "Symptom is hidden, root cause is visible", "No difference"], "correct": 1},
    
    {"id": 16, "question": "When applying 5 Whys, you should stop asking when:", 
     "options": ["You reach exactly 5", "You get tired", 
                 "No further logical 'Why' can be asked", "The user says stop"], "correct": 2},
    
    {"id": 17, "question": "The 5 Whys technique belongs to which category of analysis?", 
     "options": ["Statistical analysis", "Logical analysis", 
                 "Creative analysis", "Random analysis"], "correct": 1},
    
    {"id": 18, "question": "What should each answer in 5 Whys be based on?", 
     "options": ["Assumptions", "Guesses", "Facts and observations", "Opinions"], "correct": 2},
    
    {"id": 19, "question": "In the student tardiness case study, what was the root cause?", 
     "options": ["Student is lazy", "Student wakes up late", 
                 "Student has too many courses", "Student doesn't care"], "correct": 2},
    
    {"id": 20, "question": "Why is treating symptoms instead of root causes problematic?", 
     "options": ["It's faster", "Problems will recur", "It's cheaper", "It's easier"], "correct": 1},
    
    # Affinity Mapping (8 questions)
    {"id": 21, "question": "What is the primary purpose of affinity mapping?", 
     "options": ["To make data look pretty", "To organize unstructured data into patterns", 
                 "To confuse the team", "To delay decisions"], "correct": 1},
    
    {"id": 22, "question": "Affinity mapping is also known as:", 
     "options": ["The Toyota method", "The KJ method", 
                 "The Stanford method", "The Apple method"], "correct": 1},
    
    {"id": 23, "question": "What should be written on each affinity note?", 
     "options": ["Multiple ideas", "One single observation or idea", 
                 "A full paragraph", "Nothing specific"], "correct": 1},
    
    {"id": 24, "question": "When is affinity mapping most useful?", 
     "options": ["When you have structured data", "When you have large amounts of unstructured data", 
                 "When you have no data", "When the project is done"], "correct": 1},
    
    {"id": 25, "question": "What is the first step in affinity mapping?", 
     "options": ["Create groups", "Label everything", 
                 "Capture individual observations", "Make conclusions"], "correct": 2},
    
    {"id": 26, "question": "How should affinity notes be grouped?", 
     "options": ["Randomly", "By color", "Based on natural relationships", "Alphabetically"], "correct": 2},
    
    {"id": 27, "question": "Affinity mapping should be done:", 
     "options": ["Alone for best results", "Collaboratively with the team", 
                 "Only by the designer", "Only by stakeholders"], "correct": 1},
    
    {"id": 28, "question": "What makes a good label for an affinity group?", 
     "options": ["Very long and detailed", "Vague and general", 
                 "Clear and descriptive", "A single word"], "correct": 2},
    
    # Problem Statement Formulation (12 questions)
    {"id": 29, "question": "What are the three traits of a good problem statement?", 
     "options": ["Long, detailed, technical", "Human-centered, broad enough, narrow enough", 
                 "Business-focused, technical, specific", "Short, vague, flexible"], "correct": 1},
    
    {"id": 30, "question": "A problem statement should be human-centered, meaning:", 
     "options": ["It focuses on technology", "It focuses on users and their needs", 
                 "It focuses on business goals", "It focuses on competitors"], "correct": 1},
    
    {"id": 31, "question": "Why should problem statements be broad enough?", 
     "options": ["To confuse people", "To allow creative freedom", 
                 "To avoid making decisions", "To delay the project"], "correct": 1},
    
    {"id": 32, "question": "Why should problem statements be narrow enough?", 
     "options": ["To limit creativity", "To be manageable and solvable", 
                 "To make them easy", "To avoid work"], "correct": 1},
    
    {"id": 33, "question": "What is the POV statement formula?", 
     "options": ["User + Problem + Solution", "[User] needs [Need] because [Insight]", 
                 "Problem + Answer + Test", "Question + Answer + Verify"], "correct": 1},
    
    {"id": 34, "question": "In a POV statement, the NEED should be expressed as:", 
     "options": ["A noun (solution)", "An adjective", "A verb (action)", "A question"], "correct": 2},
    
    {"id": 35, "question": "In a POV statement, the INSIGHT reveals:", 
     "options": ["The solution", "Why the need matters", 
                 "What to build", "When to start"], "correct": 1},
    
    {"id": 36, "question": "What does HMW stand for?", 
     "options": ["How Many Ways", "How Might We", "How Must We", "How Maybe We"], "correct": 1},
    
    {"id": 37, "question": "Why is 'MIGHT' important in HMW questions?", 
     "options": ["It shows uncertainty", "It allows exploration of possibilities", 
                 "It shows weakness", "It delays decisions"], "correct": 1},
    
    {"id": 38, "question": "HMW questions should:", 
     "options": ["Include the solution", "Suggest one approach", 
                 "Inspire multiple solutions", "Be very technical"], "correct": 2},
    
    {"id": 39, "question": "A common pitfall in problem statements is:", 
     "options": ["Making them user-focused", "Including solutions (solution bias)", 
                 "Making them clear", "Testing them"], "correct": 1},
    
    {"id": 40, "question": "Which is a bad problem statement?", 
     "options": ["Users need quick meal solutions", "We need to build a mobile app", 
                 "Parents need confidence in decisions", "Students need accessible learning"], "correct": 1},
    
    # Conflict of Interest (8 questions)
    {"id": 41, "question": "What is a conflict of interest in problem-solving?", 
     "options": ["Team disagreements", "When satisfying one requirement makes another difficult", 
                 "Budget issues", "Time pressure"], "correct": 1},
    
    {"id": 42, "question": "How should conflicts be handled in the Define phase?", 
     "options": ["Ignore them", "Make them explicit and creative challenges", 
                 "Choose one side", "Delay decisions"], "correct": 1},
    
    {"id": 43, "question": "In the Porthos case study, what was the conflict?", 
     "options": ["Price vs quality", "Perfect fit vs no touch by tailor", 
                 "Speed vs accuracy", "Cost vs time"], "correct": 1},
    
    {"id": 44, "question": "The goal when facing conflicts is to:", 
     "options": ["Choose one requirement", "Compromise on both", 
                 "Satisfy both requirements simultaneously", "Avoid the problem"], "correct": 2},
    
    {"id": 45, "question": "A user vs. business conflict example:", 
     "options": ["Two users disagree", "Users want free service, business needs revenue", 
                 "Two businesses compete", "User wants speed and accuracy"], "correct": 1},
    
    {"id": 46, "question": "Why make conflicts explicit rather than hiding them?", 
     "options": ["To create problems", "So they can be creatively resolved", 
                 "To delay the project", "To confuse stakeholders"], "correct": 1},
    
    {"id": 47, "question": "In conflict resolution, Either/Or thinking:", 
     "options": ["Is the best approach", "Fails to find creative solutions", 
                 "Always works", "Is required"], "correct": 1},
    
    {"id": 48, "question": "Both/And thinking in conflict resolution:", 
     "options": ["Is impossible", "Seeks to satisfy both requirements", 
                 "Chooses one side", "Avoids decisions"], "correct": 1},
    
    # Problem Definition Canvas (6 questions)
    {"id": 49, "question": "The Problem Definition Canvas helps to:", 
     "options": ["Build solutions", "Comprehensively define problems", 
                 "Test prototypes", "Manage teams"], "correct": 1},
    
    {"id": 50, "question": "In the Problem Definition Canvas, the customer type should be:", 
     "options": ["Very general", "The average user", 
                 "Highly specific (the 10% extreme users)", "Anyone who might use it"], "correct": 2},
    
    {"id": 51, "question": "Why focus on extreme users in problem definition?", 
     "options": ["They are easy to find", "Their needs reveal broader audience needs", 
                 "They complain more", "They pay more"], "correct": 1},
    
    {"id": 52, "question": "Emotional impact in the canvas:", 
     "options": ["Should be ignored", "Links problem to motivation for solutions", 
                 "Is not important", "Only matters for children"], "correct": 1},
    
    {"id": 53, "question": "Quantifiable impact should be expressed in:", 
     "options": ["Vague terms", "Legible currency (time, money, health, etc.)", 
                 "Technical jargon", "Future projections"], "correct": 1},
    
    {"id": 54, "question": "Alternative solutions in the canvas show:", 
     "options": ["What we should build", "What users currently use (competitive landscape)", 
                 "Impossible options", "Future technology"], "correct": 1},
    
    # Case Studies Application (8 questions)
    {"id": 55, "question": "In the student tardiness case, the simplest solution was:", 
     "options": ["Better alarm clock", "Longer sleep", "Take fewer courses", "Skip class"], "correct": 2},
    
    {"id": 56, "question": "In the auto workshop case, what was the key reframing?", 
     "options": ["Workshop is too far → Distance customers travel is too far", 
                 "Customers are lazy → Workshop is bad", 
                 "Price is too high → Service is poor", "No reframing needed"], "correct": 0},
    
    {"id": 57, "question": "The auto workshop solution was:", 
     "options": ["Move the workshop", "Lower prices", 
                 "Offer pick-up and drop-off service", "Advertise more"], "correct": 2},
    
    {"id": 58, "question": "What lesson does the Porthos case teach?", 
     "options": ["Violence solves problems", "Creative thinking resolves paradoxes", 
                 "Avoid difficult clients", "Traditional methods always work"], "correct": 1},
    
    {"id": 59, "question": "One solution for Porthos was:", 
     "options": ["Force him to cooperate", "Get him drunk (intoxication)", 
                 "Refuse service", "Charge more"], "correct": 1},
    
    {"id": 60, "question": "The best Porthos solution was:", 
     "options": ["Intoxication", "Use old clothes", 
                 "Train a trusted companion to measure", "Use a long pole"], "correct": 2},
    
    {"id": 61, "question": "All three case studies demonstrate:", 
     "options": ["Surface vs deep analysis", "Speed over quality", 
                 "Technology solutions", "Ignoring users"], "correct": 0},
    
    {"id": 62, "question": "The common pattern across all cases is:", 
     "options": ["Business focus", "Quick solutions", 
                 "Looking beyond symptoms to root causes", "Avoiding conflict"], "correct": 2},
    
    # Integration & Best Practices (8 questions)
    {"id": 63, "question": "The Define phase connects:", 
     "options": ["Empathize to Ideate", "Ideate to Prototype", 
                 "Prototype to Test", "Test to Empathize"], "correct": 0},
    
    {"id": 64, "question": "What transfers from Empathize to Define?", 
     "options": ["Solutions", "Raw research data and empathy maps", 
                 "Prototypes", "Final products"], "correct": 1},
    
    {"id": 65, "question": "What transfers from Define to Ideate?", 
     "options": ["Research notes", "Clear problem statements and HMW questions", 
                 "Prototypes", "Test results"], "correct": 1},
    
    {"id": 66, "question": "A best practice in the Define phase is:", 
     "options": ["Work alone", "Rush to conclusions", 
                 "Embrace messiness and collaboration", "Ignore data"], "correct": 2},
    
    {"id": 67, "question": "Why should you look for contradictions in data?", 
     "options": ["To create problems", "Most powerful insights come from contradictions", 
                 "To confuse the team", "To delay progress"], "correct": 1},
    
    {"id": 68, "question": "A common pitfall is:", 
     "options": ["Too much research", "Jumping to solutions too quickly", 
                 "Too much collaboration", "Too much time on definition"], "correct": 1},
    
    {"id": 69, "question": "Analysis paralysis means:", 
     "options": ["Analyzing too fast", "Over-analyzing without reaching conclusions", 
                 "Not analyzing enough", "Analyzing perfectly"], "correct": 1},
    
    {"id": 70, "question": "Before moving to Ideate, verify that:", 
     "options": ["You have a solution", "Problem statement is clear and team aligned", 
                 "Prototype is ready", "Testing is complete"], "correct": 1}
]

# =====================================================================================
# --- ☁️ GOOGLE SHEETS HELPER FUNCTIONS ---
# =====================================================================================

def get_gspread_client():
    """Connects to Google Sheets using credentials from Streamlit secrets."""
    try:
        return gspread.service_account_from_dict(st.secrets["gcp_service_account"])
    except Exception as e:
        st.error(f"❌ Failed to connect to Google Sheets: {e}")
        return None

def initialize_spreadsheet():
    """Initializes the spreadsheet with required sheets and headers."""
    try:
        client = get_gspread_client()
        if not client:
            return False
        
        spreadsheet = client.open_by_url(st.secrets["google_sheets"]["spreadsheet_url"])
        
        # Define required sheets and their headers
        sheets_config = {
            "DesignThinking": ["timestamp", "date", "venue", "student_name", "register_number", 
                              "score", "total_questions", "percentage", "time_taken", 
                              "answers_json", "questions_json"],
            "MalpracticeLogs": ["timestamp", "date", "venue", "student_name", "register_number", "event"]
        }
        
        existing_sheets = [ws.title for ws in spreadsheet.worksheets()]
        
        for sheet_name, headers in sheets_config.items():
            if sheet_name not in existing_sheets:
                # Create new sheet
                worksheet = spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=len(headers))
                worksheet.append_row(headers)
            else:
                # Check if headers exist
                worksheet = spreadsheet.worksheet(sheet_name)
                existing_headers = worksheet.row_values(1)
                if not existing_headers or existing_headers != headers:
                    worksheet.clear()
                    worksheet.append_row(headers)
        
        return True
    except Exception as e:
        st.error(f"❌ Error initializing spreadsheet: {e}")
        return False

def save_to_gsheet(sheet_name, data_dict):
    """Saves a dictionary of data as a new row in the specified Google Sheet."""
    try:
        client = get_gspread_client()
        if not client:
            return False
        
        spreadsheet = client.open_by_url(st.secrets["google_sheets"]["spreadsheet_url"])
        ws = spreadsheet.worksheet(sheet_name)
        header = ws.row_values(1)
        row_to_insert = [data_dict.get(key, "N/A") for key in header]
        ws.append_row(row_to_insert, value_input_option='USER_ENTERED')
        return True
    except Exception as e:
        st.error(f"❌ Could not write to Google Sheets: {e}")
        return False

def get_sheet_data(sheet_name):
    """Retrieves all data from a specified sheet."""
    try:
        client = get_gspread_client()
        if not client:
            return None
        
        spreadsheet = client.open_by_url(st.secrets["google_sheets"]["spreadsheet_url"])
        ws = spreadsheet.worksheet(sheet_name)
        return pd.DataFrame(ws.get_all_records())
    except Exception as e:
        st.error(f"❌ Error reading from sheet {sheet_name}: {e}")
        return None

# =====================================================================================
# --- 📄 PDF GENERATION FUNCTIONS ---
# =====================================================================================

def create_results_pdf(session_data):
    """Generates a detailed PDF report for a single student."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        alignment=TA_CENTER,
        fontSize=20,
        textColor=colors.HexColor('#1f4788'),
        spaceAfter=12
    )
    
    header_style = ParagraphStyle(
        'CustomHeader',
        parent=styles['Heading1'],
        fontSize=14,
        textColor=colors.HexColor('#2c5282'),
        spaceAfter=12
    )
    
    # Title
    story.append(Paragraph("DESIGN THINKING ASSESSMENT", title_style))
    story.append(Paragraph("Performance Report", header_style))
    story.append(Spacer(1, 0.25 * inch))
    
    # Student Information Table
    student_info = [
        ['Student Name:', session_data.get('student_name', 'N/A')],
        ['Register Number:', session_data.get('register_number', 'N/A')],
        ['Date:', session_data.get('date', 'N/A')],
        ['Venue:', session_data.get('venue', 'N/A')],
        ['Timestamp:', session_data.get('timestamp', 'N/A')],
        ['Score:', f"<b>{session_data.get('score', '0')} / {session_data.get('total_questions', 20)}</b>"],
        ['Percentage:', f"<b>{session_data.get('percentage', '0')}%</b>"],
        ['Time Taken:', f"{session_data.get('time_taken', 'N/A')} seconds"],
        ['Result:', f"<b>{'PASS' if session_data.get('percentage', 0) >= 40 else 'FAIL'}</b>"]
    ]
    
    info_table = Table(student_info, colWidths=[2 * inch, 4 * inch])
    info_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 11),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('BACKGROUND', (0,0), (0,-1), colors.lightgrey),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ]))
    story.append(info_table)
    story.append(PageBreak())
    
    # Detailed Answer Sheet
    story.append(Paragraph("Answer Analysis", header_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # Create answer analysis table
    results_data = [['Q#', 'Your Answer', 'Correct Answer', 'Status']]
    questions = session_data.get('questions', [])
    answers = session_data.get('answers', [])
    
    for i, q in enumerate(questions):
        user_answer_idx = answers[i]
        user_answer_text = q['options'][user_answer_idx] if user_answer_idx is not None else "Not Answered"
        correct_answer_text = q['options'][q['correct']]
        
        # Truncate long answers for better formatting
        max_length = 40
        if len(user_answer_text) > max_length:
            user_answer_text = user_answer_text[:max_length] + "..."
        if len(correct_answer_text) > max_length:
            correct_answer_text = correct_answer_text[:max_length] + "..."
        
        status = "✓" if user_answer_idx == q['correct'] else "✗"
        status_color = colors.green if status == "✓" else colors.red
        
        results_data.append([
            str(i + 1),
            Paragraph(user_answer_text, styles['Normal']),
            Paragraph(correct_answer_text, styles['Normal']),
            status
        ])
    
    results_table = Table(results_data, colWidths=[0.5*inch, 2.5*inch, 2.5*inch, 0.5*inch])
    
    # Apply table styling with alternating row colors
    table_style = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (2, -1), 'LEFT'),
    ]
    
    # Add color coding for correct/incorrect answers
    for i in range(1, len(results_data)):
        if results_data[i][3] == "✓":
            table_style.append(('TEXTCOLOR', (3, i), (3, i), colors.green))
            table_style.append(('BACKGROUND', (0, i), (-1, i), colors.lightgreen))
        else:
            table_style.append(('TEXTCOLOR', (3, i), (3, i), colors.red))
            table_style.append(('BACKGROUND', (0, i), (-1, i), colors.lightpink))
    
    results_table.setStyle(TableStyle(table_style))
    story.append(results_table)
    
    # Footer
    story.append(Spacer(1, 0.5 * inch))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        alignment=TA_CENTER,
        fontSize=10,
        textColor=colors.grey
    )
    story.append(Paragraph("--- End of Report ---", footer_style))
    story.append(Paragraph(f"Generated on {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", footer_style))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

# =====================================================================================
# --- 🖥️ UI RENDERING FUNCTIONS ---
# =====================================================================================

def render_quiz_selection_page():
    """Displays initial page with student information form."""
    st.set_page_config(page_title=APP_TITLE, layout="centered", page_icon="🎯")
    
    # Custom CSS for better styling
    st.markdown("""
        <style>
        .main {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
        }
        .stButton>button {
            background-color: #4CAF50;
            color: white;
            font-weight: bold;
            border-radius: 10px;
            padding: 10px 20px;
            border: none;
            transition: all 0.3s;
        }
        .stButton>button:hover {
            background-color: #45a049;
            transform: scale(1.05);
        }
        h1 {
            color: #1f4788;
            text-align: center;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        }
        .info-box {
            background: white;
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin: 20px 0;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Check spreadsheet connection
    with st.spinner("🔄 Initializing system..."):
        connection_status = initialize_spreadsheet()
    
    if not connection_status:
        st.error("❌ Failed to connect to database. Please check your configuration.", icon="🚨")
        st.stop()
    
    # Main title with emoji
    st.markdown("<h1>🎯 DESIGN THINKING ASSESSMENT SYSTEM</h1>", unsafe_allow_html=True)
    st.markdown(f"<h3 style='text-align: center; color: #2c5282;'>{COURSE_NAME}</h3>", unsafe_allow_html=True)
    
    # Info container
    with st.container():
        st.markdown('<div class="info-box">', unsafe_allow_html=True)
        
        # Student Information Form
        st.subheader("📝 Student Registration")
        
        with st.form("student_registration", clear_on_submit=False):
            col1, col2 = st.columns(2)
            
            with col1:
                student_name = st.text_input("👤 Full Name *", placeholder="Enter your full name")
                assessment_date = st.date_input("📅 Date *", 
                                               value=datetime.date.today(),
                                               format="DD/MM/YYYY")
            
            with col2:
                register_number = st.text_input("🔢 Register Number *", placeholder="Enter your register number")
                venue = st.selectbox("📍 Venue *", options=[""] + VENUES)
            
            st.markdown("---")
            
            # Quiz Information
            st.info(f"""
            📊 **Assessment Details:**
            - **Duration:** {QUIZ_DURATION_SECONDS} seconds
            - **Questions:** {QUESTIONS_PER_QUIZ} (randomly selected from 70 questions)
            - **Passing Score:** 40%
            - **Question Type:** Multiple Choice (4 options each)
            """)
            
            st.warning("""
            ⚠️ **Important Instructions:**
            1. Do NOT switch tabs or minimize browser during the quiz
            2. Ensure stable internet connection
            3. Quiz will auto-submit when time expires
            4. Each question must be answered within the time limit
            5. No negative marking for wrong answers
            """, icon="⚠️")
            
            # Terms checkbox
            agree = st.checkbox("I understand the instructions and agree to follow the assessment rules")
            
            # Submit button
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                submit = st.form_submit_button("🚀 START ASSESSMENT", 
                                              use_container_width=True,
                                              type="primary")
            
            if submit:
                # Validation
                if not all([student_name.strip(), register_number.strip(), venue, agree]):
                    st.error("❌ Please fill all required fields and accept the terms")
                else:
                    # Store student data
                    st.session_state.student_name = student_name.strip()
                    st.session_state.register_number = register_number.strip()
                    st.session_state.assessment_date = assessment_date.strftime("%Y-%m-%d")
                    st.session_state.venue = venue
                    st.session_state.quiz_started = True
                    st.session_state.start_time = time.time()
                    
                    # Select random questions
                    st.session_state.questions = random.sample(DESIGN_THINKING_QUESTIONS, 
                                                              min(QUESTIONS_PER_QUIZ, len(DESIGN_THINKING_QUESTIONS)))
                    st.session_state.answers = [None] * len(st.session_state.questions)
                    st.session_state.current_question_index = 0
                    st.session_state.page = "quiz"
                    st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Admin access in sidebar
    render_admin_panel()

def render_quiz_page():
    """Displays the quiz interface with dark theme and timer."""
    st.set_page_config(page_title="Quiz in Progress", layout="centered", page_icon="⏱️")
    
    # Dark theme CSS
    st.markdown("""
        <style>
        .stApp {
            background-color: #1a1a2e;
        }
        .main {
            background-color: #1a1a2e;
        }
        h1, h2, h3, h4, p, label {
            color: white !important;
        }
        .stRadio > label {
            color: white !important;
        }
        .stRadio > div > label {
            color: #b8b8d0 !important;
        }
        .question-box {
            background: green;
            color: black;
            padding: 30px;
            border-radius: 15px;
            margin: 20px 0;
            min-height: 100px;
            display: flex;
            align-items: center;
        }
        .timer-box {
            background: #4CAF50;
            color: white;
            padding: 10px 20px;
            border-radius: 25px;
            text-align: center;
            font-size: 18px;
            font-weight: bold;
        }
        .stButton > button {
            background-color: transparent;
            color: white;
            border: 2px solid #4a4a68;
            border-radius: 8px;
            padding: 8px 16px;
        }
        .stButton > button:hover {
            background-color: #4a4a68;
        }
        .stButton > button[kind="primary"] {
            background-color: #4CAF50;
            border: none;
        }
        .stProgress > div > div {
            background-color: #4CAF50;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Malpractice detection
    malpractice_js = """
    <script>
    const handleVisibilityChange = () => {
        if (document.hidden) {
            window.sessionStorage.setItem('malpractice', 'true');
            document.body.innerHTML = `
                <div style='text-align: center; padding: 40px; color: red; background: #1a1a2e;'>
                    <h1>🚨 Assessment Terminated</h1>
                    <p style='font-size: 18px; color: #ff6b6b;'>Malpractice detected: Tab switching/Browser minimization</p>
                    <p style='color: #ff6b6b;'>This incident has been reported.</p>
                </div>`;
        }
    };
    window.addEventListener('visibilitychange', handleVisibilityChange, { once: true });
    </script>
    """
    st.components.v1.html(malpractice_js, height=0)
    
    # Check for malpractice
    if streamlit_js_eval(js_expressions="window.sessionStorage.getItem('malpractice')", key='malpractice_check') == 'true':
        if not st.session_state.get('malpractice_detected', False):
            st.session_state.malpractice_detected = True
            
            # Log malpractice
            log_data = {
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "date": st.session_state.assessment_date,
                "venue": st.session_state.venue,
                "student_name": st.session_state.student_name,
                "register_number": st.session_state.register_number,
                "event": "Tab switch/Browser minimized during assessment"
            }
            save_to_gsheet("MalpracticeLogs", log_data)
            st.session_state.page = "malpractice"
        st.rerun()
        return
    
    # Timer with auto-refresh - only during quiz
    if st.session_state.get('page') == 'quiz' and not st.session_state.get('quiz_completed', False):
        st_autorefresh(interval=1000, limit=None, key="quiz_timer")
    elapsed_time = time.time() - st.session_state.start_time
    remaining_time = QUIZ_DURATION_SECONDS - elapsed_time
    
    if remaining_time <= 0:
        # Stop auto-refresh before transitioning
        st.session_state.quiz_completed = True
        st.toast("⏰ Time's up! Auto-submitting your assessment...", icon="⏰")
        time.sleep(1)
        st.session_state.quiz_submitted = True
        st.session_state.page = "results"
        # Clear any auto-refresh state
        if 'quiz_timer' in st.session_state:
            del st.session_state['quiz_timer']
        st.rerun()
        return
    
    # Header with timer
    col1, col2, col3 = st.columns([2, 3, 2])
    with col1:
        st.markdown(f"<p style='color: white;'>Student: {st.session_state.venue}</p>", unsafe_allow_html=True)
    with col2:
        st.markdown("<h1 style='text-align: center; color: white; font-size: 36px;'>DESIGN THINKING<br>QUIZ</h1>", 
                   unsafe_allow_html=True)
    with col3:
        # Timer display
        st.markdown(f"""
            <div class='timer-box'>
                ⏱ {int(remaining_time)}s
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Progress indicator
    q_index = st.session_state.current_question_index
    st.markdown(f"<p style='color: white;'>Question {q_index + 1} of {len(st.session_state.questions)}</p>", 
               unsafe_allow_html=True)
    progress = (q_index + 1) / len(st.session_state.questions)
    st.progress(progress)
    
    # Question display in white box
    question_data = st.session_state.questions[q_index]
    
    st.markdown(f"""
        <div class='question-box'>
            <h3 style='color: black; margin: 0;'>{question_data['question']}</h3>
        </div>
    """, unsafe_allow_html=True)
    
    # Answer options
    st.markdown("<p style='color: white; margin-top: 20px;'>Select your answer:</p>", unsafe_allow_html=True)
    
    saved_answer = st.session_state.answers[q_index]
    
    # Create radio button for options
    user_choice = st.radio(
        "",
        options=range(len(question_data['options'])),
        format_func=lambda x: f"{chr(65+x)}. {question_data['options'][x]}",
        index=saved_answer if saved_answer is not None else None,
        key=f"q_{q_index}_{st.session_state.start_time}",
        label_visibility="collapsed"
    )
    
    # Save the selected answer
    if user_choice is not None:
        st.session_state.answers[q_index] = user_choice
    
    # Spacer
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Navigation buttons
    col1, col2, col3 = st.columns([2, 1, 2])
    
    with col1:
        if q_index > 0:
            if st.button("⬅ Previous", use_container_width=True):
                st.session_state.current_question_index -= 1
                st.rerun()
    
    with col2:
        # Empty space for centering
        pass
    
    with col3:
        if q_index < len(st.session_state.questions) - 1:
            if st.button("Next ➡", use_container_width=True, type="primary"):
                st.session_state.current_question_index += 1
                st.rerun()
        else:
            if st.button("SUBMIT ✓", type="primary", use_container_width=True):
                # Stop auto-refresh before transitioning
                st.session_state.quiz_completed = True
                st.session_state.quiz_submitted = True
                st.session_state.page = "results"
                # Clear any auto-refresh state  
                if 'quiz_timer' in st.session_state:
                    del st.session_state['quiz_timer']
                st.rerun()

def render_results_page():
    """Displays final results and generates certificate."""
    st.set_page_config(page_title="Assessment Results", layout="centered", page_icon="🏆")
    
    # CRITICAL: Prevent duplicate submissions
    if st.session_state.get('submission_saved', False):
        # If already saved, just display results without saving again
        pass
    elif st.session_state.get('quiz_submitted', False) and not st.session_state.get('saving_in_progress', False):
        # Mark as saving in progress to prevent concurrent saves
        st.session_state.saving_in_progress = True
        
        # Calculate results only once
        score = sum(1 for i, q in enumerate(st.session_state.questions) 
                    if st.session_state.answers[i] is not None and 
                    st.session_state.answers[i] == q['correct'])
        
        total_questions = len(st.session_state.questions)
        percentage = round((score / total_questions) * 100, 2)
        time_taken = round(time.time() - st.session_state.start_time, 2)
        
        # Save to session state for display
        st.session_state.final_score = score
        st.session_state.final_percentage = percentage
        st.session_state.final_time_taken = time_taken
        st.session_state.final_total_questions = total_questions
        
        # Save to Google Sheets only once
        submission_data = {
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "date": st.session_state.assessment_date,
            "venue": st.session_state.venue,
            "student_name": st.session_state.student_name,
            "register_number": st.session_state.register_number,
            "score": score,
            "total_questions": total_questions,
            "percentage": percentage,
            "time_taken": int(time_taken),
            "answers_json": json.dumps(st.session_state.answers),
            "questions_json": json.dumps([{"question": q["question"], "options": q["options"], 
                                          "correct": q["correct"]} for q in st.session_state.questions])
        }
        
        if save_to_gsheet("DesignThinking", submission_data):
            st.session_state.submission_saved = True
            st.session_state.saving_in_progress = False
        else:
            st.session_state.saving_in_progress = False
    
    # Get results from session state
    score = st.session_state.get('final_score', 0)
    total_questions = st.session_state.get('final_total_questions', 20)
    percentage = st.session_state.get('final_percentage', 0)
    time_taken = st.session_state.get('final_time_taken', 0)
    
    # Determine grade and message
    if percentage >= 80:
        grade = "EXCELLENT"
        emoji = "🏆"
        color = "#4CAF50"
        message = "Outstanding performance! You have mastered Design Thinking concepts."
    elif percentage >= 60:
        grade = "GOOD"
        emoji = "🌟"
        color = "#2196F3"
        message = "Good job! You have a solid understanding of Design Thinking."
    elif percentage >= 40:
        grade = "PASS"
        emoji = "✅"
        color = "#FF9800"
        message = "You passed! Consider reviewing the concepts you missed."
    else:
        grade = "NEEDS IMPROVEMENT"
        emoji = "📚"
        color = "#F44336"
        message = "You need more practice. Please review the Design Thinking materials."
    
    # Display results with animation (only once)
    if percentage >= 40 and not st.session_state.get('balloons_shown', False):
        st.balloons()
        st.session_state.balloons_shown = True
    
    # Results header
    st.markdown(f"""
        <h1 style='text-align: center; color: {color};'>
            {emoji} Assessment Complete {emoji}
        </h1>
    """, unsafe_allow_html=True)
    
    # Results container
    st.markdown(f"""
        <div style='background: linear-gradient(135deg, {color}22 0%, {color}44 100%); 
                    padding: 30px; border-radius: 15px; margin: 20px 0;'>
            <h2 style='text-align: center; color: {color};'>{grade}</h2>
            <p style='text-align: center; font-size: 18px;'>{message}</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Score metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Score", f"{score}/{total_questions}")
    with col2:
        st.metric("Percentage", f"{percentage}%")
    with col3:
        st.metric("Time Used", f"{int(time_taken)}s")
    with col4:
        st.metric("Status", "PASS" if percentage >= 40 else "FAIL")
    
    # Show save status
    if st.session_state.get('submission_saved', False):
        st.success("✅ Results saved successfully!", icon="💾")
    elif st.session_state.get('saving_in_progress', False):
        st.info("💾 Saving results...")
    else:
        st.warning("⚠️ Could not save results. Please contact administrator.")
    
    # Generate PDF Report
    st.markdown("---")
    st.subheader("📄 Download Your Report")
    
    pdf_data = {
        'student_name': st.session_state.student_name,
        'register_number': st.session_state.register_number,
        'date': st.session_state.assessment_date,
        'venue': st.session_state.venue,
        'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'score': score,
        'total_questions': total_questions,
        'percentage': percentage,
        'time_taken': int(time_taken),
        'questions': st.session_state.questions,
        'answers': st.session_state.answers
    }
    
    pdf_bytes = create_results_pdf(pdf_data)
    
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="📥 Download Report (PDF)",
            data=pdf_bytes,
            file_name=f"DesignThinking_{st.session_state.register_number}_{datetime.date.today()}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    
    with col2:
        if st.button("🔄 Take New Assessment", use_container_width=True):
            # Clear session state
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

def render_malpractice_page():
    """Displays malpractice termination screen."""
    st.set_page_config(page_title="Assessment Terminated", layout="centered", page_icon="🚫")
    
    st.markdown("""
        <div style='background: #ffebee; padding: 40px; border-radius: 15px; 
                    border: 2px solid #f44336; text-align: center;'>
            <h1 style='color: #f44336;'>🚨 Assessment Terminated</h1>
            <p style='font-size: 18px; color: #d32f2f;'>
                Malpractice Detected: Tab switching or browser minimization
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.error(f"""
    **Incident Details:**
    - Student: {st.session_state.get('student_name', 'N/A')}
    - Register Number: {st.session_state.get('register_number', 'N/A')}
    - Venue: {st.session_state.get('venue', 'N/A')}
    - Date: {st.session_state.get('assessment_date', 'N/A')}
    - Time: {datetime.datetime.now().strftime("%H:%M:%S")}
    
    This incident has been logged and reported to the administrator.
    """, icon="🚫")
    
    st.warning("Please contact your instructor for further instructions.", icon="⚠️")
    
    if st.button("Return to Home", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

def render_admin_panel():
    """Admin panel in sidebar."""
    st.sidebar.markdown("---")
    st.sidebar.title("🔐 Admin Access")
    
    with st.sidebar.form("admin_login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login = st.form_submit_button("Login", use_container_width=True)
    
    if login:
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            st.session_state.admin_authenticated = True
            st.session_state.page = "admin_dashboard"
            st.rerun()
        else:
            st.sidebar.error("❌ Invalid credentials")

def render_admin_dashboard():
    """Admin dashboard for viewing results and managing data."""
    st.set_page_config(page_title="Admin Dashboard", layout="wide", page_icon="👨‍💼")
    
    st.title("👨‍💼 Admin Dashboard - Design Thinking Assessment")
    
    # Logout button
    col1, col2 = st.columns([10, 1])
    with col2:
        if st.button("🚪 Logout"):
            st.session_state.admin_authenticated = False
            st.session_state.page = "quiz_selection"
            st.rerun()
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Results", "📄 Individual Reports", "🚨 Malpractice", "📈 Analytics"])
    
    with tab1:
        st.subheader("Assessment Results")
        
        if st.button("🔄 Refresh Data"):
            st.cache_data.clear()
        
        # Fetch data
        with st.spinner("Loading data..."):
            df = get_sheet_data("DesignThinking")
        
        if df is not None and not df.empty:
            # Filters
            col1, col2, col3 = st.columns(3)
            with col1:
                venue_filter = st.selectbox("Filter by Venue:", ["All"] + VENUES, key="venue_filter_tab1")
            with col2:
                date_filter = st.date_input("Filter by Date:", value=None, key="date_filter_tab1")
            with col3:
                pass_filter = st.selectbox("Filter by Status:", ["All", "Pass", "Fail"], key="pass_filter_tab1")
            
            # Apply filters
            filtered_df = df.copy()
            if venue_filter != "All":
                filtered_df = filtered_df[filtered_df['venue'] == venue_filter]
            if date_filter:
                filtered_df = filtered_df[filtered_df['date'] == date_filter.strftime("%Y-%m-%d")]
            if pass_filter != "All":
                if pass_filter == "Pass":
                    filtered_df = filtered_df[filtered_df['percentage'] >= 40]
                else:
                    filtered_df = filtered_df[filtered_df['percentage'] < 40]
            
            # Statistics
            st.markdown("### 📊 Statistics")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Submissions", len(filtered_df))
            with col2:
                avg_score = filtered_df['percentage'].mean() if not filtered_df.empty else 0
                st.metric("Average Score", f"{avg_score:.1f}%")
            with col3:
                pass_rate = (filtered_df['percentage'] >= 40).mean() * 100 if not filtered_df.empty else 0
                st.metric("Pass Rate", f"{pass_rate:.1f}%")
            with col4:
                avg_time = filtered_df['time_taken'].mean() if not filtered_df.empty else 0
                st.metric("Avg Time", f"{avg_time:.0f}s")
            
            # Data table
            st.markdown("### 📋 Detailed Results")
            display_columns = ['timestamp', 'date', 'venue', 'student_name', 
                             'register_number', 'score', 'percentage', 'time_taken']
            st.dataframe(filtered_df[display_columns], use_container_width=True)
            
            # Download options
            csv_bytes = filtered_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                "📥 Download Results (CSV)",
                data=csv_bytes,
                file_name=f"DesignThinking_Results_{datetime.date.today()}.csv",
                mime="text/csv"
            )
        else:
            st.info("No submissions found.")
    
    with tab2:
        st.subheader("📄 Individual Student Reports")
        
        # Fetch data
        with st.spinner("Loading student data..."):
            df = get_sheet_data("DesignThinking")
        
        if df is not None and not df.empty:
            # Create unique student list with their attempts
            student_attempts = []
            for idx, row in df.iterrows():
                student_info = f"{row['student_name']} - {row['register_number']} - {row['date']} {row['timestamp'].split(' ')[1] if ' ' in row['timestamp'] else ''} - Score: {row['percentage']}%"
                student_attempts.append((student_info, idx))
            
            if student_attempts:
                # Selection interface
                st.markdown("### Select Student Record")
                
                # Filters for easier selection
                col1, col2, col3 = st.columns(3)
                with col1:
                    search_name = st.text_input("🔍 Search by Name:", "")
                with col2:
                    search_reg = st.text_input("🔍 Search by Register Number:", "")
                with col3:
                    venue_filter = st.selectbox("Filter by Venue:", ["All"] + VENUES, key="venue_filter_tab2")
                
                # Filter student list based on search
                filtered_attempts = []
                for info, idx in student_attempts:
                    row = df.iloc[idx]
                    if (search_name.lower() in row['student_name'].lower() if search_name else True) and \
                       (search_reg.lower() in str(row['register_number']).lower() if search_reg else True) and \
                       (venue_filter == "All" or row['venue'] == venue_filter):
                        filtered_attempts.append((info, idx))
                
                if filtered_attempts:
                    # Student selection dropdown
                    selected_option = st.selectbox(
                        "Select Student Record to Generate Report:",
                        options=[info for info, _ in filtered_attempts],
                        key="student_selector"
                    )
                    
                    # Find the selected index
                    selected_idx = next(idx for info, idx in filtered_attempts if info == selected_option)
                    selected_record = df.iloc[selected_idx]
                    
                    # Display selected student details
                    st.markdown("### Selected Student Details")
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.info(f"**Name:** {selected_record['student_name']}")
                    with col2:
                        st.info(f"**Reg No:** {selected_record['register_number']}")
                    with col3:
                        st.info(f"**Score:** {selected_record['score']}/{selected_record['total_questions']}")
                    with col4:
                        status_color = "🟢" if selected_record['percentage'] >= 40 else "🔴"
                        st.info(f"**Status:** {status_color} {selected_record['percentage']}%")
                    
                    # Generate PDF button
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col2:
                        if st.button("📥 Generate PDF Report", type="primary", use_container_width=True):
                            # Reconstruct data for PDF
                            try:
                                pdf_data = {
                                    'student_name': selected_record['student_name'],
                                    'register_number': selected_record['register_number'],
                                    'date': selected_record['date'],
                                    'venue': selected_record['venue'],
                                    'timestamp': selected_record['timestamp'],
                                    'score': selected_record['score'],
                                    'total_questions': selected_record['total_questions'],
                                    'percentage': selected_record['percentage'],
                                    'time_taken': selected_record['time_taken'],
                                    'questions': json.loads(selected_record['questions_json']),
                                    'answers': json.loads(selected_record['answers_json'])
                                }
                                
                                pdf_bytes = create_results_pdf(pdf_data)
                                
                                # Download button for the generated PDF
                                st.download_button(
                                    label="📄 Download Report",
                                    data=pdf_bytes,
                                    file_name=f"{selected_record['register_number']}_{selected_record['date']}_Report.pdf",
                                    mime="application/pdf",
                                    use_container_width=True
                                )
                                
                                st.success("✅ PDF Report generated successfully!")
                            except Exception as e:
                                st.error(f"❌ Error generating PDF: {str(e)}")
                    
                    # Bulk download option
                    st.markdown("---")
                    st.markdown("### 📦 Bulk Report Generation")
                    
                    # Get unique students
                    unique_students = df.groupby('register_number').agg({
                        'student_name': 'first',
                        'percentage': 'max',
                        'timestamp': 'count'
                    }).reset_index()
                    unique_students.columns = ['register_number', 'student_name', 'best_score', 'attempts']
                    
                    st.info(f"Total unique students: {len(unique_students)}")
                    
                    if st.button("📥 Generate All Student Reports (Best Attempts)", key="bulk_generate"):
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        # Create a ZIP file in memory
                        zip_buffer = io.BytesIO()
                        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                            successful_count = 0
                            failed_count = 0
                            
                            for i, student in unique_students.iterrows():
                                status_text.text(f"Generating report for {student['student_name']}...")
                                
                                # Get best attempt for this student
                                student_records = df[df['register_number'] == student['register_number']]
                                best_record = student_records.loc[student_records['percentage'].idxmax()]
                                
                                try:
                                    pdf_data = {
                                        'student_name': best_record['student_name'],
                                        'register_number': best_record['register_number'],
                                        'date': best_record['date'],
                                        'venue': best_record['venue'],
                                        'timestamp': best_record['timestamp'],
                                        'score': best_record['score'],
                                        'total_questions': best_record['total_questions'],
                                        'percentage': best_record['percentage'],
                                        'time_taken': best_record['time_taken'],
                                        'questions': json.loads(best_record['questions_json']),
                                        'answers': json.loads(best_record['answers_json'])
                                    }
                                    
                                    pdf_bytes = create_results_pdf(pdf_data)
                                    
                                    # Add PDF to ZIP file
                                    pdf_filename = f"{best_record['register_number']}_{best_record['student_name'].replace(' ', '_')}_Report.pdf"
                                    zip_file.writestr(pdf_filename, pdf_bytes)
                                    successful_count += 1
                                    
                                except Exception as e:
                                    st.warning(f"⚠️ Could not generate report for {student['student_name']}: {str(e)}")
                                    failed_count += 1
                                
                                progress_bar.progress((i + 1) / len(unique_students))
                        
                        status_text.text("✅ All reports generated!")
                        
                        # Prepare ZIP for download
                        zip_buffer.seek(0)
                        
                        # Show summary
                        st.success(f"""
                        📊 **Bulk Generation Summary:**
                        - ✅ Successfully generated: {successful_count} reports
                        - ❌ Failed: {failed_count} reports
                        - 📦 Total students processed: {len(unique_students)}
                        """)
                        
                        # Download button for ZIP file
                        st.download_button(
                            label="📦 Download All Reports (ZIP)",
                            data=zip_buffer.getvalue(),
                            file_name=f"DesignThinking_All_Reports_{datetime.date.today()}.zip",
                            mime="application/zip",
                            use_container_width=True
                        )
                else:
                    st.warning("No records found matching the search criteria.")
            else:
                st.info("No student records available.")
        else:
            st.info("No submissions found in the database.")
    
    with tab3:
        st.subheader("🚨 Malpractice Logs")
        
        with st.spinner("Loading logs..."):
            logs_df = get_sheet_data("MalpracticeLogs")
        
        if logs_df is not None and not logs_df.empty:
            st.error(f"⚠️ {len(logs_df)} incidents detected", icon="🚨")
            
            # Filters
            col1, col2 = st.columns(2)
            with col1:
                venue_filter_mal = st.selectbox("Filter by Venue:", ["All"] + VENUES, key="venue_mal")
            with col2:
                date_filter_mal = st.date_input("Filter by Date:", value=None, key="date_mal")
            
            # Apply filters
            filtered_logs = logs_df.copy()
            if venue_filter_mal != "All":
                filtered_logs = filtered_logs[filtered_logs['venue'] == venue_filter_mal]
            if date_filter_mal:
                filtered_logs = filtered_logs[filtered_logs['date'] == date_filter_mal.strftime("%Y-%m-%d")]
            
            st.dataframe(filtered_logs, use_container_width=True)
            
            # Download logs
            csv_bytes = filtered_logs.to_csv(index=False).encode('utf-8')
            st.download_button(
                "📥 Download Malpractice Logs (CSV)",
                data=csv_bytes,
                file_name=f"Malpractice_Logs_{datetime.date.today()}.csv",
                mime="text/csv"
            )
        else:
            st.success("✅ No malpractice incidents", icon="✅")
    
    with tab4:
        st.subheader("📈 Analytics")
        
        if df is not None and not df.empty:
            # Performance by Venue
            st.markdown("### 🏢 Performance by Venue")
            venue_stats = df.groupby('venue').agg({
                'percentage': ['mean', 'min', 'max'],
                'register_number': 'count'
            }).round(2)
            venue_stats.columns = ['Average %', 'Min %', 'Max %', 'Total Students']
            st.dataframe(venue_stats)
            
            # Performance by Date
            st.markdown("### 📅 Performance by Date")
            date_stats = df.groupby('date').agg({
                'percentage': 'mean',
                'register_number': 'count'
            }).round(2)
            date_stats.columns = ['Average %', 'Total Students']
            st.dataframe(date_stats)
            
            # Score Distribution
            st.markdown("### 📊 Score Distribution")
            col1, col2 = st.columns(2)
            with col1:
                # Grade distribution
                grades = []
                for p in df['percentage']:
                    if p >= 80:
                        grades.append('Excellent (80-100%)')
                    elif p >= 60:
                        grades.append('Good (60-79%)')
                    elif p >= 40:
                        grades.append('Pass (40-59%)')
                    else:
                        grades.append('Fail (Below 40%)')
                
                grade_counts = pd.Series(grades).value_counts()
                st.bar_chart(grade_counts)
            
            with col2:
                # Pass/Fail pie chart data
                pass_fail = df['percentage'].apply(lambda x: 'Pass' if x >= 40 else 'Fail').value_counts()
                st.metric("Overall Pass Rate", f"{(pass_fail.get('Pass', 0) / len(df) * 100):.1f}%")
                st.dataframe(pass_fail.to_frame('Count'))
            
            # Top Performers
            st.markdown("### 🏆 Top 10 Performers")
            top_performers = df.nlargest(10, 'percentage')[['student_name', 'register_number', 'venue', 'percentage', 'date']]
            st.dataframe(top_performers, use_container_width=True)
            
            # Question Analysis (if needed)
            st.markdown("### 📝 Question Difficulty Analysis")
            try:
                # Analyze which questions are most frequently answered incorrectly
                all_answers = []
                all_questions = []
                for idx, row in df.iterrows():
                    answers = json.loads(row['answers_json'])
                    questions = json.loads(row['questions_json'])
                    for i, q in enumerate(questions):
                        all_questions.append(q['question'][:50] + "...")  # Truncate for display
                        all_answers.append(1 if answers[i] == q['correct'] else 0)
                
                # Calculate success rate per question
                if all_questions:
                    question_df = pd.DataFrame({'Question': all_questions, 'Correct': all_answers})
                    question_stats = question_df.groupby('Question')['Correct'].agg(['mean', 'count']).round(3)
                    question_stats.columns = ['Success Rate', 'Times Asked']
                    question_stats = question_stats.sort_values('Success Rate')
                    
                    st.markdown("**Most Difficult Questions (Lowest Success Rate):**")
                    st.dataframe(question_stats.head(10), use_container_width=True)
            except Exception as e:
                st.info("Question analysis not available")
        else:
            st.info("No data available for analytics.")

# =====================================================================================
# --- 🚀 MAIN APPLICATION ---
# =====================================================================================

def main():
    """Main function to control the app flow."""
    
    # Initialize session state
    if 'page' not in st.session_state:
        st.session_state.page = "quiz_selection"
    
    if 'admin_authenticated' not in st.session_state:
        st.session_state.admin_authenticated = False
    
    # Route to appropriate page
    if st.session_state.admin_authenticated and st.session_state.page == "admin_dashboard":
        render_admin_dashboard()
    elif st.session_state.get('malpractice_detected', False):
        render_malpractice_page()
    elif st.session_state.page == "quiz_selection":
        render_quiz_selection_page()
    elif st.session_state.page == "quiz":
        render_quiz_page()
    elif st.session_state.page == "results":
        render_results_page()
    else:
        st.session_state.page = "quiz_selection"
        st.rerun()

if __name__ == "__main__":
    main()