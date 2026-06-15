import os
import random
import pandas as pd
import numpy as np

# Ensure data and src directories exist
os.makedirs("data", exist_ok=True)

# Define pools of data
FIRST_NAMES = ["Aarav", "Aditi", "Amit", "Ananya", "Arjun", "Dev", "Diya", "Ishan", "Kavya", "Nikhil", "Pooja", "Rahul", "Riya", "Rohan", "Sanjana", "Siddharth", "Tanvi", "Varun", "Yash", "Sneha"]
LAST_NAMES = ["Kumar", "Sharma", "Verma", "Singh", "Patel", "Mehra", "Joshi", "Gupta", "Sen", "Das", "Roy", "Nair", "Rao", "Reddy", "Choudhury", "Bose", "Pillai", "Iyer", "Jha", "Mishra"]

ROLE_SKILLS = {
    "Data Analyst": ["Python", "SQL", "Excel", "Power BI", "Tableau", "Statistics", "Data Visualization"],
    "Data Scientist": ["Python", "SQL", "Machine Learning", "Statistics", "Pandas", "NumPy", "Data Visualization", "R"],
    "AI/ML Engineer": ["Python", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "NLP", "MLOps", "SQL"],
    "Software Developer": ["Java", "Python", "JavaScript", "HTML/CSS", "React.js", "Node.js", "SQL", "Git", "C++"],
    "Business Analyst": ["Excel", "SQL", "Tableau", "Power BI", "Agile", "Business Communication", "Requirements Analysis"],
    "Cloud Engineer": ["AWS", "Linux", "Docker", "Kubernetes", "Terraform", "Python", "Bash", "Cloud Security"],
    "Cybersecurity Specialist": ["Linux", "Networking", "Wireshark", "Cryptography", "Pentesting", "Firewall", "Security+"]
}

CERTIFICATIONS_POOL = [
    "AWS Certified Cloud Practitioner",
    "IBM Data Science Professional",
    "Google Data Analytics Certificate",
    "Microsoft Certified: Azure Fundamentals",
    "CompTIA Security+",
    "Cisco Certified Network Associate (CCNA)",
    "TensorFlow Developer Certificate",
    "Certified ScrumMaster (CSM)",
    "Oracle Certified Associate Java SE",
    "Docker Certified Associate"
]

PROJECTS_POOL = [
    "Sales Performance Dashboard",
    "Customer Churn Prediction App",
    "E-commerce Full Stack Web App",
    "Network Intrusion Detection System",
    "Automated Cloud Infrastructure Setup",
    "Sentiment Analysis on Product Reviews",
    "Health Insurance Cost Predictor",
    "Real-time Chat Application",
    "Portfolio Risk Analyzer",
    "Smart Attendance System using Face Recognition"
]

def generate_student_profile(role):
    # Retrieve base skills for the target role
    base_skills = ROLE_SKILLS[role]
    # Pick a random subset of 3 to 6 base skills
    num_base = min(len(base_skills), random.randint(3, 6))
    student_skills = random.sample(base_skills, num_base)
    
    # Add 1 to 2 random skills from other roles
    other_skills_pool = []
    for r, sks in ROLE_SKILLS.items():
        if r != role:
            other_skills_pool.extend(sks)
    other_skills_pool = list(set(other_skills_pool) - set(student_skills))
    
    num_other = random.randint(0, 2)
    student_skills.extend(random.sample(other_skills_pool, num_other))
    
    # Generate Certifications
    num_certs = random.choices([0, 1, 2, 3], weights=[0.3, 0.4, 0.2, 0.1])[0]
    # Map certification relevant to the role
    role_certifications = []
    if "Cloud" in role and random.random() > 0.3:
        role_certifications.append("AWS Certified Cloud Practitioner")
    if "Data" in role and random.random() > 0.3:
        role_certifications.append("IBM Data Science Professional")
    if "Cybersecurity" in role and random.random() > 0.3:
        role_certifications.append("CompTIA Security+")
        
    other_certs = list(set(CERTIFICATIONS_POOL) - set(role_certifications))
    selected_certs = role_certifications + random.sample(other_certs, max(0, num_certs - len(role_certifications)))
    
    # Generate Projects
    num_projects = random.choices([0, 1, 2, 3, 4], weights=[0.1, 0.3, 0.4, 0.15, 0.05])[0]
    selected_projects = random.sample(PROJECTS_POOL, num_projects)
    
    # Generate Academic background & experience
    cgpa = round(random.uniform(6.0, 9.8), 2)
    internship = random.choices([0, 1], weights=[0.75, 0.25])[0]
    
    # Placement formula
    # CGPA: up to 0.4 points
    cgpa_score = ((cgpa - 6.0) / 3.8) * 0.4
    # Skills count: up to 0.2 points
    skills_score = (len(student_skills) / 8.0) * 0.2
    # Certifications count: up to 0.15 points
    certs_score = (len(selected_certs) / 3.0) * 0.15
    # Projects count: up to 0.15 points
    projects_score = (len(selected_projects) / 4.0) * 0.15
    # Internship: up to 0.1 points
    intern_score = internship * 0.1
    
    base_prob = cgpa_score + skills_score + certs_score + projects_score + intern_score
    # Add random noise
    noise = random.uniform(-0.1, 0.1)
    placement_prob = np.clip(base_prob + noise, 0.0, 1.0)
    
    # Placed if prob is > 0.55
    placed = 1 if placement_prob > 0.55 else 0
    
    return {
        "Skills": ", ".join(student_skills),
        "Certifications": ", ".join(selected_certs) if selected_certs else "None",
        "Projects": ", ".join(selected_projects) if selected_projects else "None",
        "CGPA": cgpa,
        "Internship": internship,
        "Placement_Probability": round(placement_prob * 100, 1),
        "Placed": placed
    }

def main():
    print("Generating student profiles...")
    data = []
    
    roles = list(ROLE_SKILLS.keys())
    
    for _ in range(1000):
        # Choose name
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        # Choose role
        role = random.choice(roles)
        # Generate profile details
        profile = generate_student_profile(role)
        
        # Merge dicts
        profile["Name"] = name
        profile["Interested_Role"] = role
        data.append(profile)
        
    df = pd.DataFrame(data)
    
    # Reorder columns
    cols = ["Name", "CGPA", "Skills", "Certifications", "Projects", "Internship", "Interested_Role", "Placement_Probability", "Placed"]
    df = df[cols]
    
    # Save to CSV
    output_path = os.path.join("data", "student_careers.csv")
    df.to_csv(output_path, index=False)
    print(f"Dataset of {len(df)} records generated successfully at: {output_path}")

if __name__ == "__main__":
    main()
