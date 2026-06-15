import os
import google.generativeai as genai

# Hardcoded industry standard skills for each career path
ROLE_SKILLS_DB = {
    "Data Analyst": ["Python", "SQL", "Excel", "Power BI", "Tableau", "Statistics", "Data Visualization"],
    "Data Scientist": ["Python", "SQL", "Machine Learning", "Statistics", "Pandas", "NumPy", "Data Visualization", "R"],
    "AI/ML Engineer": ["Python", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "NLP", "MLOps", "SQL"],
    "Software Developer": ["Java", "Python", "JavaScript", "HTML/CSS", "React.js", "Node.js", "SQL", "Git", "C++"],
    "Business Analyst": ["Excel", "SQL", "Tableau", "Power BI", "Agile", "Business Communication", "Requirements Analysis"],
    "Cloud Engineer": ["AWS", "Linux", "Docker", "Kubernetes", "Terraform", "Python", "Bash", "Cloud Security"],
    "Cybersecurity Specialist": ["Linux", "Networking", "Wireshark", "Cryptography", "Pentesting", "Firewall", "Security+"]
}

# Pre-defined course recommendations for specific skills
COURSE_CATALOG = {
    "Python": [
        {"title": "Python for Everybody Specialization", "platform": "Coursera (Univ. of Michigan)", "url": "https://www.coursera.org/specializations/python"},
        {"title": "Introduction to Python", "platform": "Kaggle Course", "url": "https://www.kaggle.com/learn/python"}
    ],
    "SQL": [
        {"title": "SQL for Data Science", "platform": "Coursera (UC Davis)", "url": "https://www.coursera.org/learn/sql-for-data-science"},
        {"title": "Intro to SQL / Advanced SQL", "platform": "Kaggle Course", "url": "https://www.kaggle.com/learn/intro-to-sql"}
    ],
    "Excel": [
        {"title": "Excel Skills for Business Specialization", "platform": "Coursera (Macquarie Univ.)", "url": "https://www.coursera.org/specializations/excel-skills-for-business"}
    ],
    "Power BI": [
        {"title": "Microsoft Power BI Data Analyst Professional Certificate", "platform": "Coursera (Microsoft)", "url": "https://www.coursera.org/professional-certificates/microsoft-power-bi-data-analyst"}
    ],
    "Tableau": [
        {"title": "Data Visualization with Tableau Specialization", "platform": "Coursera (UC Davis)", "url": "https://www.coursera.org/specializations/data-visualization-tableau"}
    ],
    "Statistics": [
        {"title": "Introduction to Statistics", "platform": "Coursera (Stanford)", "url": "https://www.coursera.org/learn/stanford-statistics"}
    ],
    "Machine Learning": [
        {"title": "Machine Learning Specialization", "platform": "Coursera (DeepLearning.AI)", "url": "https://www.coursera.org/specializations/machine-learning-introduction"},
        {"title": "Introduction to Machine Learning", "platform": "Kaggle Course", "url": "https://www.kaggle.com/learn/intro-to-machine-learning"}
    ],
    "Deep Learning": [
        {"title": "Deep Learning Specialization", "platform": "Coursera (DeepLearning.AI)", "url": "https://www.coursera.org/specializations/deep-learning"}
    ],
    "TensorFlow": [
        {"title": "TensorFlow Developer Professional Certificate", "platform": "Coursera (DeepLearning.AI)", "url": "https://www.coursera.org/professional-certificates/tensorflow-in-practice"}
    ],
    "PyTorch": [
        {"title": "PyTorch for Deep Learning Bootcamp", "platform": "Udemy / YouTube (mrdbourke)", "url": "https://www.youtube.com/watch?v=V_xro1bcAuA"}
    ],
    "NLP": [
        {"title": "Natural Language Processing Specialization", "platform": "Coursera (DeepLearning.AI)", "url": "https://www.coursera.org/specializations/natural-language-processing"}
    ],
    "MLOps": [
        {"title": "Machine Learning Engineering for Production (MLOps)", "platform": "Coursera (DeepLearning.AI)", "url": "https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops"}
    ],
    "JavaScript": [
        {"title": "The Complete JavaScript Course", "platform": "Udemy (Jonas Schmedtmann)", "url": "https://www.udemy.com/course/the-complete-javascript-course/"},
        {"title": "JavaScript Algorithms and Data Structures", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/"}
    ],
    "HTML/CSS": [
        {"title": "Responsive Web Design Certification", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn/2022/responsive-web-design/"}
    ],
    "React.js": [
        {"title": "React - The Complete Guide", "platform": "Udemy (Maximilian Schwarzmüller)", "url": "https://www.udemy.com/course/react-the-complete-guide-incl-redux/"}
    ],
    "Node.js": [
        {"title": "Node.js, Express, MongoDB & More", "platform": "Udemy (Jonas Schmedtmann)", "url": "https://www.udemy.com/course/nodejs-express-mongodb-bootcamp/"}
    ],
    "Java": [
        {"title": "Java Programming Masterclass", "platform": "Udemy (Tim Buchalka)", "url": "https://www.udemy.com/course/java-the-complete-java-developer-course/"}
    ],
    "Git": [
        {"title": "Git & GitHub Crash Course", "platform": "YouTube (freeCodeCamp)", "url": "https://www.youtube.com/watch?v=RGOj5yH7evk"}
    ],
    "AWS": [
        {"title": "AWS Certified Cloud Practitioner Training", "platform": "Coursera / Udemy", "url": "https://www.coursera.org/professional-certificates/aws-cloud-technology-consultant"}
    ],
    "Docker": [
        {"title": "Docker and Kubernetes: The Complete Guide", "platform": "Udemy (Stephen Grider)", "url": "https://www.udemy.com/course/docker-and-kubernetes-the-complete-guide/"}
    ],
    "Kubernetes": [
        {"title": "Kubernetes for Developers", "platform": "Coursera (Linux Foundation)", "url": "https://www.coursera.org/learn/introduction-kubernetes-developers"}
    ],
    "Terraform": [
        {"title": "HashiCorp Certified: Terraform Associate Bootcamp", "platform": "Udemy / freeCodeCamp", "url": "https://www.youtube.com/watch?v=V4caWYcKD5w"}
    ],
    "Linux": [
        {"title": "Linux Tools for Software Development", "platform": "Coursera (Linux Foundation)", "url": "https://www.coursera.org/learn/linux-tools-software-development"}
    ],
    "Networking": [
        {"title": "Introduction to Networks (CCNA v7)", "platform": "Cisco Networking Academy", "url": "https://www.netacad.com/courses/networking"}
    ],
    "Wireshark": [
        {"title": "Wireshark Packet Analysis Course", "platform": "Udemy", "url": "https://www.udemy.com/topic/wireshark/"}
    ],
    "Cryptography": [
        {"title": "Cryptography I", "platform": "Coursera (Stanford)", "url": "https://www.coursera.org/learn/crypto"}
    ],
    "Pentesting": [
        {"title": "Practical Ethical Hacking", "platform": "TCM Security Academy", "url": "https://tcm-sec.com/practical-ethical-hacking/"}
    ],
    "Security+": [
        {"title": "CompTIA Security+ (SY0-701) Course", "platform": "YouTube (Professor Messer)", "url": "https://www.professormesser.com/security-plus/sy0-701/sy0-701-video-index/"}
    ],
    "Agile": [
        {"title": "Agile with Atlassian Jira", "platform": "Coursera (Atlassian)", "url": "https://www.coursera.org/learn/agile-atlassian-jira"}
    ]
}

# Offline static roadmaps
OFFLINE_ROADMAPS = {
    "Data Analyst": """
### 🗓️ Month 1: SQL & Data Extraction Fundamentals
- **Focus**: Learn to fetch, clean, and filter database queries.
- **Key Concepts**: SELECT, JOINs, Group By, Subqueries, CTEs, Window Functions.
- **Project**: Write SQL queries to extract insight from an e-commerce database.
- **Target Cert**: Google Data Analytics Certificate.

### 🗓️ Month 2: Excel, Power BI or Tableau Visualization
- **Focus**: Building interactive, user-friendly dashboards.
- **Key Concepts**: DAX formulas, Power Query, Data Modeling, Dashboard layouts.
- **Project**: Create a Sales Performance Dashboard mapping regional revenue.
- **Target Cert**: Microsoft Certified: Power BI Data Analyst (PL-300).

### 🗓️ Month 3: Python for Data Analysis & Portfolio Build
- **Focus**: Automation and statistical summaries.
- **Key Concepts**: Pandas, NumPy, Seaborn, Matplotlib, basic statistics.
- **Project**: Customer Demographics Analysis using Jupyter Notebook.
- **Target Cert**: IBM Data Science Professional Certificate.
""",
    "Data Scientist": """
### 🗓️ Month 1: Math, Statistics, and Python Toolkit
- **Focus**: Refresh mathematical principles behind algorithms.
- **Key Concepts**: Probability, Linear Algebra, Hypothesis Testing, Pandas, NumPy, Matplotlib.
- **Project**: Exploratory Data Analysis (EDA) on a housing dataset.
- **Target Cert**: IBM Data Science Professional Certificate.

### 🗓️ Month 2: Supervised & Unsupervised Machine Learning
- **Focus**: Build, train, tune, and evaluate classical ML algorithms.
- **Key Concepts**: Regressions, Decision Trees, Random Forests, K-Means Clustering, Scikit-Learn.
- **Project**: Customer Churn Prediction model using Random Forests.
- **Target Cert**: Kaggle Machine Learning Certification.

### 🗓️ Month 3: Model Evaluation, SQL, & Deployment
- **Focus**: Write production-quality code and package your models.
- **Key Concepts**: Feature Selection, Hyperparameter Tuning, Streamlit, Git, SQL queries.
- **Project**: Deploy a ML App on Streamlit Cloud using a dataset of your choice.
""",
    "AI/ML Engineer": """
### 🗓️ Month 1: Machine Learning Core & Math
- **Focus**: Learn core supervised/unsupervised learning and calculus/linear algebra.
- **Key Concepts**: Loss functions, Gradient Descent, Scikit-Learn, Pandas.
- **Project**: Predictive Analysis API built with FastAPI.
- **Target Cert**: DeepLearning.AI Machine Learning Specialization.

### 🗓️ Month 2: Deep Learning & Neural Networks
- **Focus**: Build deep networks using PyTorch or TensorFlow.
- **Key Concepts**: CNNs, RNNs, Transformers, Optimization, Hyperparameter tuning.
- **Project**: Image Classification App using PyTorch.
- **Target Cert**: TensorFlow Developer Professional Certificate.

### 🗓️ Month 3: NLP, LLMs, & MLOps (Deployment)
- **Focus**: Natural Language Processing, LLM fine-tuning, and model monitoring.
- **Key Concepts**: HuggingFace, Prompt Engineering, Docker, MLflow, CI/CD for ML.
- **Project**: RAG (Retrieval-Augmented Generation) Chatbot for document analysis.
""",
    "Software Developer": """
### 🗓️ Month 1: Programming Languages & Data Structures
- **Focus**: Master language syntax (Python, Java, or JavaScript) and foundational CS concepts.
- **Key Concepts**: Arrays, Linked Lists, Trees, Complexity Analysis (Big O), Git.
- **Project**: CLI Task Manager app using Java or Python.
- **Target Cert**: freeCodeCamp JavaScript Algorithms and Data Structures.

### 🗓️ Month 2: Backend Development & Databases
- **Focus**: Learn to write server-side applications, route endpoints, and integrate databases.
- **Key Concepts**: RESTful APIs, Node.js (or Express/FastAPI), SQL, MongoDB, DB Schema design.
- **Project**: E-commerce Backend REST API with authentication.
- **Target Cert**: Oracle Certified Associate Java SE.

### 🗓️ Month 3: Frontend Frameworks & Full-Stack Integration
- **Focus**: Design modern interactive user interfaces and hook them to your backend.
- **Key Concepts**: HTML5, CSS3, ES6 JavaScript, React.js or Vue.js, State Management.
- **Project**: Full-stack Blog or Social Dashboard deployed on Vercel/Render.
""",
    "Business Analyst": """
### 🗓️ Month 1: Business Fundamentals & Excel
- **Focus**: Learn structural requirements gathering, business writing, and advanced Excel functions.
- **Key Concepts**: Pivot Tables, VLOOKUP/XLOOKUP, Power Query, SWOT Analysis, Agile/Scrum.
- **Project**: Market Entry Feasibility Analysis Report.
- **Target Cert**: Certified ScrumMaster (CSM).

### 🗓️ Month 2: SQL Data Querying & Dashboarding
- **Focus**: Pull and query data independently to answer business questions.
- **Key Concepts**: SQL SELECT statements, Joins, Tableau/Power BI dashboard design.
- **Project**: Interactive Business KPI dashboard mapping executive sales goals.
- **Target Cert**: Google Data Analytics Professional Certificate.

### 🗓️ Month 3: Requirements Engineering & Case Studies
- **Focus**: Write clear documentation (PRDs, User Stories) and present to stakeholders.
- **Key Concepts**: UML diagrams, User Story mapping, Wireframing, communication.
- **Project**: Complete Product Requirement Document (PRD) for a new mobile app feature.
""",
    "Cloud Engineer": """
### 🗓️ Month 1: Linux Administration & Core Cloud Networks
- **Focus**: Master command-line scripting and fundamental cloud architecture.
- **Key Concepts**: Linux Bash scripting, IAM, VPCs, DNS, Subnets, EC2, S3.
- **Project**: Bash script that automates backup of local files to an AWS S3 bucket.
- **Target Cert**: AWS Certified Cloud Practitioner / Azure Fundamentals.

### 🗓️ Month 2: Containerization & IaC (Infrastructure as Code)
- **Focus**: Package apps into portable units and model infra using code templates.
- **Key Concepts**: Docker, Kubernetes, Terraform configs, CloudFormation.
- **Project**: Infrastructure Setup on AWS using Terraform to deploy a containerized web app.
- **Target Cert**: Docker Certified Associate.

### 🗓️ Month 3: CI/CD Pipelines & Cloud Monitoring
- **Focus**: Automate the integration and deployment of code to the cloud.
- **Key Concepts**: GitHub Actions, Jenkins, Prometheus, Grafana, CloudWatch, Serverless.
- **Project**: Full CI/CD pipeline deploying a Python app to AWS ECS/EKS.
""",
    "Cybersecurity Specialist": """
### 🗓️ Month 1: Networking Foundations & Linux Commands
- **Focus**: Learn how data travels across networks and command line administration.
- **Key Concepts**: TCP/IP model, OSI layers, DNS, Subnetting, Linux terminal command line.
- **Project**: Network packet analysis report using Wireshark.
- **Target Cert**: Cisco Certified Network Associate (CCNA).

### 🗓️ Month 2: Threat Detection & Defense Operations
- **Focus**: Secure systems, set up firewalls, and detect common cyber attacks.
- **Key Concepts**: Cryptography, Firewalls, VPNs, IDS/IPS, Logs analysis.
- **Project**: Setup a local Snort IDS to detect network scans and port sweeps.
- **Target Cert**: CompTIA Security+ (SY0-701).

### 🗓️ Month 3: Penetration Testing & Ethical Hacking
- **Focus**: Conduct assessments to identify vulnerabilities in target systems.
- **Key Concepts**: OWASP Top 10, Port scanning (Nmap), Metasploit, Privilege escalation.
- **Project**: Vulnerability Assessment report on a deliberate-vulnerable virtual machine.
"""
}

def detect_skill_gaps(student_skills, target_role):
    """
    Compares student's skills with the target role skills.
    Returns:
        matching_skills (list)
        missing_skills (list)
        match_percentage (float)
    """
    required_skills = ROLE_SKILLS_DB.get(target_role, [])
    if not required_skills:
        return [], [], 0.0
        
    # Standardize input skills (strip spaces, lowercase compare)
    student_skills_clean = [s.strip().lower() for s in student_skills]
    
    matching_skills = []
    missing_skills = []
    
    for req in required_skills:
        # Check for direct or partial match
        if any(req.lower() == sk or req.lower() in sk for sk in student_skills_clean):
            matching_skills.append(req)
        else:
            missing_skills.append(req)
            
    match_percentage = len(matching_skills) / len(required_skills) if required_skills else 0.0
    return matching_skills, missing_skills, round(match_percentage * 100, 1)

def get_course_recommendations(missing_skills):
    """Returns matching courses for a list of missing skills."""
    recs = {}
    for skill in missing_skills:
        # Check if we have standard courses for this skill (exact or partial keyword check)
        matched_key = None
        for cat_skill in COURSE_CATALOG.keys():
            if cat_skill.lower() in skill.lower():
                matched_key = cat_skill
                break
        if matched_key:
            recs[skill] = COURSE_CATALOG[matched_key]
        else:
            # General fallback search text
            recs[skill] = [{
                "title": f"Search for {skill} training",
                "platform": "Coursera / Udemy",
                "url": f"https://www.coursera.org/search?query={skill.replace(' ', '%20')}"
            }]
    return recs

def get_static_roadmap(target_role):
    """Returns the pre-defined roadmap for a role."""
    return OFFLINE_ROADMAPS.get(target_role, "Roadmap not available for the selected role.")

def generate_gemini_roadmap(student_skills, target_role, missing_skills, api_key):
    """
    Generates a personalized learning roadmap using the Google Gemini API.
    """
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        skills_str = ", ".join(student_skills) if student_skills else "None (Beginner)"
        missing_str = ", ".join(missing_skills) if missing_skills else "None (Fully qualified!)"
        
        prompt = f"""
        You are an elite AI Career Mentor and Tech Coach.
        Generate a highly personalized 3-month upskilling roadmap for a student.
        
        Student Current Skills: {skills_str}
        Target Career Goal: {target_role}
        Identified Skill Gaps (Skills they need to learn): {missing_str}
        
        Create a detailed 3-month action plan. Make sure it is structured as follows in Markdown:
        
        ### 🗓️ Month 1: [Theme for Month 1 based on missing skills]
        - **Upskilling Goal**: [What they should accomplish this month]
        - **Weekly Milestones**:
          - *Week 1-2*: [Specific learning topics]
          - *Week 3-4*: [Specific learning topics]
        - **Practical Exercises**: [Hands-on actions]
        - **Suggested Resource**: [Courses, books, docs]
        
        ### 🗓️ Month 2: [Theme for Month 2 based on missing skills]
        - **Upskilling Goal**: [What they should accomplish this month]
        - **Weekly Milestones**:
          - *Week 5-6*: [Specific topics]
          - *Week 7-8*: [Specific topics]
        - **Practical Exercises**: [Mini project to build]
        
        ### 🗓️ Month 3: [Theme for Month 3: Portfolio & Job Readiness]
        - **Upskilling Goal**: [Build a project incorporating new skills and optimize resume]
        - **Milestones**: [Weekly build plan]
        - **Capstone Project**: [A specific, impressive project idea with description]
        - **Job-Ready Checklist**: [Resume update tips, GitHub upload guidelines]
        
        Be encouraging, professional, and specific. Do not use generic placeholders. Incorporate their current skills to explain how their background helps them learn the new topics faster.
        """
        
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Error generating roadmap with Gemini API: {e}. Falling back to pre-defined roadmap.")
        # Fall back to static roadmap
        return get_static_roadmap(target_role) + f"\n\n*(Note: Could not reach Gemini API. Displaying standard fallback roadmap)*"
