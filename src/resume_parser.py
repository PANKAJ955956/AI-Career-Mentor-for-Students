import re
import json
from pypdf import PdfReader
import google.generativeai as genai

# Standard list of technical skills to look for in offline mode
TECHNICAL_SKILLS_POOL = [
    "Python", "SQL", "Excel", "Power BI", "Tableau", "Statistics", "Data Visualization",
    "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "NLP", "MLOps", "R", "Pandas", "NumPy",
    "Java", "JavaScript", "HTML/CSS", "HTML", "CSS", "React.js", "React", "Node.js", "Node", "Git", "C++", "C#",
    "Agile", "Business Communication", "Requirements Analysis", "Scrum",
    "AWS", "Linux", "Docker", "Kubernetes", "Terraform", "Bash", "Cloud Security", "Azure", "GCP",
    "Networking", "Wireshark", "Cryptography", "Pentesting", "Firewall", "Security+", "Linux"
]

# Standard certifications to match offline
CERTIFICATIONS_POOL = [
    "AWS Certified Cloud Practitioner", "AWS Certified", "IBM Data Science Professional", "IBM Data Science", 
    "Google Data Analytics Certificate", "Google Data Analytics", "Microsoft Certified: Azure Fundamentals", 
    "Azure Fundamentals", "CompTIA Security+", "Security+", "Cisco Certified Network Associate", "CCNA", 
    "TensorFlow Developer Certificate", "TensorFlow Developer", "Certified ScrumMaster", "CSM", 
    "Oracle Certified Associate Java SE", "Docker Certified Associate"
]

# Common projects keywords to look for
PROJECT_KEYWORDS = [
    "Sales Performance Dashboard", "Customer Churn Prediction", "E-commerce Full Stack Web App",
    "Network Intrusion Detection System", "Automated Cloud Infrastructure Setup", "Sentiment Analysis",
    "Health Insurance Cost Predictor", "Real-time Chat Application", "Portfolio Risk Analyzer",
    "Smart Attendance System"
]

def extract_text_from_pdf(pdf_file):
    """Extracts raw text from a PDF file object."""
    try:
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

def parse_resume_offline(text):
    """
    Parses resume text offline using regular expressions and keyword dictionaries.
    Highly reliable fallback that requires no API keys or internet connection.
    """
    # Extract Email
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    email = email_match.group(0) if email_match else "Not Found"
    
    # Extract Phone (variety of common formats)
    phone_match = re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
    phone = phone_match.group(0) if phone_match else "Not Found"
    
    # Simple heuristic for Name: usually the first non-empty line
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    name = "Student"
    if lines:
        # Check if the first line doesn't look like an email or heading
        if "@" not in lines[0] and len(lines[0]) < 40 and not lines[0].lower().startswith("resume"):
            name = lines[0]

    # Extract Skills
    found_skills = []
    # Use word boundary searches for precise matches (preventing 'R' matching inside 'React' etc.)
    for skill in TECHNICAL_SKILLS_POOL:
        # For special characters like C++, C#, React.js, HTML/CSS, we need custom escaping
        escaped_skill = re.escape(skill)
        if skill == "R":
            # 'R' must be isolated
            pattern = r'\b[R|r]\b'
        elif skill == "C++":
            pattern = r'C\+\+'
        elif skill == "C#":
            pattern = r'C\#'
        else:
            pattern = rf'\b{escaped_skill}\b'
            
        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)
            
    # Extract Certifications
    found_certs = []
    for cert in CERTIFICATIONS_POOL:
        escaped_cert = re.escape(cert)
        if re.search(rf'\b{escaped_cert}\b', text, re.IGNORECASE):
            # De-duplicate certifications (e.g. AWS Certified vs AWS Certified Cloud Practitioner)
            found_certs.append(cert)
            
    # De-duplicate cert prefixes (e.g., if both "AWS Certified" and "AWS Certified Cloud Practitioner" found, keep the longer)
    cleaned_certs = []
    found_certs = sorted(found_certs, key=len, reverse=True)
    for cert in found_certs:
        if not any(cert in c for c in cleaned_certs):
            cleaned_certs.append(cert)
            
    # Extract Projects
    found_projects = []
    # Offline: search for section starting with Projects or work experience, and extract lines
    # Also look for project keywords
    for proj in PROJECT_KEYWORDS:
        if re.search(re.escape(proj), text, re.IGNORECASE):
            found_projects.append(proj)
            
    # Fallback to general list check if projects list is empty
    if not found_projects:
        # Look for a project section in the text
        project_section_match = re.search(r'(?:projects|academic projects|key projects)([\s\S]+?)(?:education|certifications|skills|experience|$)', text, re.IGNORECASE)
        if project_section_match:
            lines = project_section_match.group(1).strip().split('\n')
            for line in lines[:3]:  # Capture first 3 lines
                line = line.strip().strip('-*•').strip()
                if len(line) > 10 and len(line) < 100:
                    found_projects.append(line)
                    
    # Estimate CGPA if present
    cgpa_match = re.search(r'\b(?:cgpa|gpa)\b[:\s\-]*([0-9]\.[0-9]+)', text, re.IGNORECASE)
    cgpa = float(cgpa_match.group(1)) if cgpa_match else 7.5
    
    # Estimate Internships
    intern_match = re.search(r'\b(?:intern|internship|trainee|work experience|experience)\b', text, re.IGNORECASE)
    internship = 1 if intern_match else 0
    
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": list(set(found_skills)),
        "certifications": cleaned_certs if cleaned_certs else ["None"],
        "projects": found_projects if found_projects else ["None"],
        "cgpa": cgpa,
        "internship": internship
    }

def parse_resume_with_gemini(text, api_key):
    """
    Parses resume text using Google Gemini API to extract structured fields.
    """
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = f"""
        You are an expert AI Resume Parser. Analyze the following resume text and extract structured information in JSON format.
        
        Fields to extract:
        1. name: Student's name (string)
        2. email: Email address (string)
        3. phone: Phone number (string)
        4. skills: List of technical skills, e.g. ["Python", "SQL", "Machine Learning"]. Match them to standard industry names. (array of strings)
        5. certifications: List of certifications obtained, e.g. ["IBM Data Science Professional", "AWS Certified Cloud Practitioner"]. (array of strings)
        6. projects: List of projects, e.g. ["Sales Dashboard", "Customer Churn Prediction"]. (array of strings)
        7. cgpa: Find the CGPA or GPA out of 10 or 4 (float). If not found, default to 7.5.
        8. internship: Check if they have internship or work experience. Return 1 if they do, 0 otherwise (integer).
        
        Ensure the output is valid JSON and only the JSON object, without markdown formatting.
        
        Resume text:
        {text}
        """
        
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Clean markdown code block wraps if present
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()
        
        data = json.loads(response_text)
        return {
            "name": data.get("name", "Student"),
            "email": data.get("email", "Not Found"),
            "phone": data.get("phone", "Not Found"),
            "skills": data.get("skills", []),
            "certifications": data.get("certifications", ["None"]),
            "projects": data.get("projects", ["None"]),
            "cgpa": float(data.get("cgpa", 7.5)),
            "internship": int(data.get("internship", 0))
        }
    except Exception as e:
        print(f"Error parsing with Gemini API: {e}. Falling back to offline parser.")
        return parse_resume_offline(text)

def parse_uploaded_resume(pdf_file, api_key=None):
    """Main entry point to parse a PDF file, choosing between offline and online methods."""
    text = extract_text_from_pdf(pdf_file)
    if not text:
        return {
            "name": "Student",
            "email": "Not Found",
            "phone": "Not Found",
            "skills": [],
            "certifications": ["None"],
            "projects": ["None"],
            "cgpa": 7.5,
            "internship": 0
        }
        
    if api_key:
        return parse_resume_with_gemini(text, api_key)
    else:
        return parse_resume_offline(text)
