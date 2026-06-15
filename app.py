import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import joblib
import google.generativeai as genai

from src.resume_parser import parse_uploaded_resume
from src.roadmap_generator import detect_skill_gaps, get_course_recommendations, get_static_roadmap, generate_gemini_roadmap, ROLE_SKILLS_DB

# Page configurations
st.set_page_config(
    page_title="AI Career Mentor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------------------------
# Custom Premium Styling & Typography
# ----------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

/* Typography override */
html, body, [class*="css"], .stText, .stMarkdown {
    font-family: 'Outfit', sans-serif;
}

/* Background gradient */
.stApp {
    background: radial-gradient(circle at top right, #1a1b2f, #0d0e15 60%);
    color: #e2e8f0;
}

/* Card design with glassmorphism */
.card {
    background: rgba(22, 28, 45, 0.6);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
    transition: transform 0.2s ease, border-color 0.2s ease;
}

.card:hover {
    transform: translateY(-2px);
    border-color: rgba(99, 102, 241, 0.3);
}

/* Dashboard Metric Headers */
.metric-title {
    font-size: 0.9rem;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    font-weight: 500;
}

.metric-value {
    font-size: 2rem;
    font-weight: 700;
    color: #ffffff;
    margin-top: 4px;
    text-shadow: 0 0 10px rgba(99, 102, 241, 0.3);
}

/* Custom badges */
.badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
    margin: 4px 4px;
}
.badge-primary { background-color: rgba(99, 102, 241, 0.2); color: #818cf8; border: 1px solid rgba(99, 102, 241, 0.4); }
.badge-success { background-color: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }
.badge-warning { background-color: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }
.badge-danger { background-color: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4); }

/* Glowing title */
.glow-title {
    font-size: 2.5rem;
    font-weight: 700;
    background: linear-gradient(135deg, #a5b4fc 0%, #6366f1 50%, #4338ca 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: 0 0 30px rgba(99, 102, 241, 0.15);
    margin-bottom: 8px;
}

/* Chat message bubbles */
.user-msg {
    background-color: rgba(99, 102, 241, 0.15);
    border-left: 4px solid #6366f1;
    padding: 12px 16px;
    border-radius: 0px 12px 12px 12px;
    margin-bottom: 15px;
    align-self: flex-start;
}

.assistant-msg {
    background-color: rgba(30, 41, 59, 0.5);
    border-left: 4px solid #10b981;
    padding: 12px 16px;
    border-radius: 0px 12px 12px 12px;
    margin-bottom: 15px;
    align-self: flex-end;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# Load Models & Setup Paths
# ----------------------------------------------------
@st.cache_resource
def load_models():
    """Load machine learning models. Automatically triggers training if models are missing."""
    placement_model_path = "data/placement_model.joblib"
    career_model_path = "data/career_model.joblib"
    career_vectorizer_path = "data/career_vectorizer.joblib"
    
    # Simple check and self-heal
    if not (os.path.exists(placement_model_path) and os.path.exists(career_model_path) and os.path.exists(career_vectorizer_path)):
        try:
            st.info("Models or dataset missing. Re-generating dataset and training models...")
            from src.dataset_generator import main as run_generator
            from src.model_trainer import main as run_trainer
            run_generator()
            run_trainer()
        except Exception as e:
            st.error(f"Error training models on the fly: {e}")
            return None, None, None
            
    try:
        placement_model = joblib.load(placement_model_path)
        career_model = joblib.load(career_model_path)
        career_vectorizer = joblib.load(career_vectorizer_path)
        return placement_model, career_model, career_vectorizer
    except Exception as e:
        st.error(f"Error loading model files: {e}")
        return None, None, None

placement_model, career_model, career_vectorizer = load_models()

# ----------------------------------------------------
# Session State Initialization
# ----------------------------------------------------
if "student_name" not in st.session_state:
    st.session_state.student_name = "Guest Student"
if "cgpa" not in st.session_state:
    st.session_state.cgpa = 8.2
if "skills" not in st.session_state:
    st.session_state.skills = ["Python", "SQL", "Excel"]
if "certifications" not in st.session_state:
    st.session_state.certifications = ["None"]
if "projects" not in st.session_state:
    st.session_state.projects = ["None"]
if "internship" not in st.session_state:
    st.session_state.internship = 0
if "target_role" not in st.session_state:
    st.session_state.target_role = "Data Analyst"
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Hello! I am your AI Career Mentor. I've analyzed your profile. Ask me any questions about learning paths, career opportunities, or resume adjustments."}
    ]

# ----------------------------------------------------
# Sidebar Controls
# ----------------------------------------------------
st.sidebar.image("https://img.icons8.com/color/96/artificial-intelligence.png", width=80)
st.sidebar.markdown("<h2 style='margin-top:0px;'>Mentor Settings</h2>", unsafe_allow_html=True)

# Google Gemini API Key Input
gemini_key = st.sidebar.text_input("Google Gemini API Key", type="password", help="Enter your Gemini API key to enable custom roadmap generation & conversational AI mentoring.")
if gemini_key:
    st.sidebar.markdown('<span class="badge badge-success">✓ Gemini API Active</span>', unsafe_allow_html=True)
else:
    st.sidebar.markdown('<span class="badge badge-warning">⚠️ Offline Fallback Mode</span>', unsafe_allow_html=True)

# Quick stats summary card in sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("### Profile Snapshot")

# Calculate skill count, certifications, and project counts
skill_count = len(st.session_state.skills)
cert_count = 0 if "none" in [c.lower() for c in st.session_state.certifications] else len(st.session_state.certifications)
proj_count = 0 if "none" in [p.lower() for p in st.session_state.projects] else len(st.session_state.projects)

# Render snapshot cards in sidebar
st.sidebar.markdown(f"""
<div class="card" style="padding:15px; margin-bottom:10px;">
    <div class="metric-title">Student Name</div>
    <div style="font-size:1.1rem; font-weight:600; color:#fff;">{st.session_state.student_name}</div>
</div>
<div class="card" style="padding:15px; margin-bottom:10px;">
    <div class="metric-title">CGPA</div>
    <div style="font-size:1.3rem; font-weight:700; color:#6366f1;">{st.session_state.cgpa}</div>
</div>
<div class="card" style="padding:15px; margin-bottom:10px;">
    <div class="metric-title">Target Goal</div>
    <div style="font-size:1.0rem; font-weight:600; color:#10b981;">{st.session_state.target_role}</div>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# Main Dashboard Body
# ----------------------------------------------------
st.markdown("<h1 class='glow-title'>AI Career Mentor</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #94a3b8; font-size:1.1rem; margin-bottom:30px;'>Use data-driven analytics and artificial intelligence to discover career opportunities, address skill gaps, and optimize your employment readiness.</p>", unsafe_allow_html=True)

# Main Navigation Tabs
tab_profile, tab_career, tab_placement, tab_skill_gap, tab_chatbot = st.tabs([
    "📁 Student Profile & Resume Parser",
    "🎯 Career Path Recommendations",
    "📈 Placement Readiness Predictor",
    "🔍 Skill Gap & Custom Roadmaps",
    "💬 AI Career Mentor Chatbot"
])

# ----------------------------------------------------
# TAB 1: Profile & Resume Parser
# ----------------------------------------------------
with tab_profile:
    st.markdown("### Resume Analysis & Profile Builder")
    st.write("Upload your PDF resume to extract details instantly, or populate your profile manually below.")
    
    col_upload, col_summary = st.columns([2, 3])
    
    with col_upload:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Upload Resume (PDF only)", type=["pdf"], help="AI extracts your skills, projects, and credentials.")
        
        if uploaded_file is not None:
            with st.spinner("Analyzing resume structure and parsing text..."):
                parsed_data = parse_uploaded_resume(uploaded_file, api_key=gemini_key if gemini_key else None)
                
                # Update session state with parsed values
                st.session_state.student_name = parsed_data.get("name", "Student")
                st.session_state.cgpa = parsed_data.get("cgpa", 7.5)
                st.session_state.skills = parsed_data.get("skills", [])
                st.session_state.certifications = parsed_data.get("certifications", ["None"])
                st.session_state.projects = parsed_data.get("projects", ["None"])
                st.session_state.internship = parsed_data.get("internship", 0)
                
                # Re-calculate counts
                skill_count = len(st.session_state.skills)
                cert_count = 0 if "none" in [c.lower() for c in st.session_state.certifications] else len(st.session_state.certifications)
                proj_count = 0 if "none" in [p.lower() for p in st.session_state.projects] else len(st.session_state.projects)
                
                st.success("Resume parsed successfully! Profile populated.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_summary:
        st.markdown('<div class="card" style="height: 100%;">', unsafe_allow_html=True)
        st.markdown("<h4>Current Profile Summary</h4>", unsafe_allow_html=True)
        
        # Display parsed credentials as badges
        st.markdown(f"**Name**: {st.session_state.student_name}")
        st.markdown(f"**Academic CGPA**: `{st.session_state.cgpa}`")
        st.markdown(f"**Internship Experience**: `{'Yes' if st.session_state.internship == 1 else 'No'}`")
        
        st.markdown("**Identified Skills**:")
        if st.session_state.skills:
            badges_html = "".join([f'<span class="badge badge-primary">{s}</span>' for s in st.session_state.skills])
            st.markdown(badges_html, unsafe_allow_html=True)
        else:
            st.write("No skills added yet.")
            
        st.markdown("**Certifications**:")
        if st.session_state.certifications:
            badges_html = "".join([f'<span class="badge badge-success">{c}</span>' for c in st.session_state.certifications])
            st.markdown(badges_html, unsafe_allow_html=True)
            
        st.markdown("**Projects**:")
        if st.session_state.projects:
            badges_html = "".join([f'<span class="badge badge-warning">{p}</span>' for p in st.session_state.projects])
            st.markdown(badges_html, unsafe_allow_html=True)
            
        st.markdown('</div>', unsafe_allow_html=True)

    # Editable Profile Fields Form
    st.markdown("### Edit Student Profile Details")
    with st.form("profile_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            name_input = st.text_input("Full Name", value=st.session_state.student_name)
            cgpa_input = st.number_input("CGPA", min_value=0.0, max_value=10.0, value=float(st.session_state.cgpa), step=0.1)
            
        with col2:
            # Flattened pool of skills from all roles for multiselect
            all_skills_pool = sorted(list(set([sk for skills_list in ROLE_SKILLS_DB.values() for sk in skills_list])))
            skills_input = st.multiselect("Skills", options=all_skills_pool, default=[s for s in st.session_state.skills if s in all_skills_pool])
            # Allow text entry fallback for user custom skills
            custom_skills = st.text_input("Other Skills (comma-separated)", value=", ".join([s for s in st.session_state.skills if s not in all_skills_pool]))
            
        with col3:
            internship_input = st.selectbox("Internship Experience?", options=["No", "Yes"], index=1 if st.session_state.internship == 1 else 0)
            target_role_input = st.selectbox("Target Career Goal / Role", options=list(ROLE_SKILLS_DB.keys()), index=list(ROLE_SKILLS_DB.keys()).index(st.session_state.target_role))
            
        col_c, col_p = st.columns(2)
        with col_c:
            certs_input = st.text_area("Certifications (comma-separated)", value=", ".join(st.session_state.certifications))
        with col_p:
            projects_input = st.text_area("Projects (comma-separated)", value=", ".join(st.session_state.projects))
            
        submit_btn = st.form_submit_button("Update Profile Parameters", type="primary")
        
        if submit_btn:
            # Merge multiselect skills and custom text-based skills
            merged_skills = list(skills_input)
            if custom_skills:
                merged_skills.extend([s.strip() for s in custom_skills.split(",") if s.strip()])
            merged_skills = list(set(merged_skills))
            
            st.session_state.student_name = name_input
            st.session_state.cgpa = cgpa_input
            st.session_state.skills = merged_skills
            st.session_state.certifications = [c.strip() for c in certs_input.split(",") if c.strip()]
            st.session_state.projects = [p.strip() for p in projects_input.split(",") if p.strip()]
            st.session_state.internship = 1 if internship_input == "Yes" else 0
            st.session_state.target_role = target_role_input
            
            st.toast("Profile updated!", icon="✅")
            st.rerun()

# ----------------------------------------------------
# TAB 2: Career Path Recommendation
# ----------------------------------------------------
with tab_career:
    st.markdown("### Career Recommendation Engine")
    
    if not career_model:
        st.warning("Career recommendation model is not loaded. Please train models first.")
    else:
        # Build query skills string
        student_skills_str = ", ".join(st.session_state.skills)
        
        # 1. Prediction using trained Random Forest Career classifier
        query_vec = career_vectorizer.transform([student_skills_str])
        model_prediction = career_model.predict(query_vec)[0]
        
        # Get probability weights from model if available
        probs = career_model.predict_proba(query_vec)[0]
        class_labels = career_model.classes_
        
        # Calculate skill matches based on overlap percentage (which is highly interpretable)
        overlap_matches = {}
        for role, req_skills in ROLE_SKILLS_DB.items():
            matching, missing, match_pct = detect_skill_gaps(st.session_state.skills, role)
            overlap_matches[role] = match_pct
            
        # Draw a beautiful Plotly chart showing overlap percentages
        matches_df = pd.DataFrame({
            "Career Path": list(overlap_matches.keys()),
            "Skill Overlap Match (%)": list(overlap_matches.values())
        }).sort_values(by="Skill Overlap Match (%)", ascending=True)
        
        fig = px.bar(
            matches_df,
            x="Skill Overlap Match (%)",
            y="Career Path",
            orientation='h',
            color="Skill Overlap Match (%)",
            color_continuous_scale="Viridis",
            text="Skill Overlap Match (%)",
            height=400
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#e2e8f0',
            xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', range=[0, 100]),
            yaxis=dict(showgrid=False),
            coloraxis_showscale=False
        )
        fig.update_traces(textposition='inside', texttemplate='%{text}%')
        
        col_chart, col_details = st.columns([3, 2])
        
        with col_chart:
            st.markdown('<div class="card" style="height: 100%;">', unsafe_allow_html=True)
            st.markdown("<h4>Skill Match Percentages by Role</h4>", unsafe_allow_html=True)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
        with col_details:
            st.markdown('<div class="card" style="height: 100%;">', unsafe_allow_html=True)
            st.markdown("<h4>Top Model Prediction</h4>", unsafe_allow_html=True)
            st.markdown(f"Based on your profile, the ML model strongly recommends: <h3 style='color:#6366f1; margin:0px 0px 15px 0px;'>{model_prediction}</h3>", unsafe_allow_html=True)
            
            # Show details about the predicted recommended role
            role_desc = {
                "Data Analyst": "Focuses on interpreting complex datasets to assist business decision-making. Involves query writing, dashboards, and reporting.",
                "Data Scientist": "Uses advanced math, statistics, and machine learning models to build predictive engines and extract deep data patterns.",
                "AI/ML Engineer": "Designs, implements, and deploys scalable Deep Learning and Machine Learning models in production pipelines.",
                "Software Developer": "Builds web, mobile, or desktop software systems. Handles algorithms, frontend interfaces, server APIs, and system code.",
                "Business Analyst": "Acts as the bridge between technical teams and business stakeholders, focusing on requirements, processes, and KPI visualization.",
                "Cloud Engineer": "Manages server architectures, deployments, containers (Docker/K8s), automation (Terraform), and system scaling.",
                "Cybersecurity Specialist": "Protects digital networks, logs, endpoints, and credentials from intrusions and performs regular vulnerability assessments."
            }
            
            st.write(role_desc.get(model_prediction, "An exciting technical role matching your skillset."))
            
            # Show matching vs missing skills summary
            matching, missing, match_pct = detect_skill_gaps(st.session_state.skills, model_prediction)
            st.markdown(f"**Your Profile Overlap**: `{match_pct}%`")
            
            # Highlight matching skills
            st.markdown("**Skills You Possess:**")
            if matching:
                st.markdown("".join([f'<span class="badge badge-success">{s}</span>' for s in matching]), unsafe_allow_html=True)
            else:
                st.write("None detected yet.")
            st.markdown('</div>', unsafe_allow_html=True)

# ----------------------------------------------------
# TAB 3: Placement Readiness Predictor
# ----------------------------------------------------
with tab_placement:
    st.markdown("### Placement Prediction System")
    
    if not placement_model:
        st.warning("Placement prediction model is not loaded.")
    else:
        # Preprocess features
        # X: CGPA, Skill_Count, Certification_Count, Project_Count, Internship
        features = pd.DataFrame([{
            "CGPA": st.session_state.cgpa,
            "Skill_Count": len(st.session_state.skills),
            "Certification_Count": 0 if "none" in [c.lower() for c in st.session_state.certifications] else len(st.session_state.certifications),
            "Project_Count": 0 if "none" in [p.lower() for p in st.session_state.projects] else len(st.session_state.projects),
            "Internship": st.session_state.internship
        }])
        
        # Predict probability
        prob_percent = round(placement_model.predict_proba(features)[0][1] * 100, 1)
        
        col_gauge, col_tips = st.columns([2, 3])
        
        with col_gauge:
            st.markdown('<div class="card" style="height: 100%; text-align: center;">', unsafe_allow_html=True)
            st.markdown("<h4>Placement Probability</h4>", unsafe_allow_html=True)
            
            # Build Gauge chart
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = prob_percent,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Percentage Ready", 'font': {'size': 16, 'color': '#94a3b8'}},
                number = {'font': {'color': '#ffffff', 'size': 50}},
                gauge = {
                    'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#94a3b8"},
                    'bar': {'color': "#6366f1"},
                    'bgcolor': "rgba(30, 41, 59, 0.5)",
                    'borderwidth': 2,
                    'bordercolor': "rgba(255,255,255,0.1)",
                    'steps': [
                        {'range': [0, 50], 'color': 'rgba(239, 68, 68, 0.2)'},
                        {'range': [50, 75], 'color': 'rgba(245, 158, 11, 0.2)'},
                        {'range': [75, 100], 'color': 'rgba(16, 185, 129, 0.2)'}
                    ],
                }
            ))
            
            fig_gauge.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font={'color': "#e2e8f0"},
                margin=dict(l=20, r=20, t=30, b=20),
                height=250
            )
            st.plotly_chart(fig_gauge, use_container_width=True)
            
            # Render status
            if prob_percent < 50:
                st.markdown('<span class="badge badge-danger" style="font-size:1rem; padding:6px 15px;">⚠️ Needs Focus</span>', unsafe_allow_html=True)
            elif prob_percent < 75:
                st.markdown('<span class="badge badge-warning" style="font-size:1rem; padding:6px 15px;">📈 Progressing</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge badge-success" style="font-size:1rem; padding:6px 15px;">🎓 High Readiness</span>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
        with col_tips:
            st.markdown('<div class="card" style="height: 100%;">', unsafe_allow_html=True)
            st.markdown("<h4>Actionable Upskilling Feedback</h4>", unsafe_allow_html=True)
            st.write("Our predictive model analyzed your profile parameters. Follow these tips to improve your readiness score:")
            
            # Dynamic suggestions based on profile inputs
            if st.session_state.cgpa < 8.0:
                st.markdown("- **💡 Boost Academics**: A CGPA below `8.0` can limit filtering at large firms. Try focusing on raising your grades or obtaining standout projects to offset it.")
            else:
                st.markdown("- **🌟 Excellent CGPA**: Your academic score is strong and clears standard benchmark cuts!")
                
            if len(st.session_state.skills) < 5:
                st.markdown("- **📚 Expand Technical Skills**: You have fewer than 5 listed skills. Head to the **Skill Gap** tab and target at least 2 more core tools.")
            
            if st.session_state.internship == 0:
                st.markdown("- **💼 Internship Experience**: You have not completed an internship. Statistics show a 20%+ increase in placement odds for students with practical trainee experience. Try looking for remote or open-source internships.")
            else:
                st.markdown("- **✓ Internship Completed**: Your internship experience gives you a significant competitive edge in screening rounds.")
                
            if proj_count < 2:
                st.markdown("- **🛠️ Build More Projects**: Having less than 2 structured projects limits your portfolio. Try building 1 more comprehensive capstone project.")
            else:
                st.markdown("- **✓ Projects Showcase**: You have solid project entries. Make sure they are linked to GitHub on your resume.")
                
            st.markdown('</div>', unsafe_allow_html=True)

# ----------------------------------------------------
# TAB 4: Skill Gap & Roadmaps
# ----------------------------------------------------
with tab_skill_gap:
    st.markdown("### Skill Gap Analysis & Custom Learning Path")
    st.write(f"Analyzing gap differences between your current profile and standard industry requirements for **{st.session_state.target_role}**.")
    
    matching, missing, match_pct = detect_skill_gaps(st.session_state.skills, st.session_state.target_role)
    
    col_gaps, col_courses = st.columns([1, 1])
    
    with col_gaps:
        st.markdown('<div class="card" style="height: 100%;">', unsafe_allow_html=True)
        st.markdown("<h4>Skill Alignment Check</h4>", unsafe_allow_html=True)
        
        st.write(f"Target Role: **{st.session_state.target_role}** (Match Percentage: **{match_pct}%**)")
        st.progress(match_pct / 100.0)
        
        col_sub1, col_sub2 = st.columns(2)
        with col_sub1:
            st.markdown("##### **Possessed Skills**")
            if matching:
                for s in matching:
                    st.markdown(f'<span class="badge badge-success">✓ {s}</span>', unsafe_allow_html=True)
            else:
                st.write("*No overlapping skills found.*")
                
        with col_sub2:
            st.markdown("##### **Missing Skills**")
            if missing:
                for m in missing:
                    st.markdown(f'<span class="badge badge-danger">✗ {m}</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge badge-success">✓ Fully Covered!</span>', unsafe_allow_html=True)
                
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_courses:
        st.markdown('<div class="card" style="height: 100%;">', unsafe_allow_html=True)
        st.markdown("<h4>Recommended Study Courses</h4>", unsafe_allow_html=True)
        
        if missing:
            st.write("Click on the links below to start learning these missing competencies:")
            recs = get_course_recommendations(missing)
            
            for skill, courses in recs.items():
                st.markdown(f"**{skill}**:")
                for course in courses:
                    st.markdown(f"- [{course['title']}]({course['url']}) — *{course['platform']}*")
        else:
            st.write("Excellent! You have all standard skills. Focus on building projects and reviewing mock interviews.")
        st.markdown('</div>', unsafe_allow_html=True)

    # 3-Month Roadmap Generator
    st.markdown("---")
    st.markdown("### 🗺️ Your Customized 3-Month Upskilling Roadmap")
    
    # Roadmap controls
    col_mode, col_btn = st.columns([3, 1])
    with col_mode:
        if gemini_key:
            st.info("Customized AI Roadmap enabled: Generates a tailored month-by-month study guide based on your exact profile.")
        else:
            st.warning("Offline Fallback Mode: Showing the standardized curriculum. Enter a Google Gemini API Key in the sidebar for a highly customized plan.")
            
    with col_btn:
        generate_roadmap_btn = st.button("Generate Learning Roadmap", type="primary")

    if generate_roadmap_btn or "saved_roadmap" in st.session_state:
        if "saved_roadmap" not in st.session_state or generate_roadmap_btn:
            with st.spinner("Compiling roadmap syllabus..."):
                if gemini_key:
                    roadmap_text = generate_gemini_roadmap(
                        st.session_state.skills,
                        st.session_state.target_role,
                        missing,
                        gemini_key
                    )
                else:
                    roadmap_text = get_static_roadmap(st.session_state.target_role)
                st.session_state.saved_roadmap = roadmap_text
                
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(st.session_state.saved_roadmap)
        st.markdown('</div>', unsafe_allow_html=True)

# ----------------------------------------------------
# TAB 5: AI Career Mentor Chatbot
# ----------------------------------------------------
with tab_chatbot:
    st.markdown("### 💬 Chat with your AI Career Mentor")
    st.write("Ask questions about career roles, interview questions, resume review, or mock assessments.")
    
    # Container for scrollable chat messages
    chat_container = st.container(height=400)
    
    # Render chat history
    with chat_container:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f'<div class="user-msg"><b>You:</b><br>{msg["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="assistant-msg"><b>Career Mentor:</b><br>{msg["content"]}</div>', unsafe_allow_html=True)
                
    # Chat Input form
    with st.form("chat_form", clear_on_submit=True):
        col_input, col_send = st.columns([5, 1])
        with col_input:
            user_input = st.text_input("Type your question...", placeholder="What skills should I learn for an AI Engineer role?", label_visibility="collapsed")
        with col_send:
            send_btn = st.form_submit_button("Send Chat", type="primary", use_container_width=True)
            
        if send_btn and user_input:
            # Append user message
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            
            # Generate response
            with st.spinner("Thinking..."):
                if gemini_key:
                    try:
                        # Convert session chat history to Gemini API format
                        genai.configure(api_key=gemini_key)
                        model = genai.GenerativeModel("gemini-1.5-flash")
                        
                        # Set custom context instructions
                        context = f"""
                        You are a wise and supportive academic AI Career Mentor assisting a college student named {st.session_state.student_name}.
                        
                        Student Current Profile:
                        - CGPA: {st.session_state.cgpa}
                        - Skills: {', '.join(st.session_state.skills)}
                        - Certifications: {', '.join(st.session_state.certifications)}
                        - Projects: {', '.join(st.session_state.projects)}
                        - Internship Experience: {'Yes' if st.session_state.internship == 1 else 'No'}
                        - Target Role Goal: {st.session_state.target_role}
                        
                        Be extremely helpful, direct, and actionable. Frame suggestions to raise their employment potential.
                        """
                        
                        # Prepare conversation history format
                        api_history = []
                        # We only send the last few turns to save tokens
                        for h in st.session_state.chat_history[-8:-1]:
                            api_history.append({
                                "role": "user" if h["role"] == "user" else "model",
                                "parts": [h["content"]]
                            })
                            
                        chat = model.start_chat(history=api_history)
                        response = chat.send_message(f"[System context: {context}]\nStudent Question: {user_input}")
                        reply = response.text.strip()
                    except Exception as e:
                        reply = f"Error querying Gemini: {e}. Falling back to offline guidance assistant."
                else:
                    # Offline local rule-based matching assistant
                    query = user_input.lower()
                    reply = ""
                    
                    if "resume" in query:
                        reply = """
                        **Here are my top resume recommendations for your profile:**
                        1. **Keep it to one page**: College/student resumes should strictly fit on a single page.
                        2. **Format skills clearly**: List them in categorized groups (Languages, Libraries, Databases, Tools) so ATS screening tools can scan them easily.
                        3. **Use the STAR method for Projects**: Describe what you built under projects using **Situation, Task, Action, Result**. E.g., *"Built a Sales Dashboard using Power BI to visualize regional revenue, reducing executive search times by 30%."*
                        4. **Highlight your CGPA**: Since your CGPA is listed as a strong point, put it in the header under Education!
                        """
                    elif "interview" in query:
                        reply = f"""
                        **How to prepare for an interview as a {st.session_state.target_role}:**
                        1. **Technical Prep**: Make sure you can write clean code on a whiteboard/IDE, explain basic Big-O analysis, and write complex SQL queries (joins, filters, aggregates).
                        2. **Behavioral Prep**: Practice answering questions using the **STAR** method. Prepare 2-3 stories of team projects, resolving conflict, or facing failure.
                        3. **Know your projects**: Be ready to detail every single line of code, framework, and package choice for the projects listed on your profile: *{", ".join(st.session_state.projects)}*.
                        """
                    elif "skills" in query or "learn" in query:
                        missing_skills = [s for s in ROLE_SKILLS_DB.get(st.session_state.target_role, []) if s not in st.session_state.skills]
                        if missing_skills:
                            reply = f"To secure a job as a **{st.session_state.target_role}**, you should focus on acquiring these missing tools next: **{', '.join(missing_skills)}**. Check the **Skill Gap & Custom Roadmaps** tab for specific course resources!"
                        else:
                            reply = f"You already have all the standard skills listed for a **{st.session_state.target_role}**! I recommend building larger end-to-end projects or preparing for coding interviews."
                    else:
                        reply = f"""
                        I hear you! As your mentor, my recommendation is to stay focused on your target role of **{st.session_state.target_role}**.
                        
                        Here are your next steps:
                        - Add 1-2 key skills to your portfolio.
                        - Check out the **Placement Predictor** tab to see your current employment readiness.
                        - Work on creating a capstone project that ties your database skills and programming skills together.
                        
                        *Note: To unlock fully open-ended conversational guidance, enter a Google Gemini API Key in the sidebar.*
                        """
                        
            st.session_state.chat_history.append({"role": "assistant", "content": reply})
            st.rerun()
