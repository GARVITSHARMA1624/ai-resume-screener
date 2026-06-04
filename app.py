import os
import re
import streamlit as st
import pandas as pd
import numpy as np

# Core UI and Document Processing imports
import pdfplumber
import docx

# ==========================================
# 1. PAGE CONFIGURATION & THEME
# ==========================================
st.set_page_config(
    page_title="AI Resume Screening & Ranking Hub",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern UI Enhancements - Theme Agnostic & Clean Contrast
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        opacity: 0.8;
        margin-bottom: 2rem;
    }
    .badge {
        padding: 0.35rem 0.8rem;
        border-radius: 8px;
        font-weight: 600;
        display: inline-block;
    }
    .success-badge { background-color: #d1fae5; color: #065f46; }
    .warning-badge { background-color: #fef3c7; color: #92400e; }
    .danger-badge { background-color: #fee2e2; color: #991b1b; }
    </style>
""", unsafe_allow_html=True)


# ==========================================
# 2. DOCUMENT EXTRACTION FUNCTIONS
# ==========================================
def extract_text_from_pdf(file) -> str:
    """Extracts raw text content from an uploaded PDF file."""
    text = ""
    try:
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
    return text

def extract_text_from_docx(file) -> str:
    """Extracts raw text content from an uploaded DOCX file."""
    text = ""
    try:
        doc = docx.Document(file)
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
    except Exception as e:
        st.error(f"Error reading DOCX: {e}")
    return text

def extract_text_from_txt(file) -> str:
    """Extracts raw text content from an uploaded TXT file."""
    try:
        return str(file.read(), "utf-8", errors="ignore")
    except Exception as e:
        st.error(f"Error reading TXT: {e}")
        return ""

def parse_resume(file) -> str:
    """Routing function to parse files based on extension."""
    filename = file.name.lower()
    if filename.endswith('.pdf'):
        return extract_text_from_pdf(file)
    elif filename.endswith('.docx'):
        return extract_text_from_docx(file)
    elif filename.endswith('.txt'):
        return extract_text_from_txt(file)
    else:
        return ""


# ==========================================
# 3. TEXT PROCESSING & SKILL DETECTION
# ==========================================
TARGET_SKILLS = [
    "Python", "SQL", "Power BI", "Excel", "Machine Learning", 
    "Deep Learning", "TensorFlow", "Pandas", "NumPy", "Tableau", "Statistics"
]

def detect_skills(text: str) -> list:
    """Matches text against the targeted skills list using Regex boundaries."""
    found_skills = []
    text_lower = text.lower()
    
    for skill in TARGET_SKILLS:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
            
    return found_skills


# ==========================================
# 4. SCORING ENGINE & RECOMMENDATIONS
# ==========================================
def calculate_resume_score(text: str, found_skills: list) -> tuple:
    """
    Calculates a modular comprehensive score out of 100 based on keyword density
    and structural rules. Pure Python framework prevents AppLocker DLL crashes.
    """
    if not text.strip():
        return 0, ["The uploaded file appears to be empty or unreadable."]
        
    # Pillar 1: Keywords and Skills (Scale up to 60 points)
    skill_ratio = len(found_skills) / len(TARGET_SKILLS)
    keyword_component = skill_ratio * 60
    
    # Pillar 2: Industry Terminology Presence (Bonus 20 points)
    tech_density_bonus = 0
    industry_terms = ["data", "analytics", "development", "pipeline", "system", "models"]
    for term in industry_terms:
        if term in text.lower():
            tech_density_bonus += 3.33
            
    # Pillar 3: Structural/Length Check (20 Points)
    word_count = len(text.split())
    if 200 <= word_count <= 1500:
        length_component = 20
    else:
        length_component = 10
        
    total_score = int(keyword_component + tech_density_bonus + length_component)
    total_score = min(max(total_score, 0), 100)
    
    # Generate Dynamic Suggestions
    suggestions = []
    missing_skills = [s for s in TARGET_SKILLS if s not in found_skills]
    
    if missing_skills:
        suggestions.append(f"💡 **Targeted Upskilling**: Try to integrate references to: {', '.join(missing_skills[:4])}.")
    if word_count < 200:
        suggestions.append("📝 **Expand Content**: Your resume is relatively brief. Elaborate on project deliverables.")
    elif word_count > 1500:
        suggestions.append("✂️ **Streamline Structure**: Condense long statements to optimize parsing readability.")
        
    return total_score, suggestions


# ==========================================
# 5. STREAMLIT USER INTERFACE WORKFLOW
# ==========================================
def main():
    st.markdown("<div class='main-header'>AI Resume Screening & Ranking Hub</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Upload candidate resumes to automatically parse text, evaluate skill matches, check structural health, and rank results.</div>", unsafe_allow_html=True)
    
    # Sidebar control panel
    st.sidebar.header("📂 Data Ingestion Panel")
    uploaded_files = st.sidebar.file_uploader(
        "Drop Resumes Here",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )
    
    st.sidebar.subheader("🎯 Tracked System Skills")
    st.sidebar.write(", ".join(TARGET_SKILLS))
    
    if not uploaded_files:
        st.info("👋 Welcome! Please upload one or more candidate resumes in the sidebar panel to launch analysis.")
        return
        
    parsed_candidates = []
    
    for file in uploaded_files:
        text = parse_resume(file)
        skills = detect_skills(text)
        score, feedback = calculate_resume_score(text, skills)
        
        parsed_candidates.append({
            "Candidate Name": file.name,
            "Skills Found": skills,
            "Skill Count": len(skills),
            "Score": score,
            "Feedback": feedback,
            "Raw Text": text
        })
            
    df = pd.DataFrame(parsed_candidates)
    df = df.sort_values(by="Score", ascending=False).reset_index(drop=True)
    
    # --- FIXED METRIC CARDS ---
    # Replacing custom HTML divs with native elements that dynamically adapt text colors to dark/light mode
    st.markdown("### 📈 Pipeline Health Overview")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Processed", value=f"{len(df)} Resumes")
    with col2:
        top_candidate = df.iloc[0]['Candidate Name']
        # Truncate long names slightly to fit cleanly inside native container limits
        if len(top_candidate) > 22:
            top_candidate = top_candidate[:19] + "..."
        st.metric(label="Pipeline Leader", value=top_candidate, delta=f"{df.iloc[0]['Score']} Points")
    with col3:
        st.metric(label="Average Match Rating", value=f"{int(df['Score'].mean())} / 100")
        
    st.markdown("---")
    
    # ==========================================
    # 6. DASHBOARD & VISUALIZATIONS
    # ==========================================
    st.subheader("📊 Analytical Pipeline Dashboard")
    viz_col1, viz_col2 = st.columns([3, 2])
    
    with viz_col1:
        st.markdown("**Candidate Match Distribution**")
        chart_df = df.set_index("Candidate Name")[["Score"]].copy()
        st.bar_chart(chart_df, color="#2563EB", use_container_width=True)
        
    with viz_col2:
        st.markdown("**Skill Distribution Frequency Across Batches**")
        all_skills = []
        for s_list in df["Skills Found"]:
            all_skills.extend(s_list)
            
        if all_skills:
            skill_counts = pd.Series(all_skills).value_counts().reset_index()
            skill_counts.columns = ["Skill", "Frequency"]
            st.dataframe(
                skill_counts,
                column_config={"Frequency": st.column_config.ProgressColumn("Frequency", format="%d", min_value=0, max_value=len(df))},
                hide_index=True,
                use_container_width=True
            )
        else:
            st.caption("No targeted data science skills matched inside the current document suite.")

    # ==========================================
    # 7. LEADERBOARD & INDEPTH INSPECTOR
    # ==========================================
    st.markdown("---")
    st.subheader("🏆 Candidate Screening Leaderboard")
    
    display_df = df.copy()
    display_df["Skills Detected"] = display_df["Skills Found"].apply(lambda x: ", ".join(x) if x else "None")
    
    st.dataframe(
        display_df[["Candidate Name", "Score", "Skill Count", "Skills Detected"]],
        column_config={
            "Score": st.column_config.NumberColumn("ATS Score Match", format="%d 🎯"),
            "Skill Count": "Total Matches",
        },
        use_container_width=True,
        hide_index=True
    )
    
    st.markdown("---")
    st.subheader("🔍 Individual Profile Audit Inspector")
    
    selected_candidate = st.selectbox("Choose a candidate profile to audit:", df["Candidate Name"].unique())
    candidate_data = df[df["Candidate Name"] == selected_candidate].iloc[0]
    
    inspect_col1, inspect_col2 = st.columns([1, 1])
    
    with inspect_col1:
        st.markdown(f"### Assessment Score: **{candidate_data['Score']}/100**")
        
        if candidate_data['Score'] >= 75:
            st.markdown("<span class='badge success-badge'>Strong Technical Fit</span>", unsafe_allow_html=True)
        elif candidate_data['Score'] >= 45:
            st.markdown("<span class='badge warning-badge'>Moderate Pipeline Fit</span>", unsafe_allow_html=True)
        else:
            st.markdown("<span class='badge danger-badge'>Requires Comprehensive Review</span>", unsafe_allow_html=True)
            
        st.markdown("#### Found Stack Targets")
        if candidate_data["Skills Found"]:
            st.write(candidate_data["Skills Found"])
        else:
            st.caption("Zero core keywords flagged inside candidate text profile.")
            
        st.markdown("#### System AI Improvement Roadmap")
        for tip in candidate_data["Feedback"]:
            st.write(tip)
            
    with inspect_col2:
        st.markdown("### Raw Extracted Resume Content")
        with st.expander("Click to review source text parsed by engine", expanded=False):
            st.text_area(
                label="Extracted Character Array Data Stream",
                value=candidate_data["Raw Text"],
                height=400,
                disabled=True,
                label_visibility="collapsed"
            )

if __name__ == "__main__":
    main()