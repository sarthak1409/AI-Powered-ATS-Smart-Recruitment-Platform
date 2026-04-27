import streamlit as st
import plotly.graph_objects as go
from . import utils
from . import cover_letter_ui
from . import mock_interview_ui

# Shorthand for Material Icon span
def mi(name, cls=""):
    extra = f" {cls}" if cls else ""
    return f"<span class='mi{extra}'>{name}</span>"


def clear_all_analysis_caches():
    """Clears ALL cached analysis data from session state.
    This must be called whenever the resume is updated so that
    all subsequent analyses use the fresh resume data."""
    keys_to_delete = []
    for key in st.session_state:
        if any(key.startswith(prefix) for prefix in [
            "related_skills_data_",   # AI suggested skills cache per context
            "match_data_",            # Job match results per job_id
            "enhanced_match_data_",   # Enhanced match results per job_id
            "sample_match_data",      # Sample JD analysis
            "enhanced_sample_match_data",  # Enhanced sample JD analysis
            "ai_suggested_skills_",   # Multiselect selections
            "manual_skills_",         # Manual skill text inputs
            "confirm_missing_",       # Missing skills confirmations
        ]):
            keys_to_delete.append(key)
    
    for key in keys_to_delete:
        del st.session_state[key]


def render_candidate_dashboard():
    name = st.session_state.get('name', 'Candidate')
    st.markdown(f"<h1 style='text-align:center; color:white; margin-bottom:30px;'>{mi('waving_hand','mi-amber mi-lg')} Welcome back, {name}!</h1>", unsafe_allow_html=True)
    
    # Resume Upload Section
    if 'resume_uploaded' not in st.session_state:
        st.session_state['resume_uploaded'] = False
        
    # Fetch resume from backend on load
    resume_data = utils.get_current_resume(st.session_state['token'])
    if resume_data.get('has_resume'):
        st.session_state['resume_uploaded'] = True
        st.markdown(f"<p style='color:#38ef7d;'>{mi('description','mi-green')} Active Resume: <strong>{resume_data['filename']}</strong> &nbsp;|&nbsp; Uploaded: {resume_data['uploaded_at'][:10]}</p>", unsafe_allow_html=True)
        
        if st.checkbox("Update Resume?"):
            uploaded_file = st.file_uploader("Upload New Resume (PDF/DOCX)", type=['pdf', 'docx'])
            if uploaded_file and st.button("Update Analysis"):
                with st.spinner("Parsing New Profile..."):
                     res = utils.upload_resume(st.session_state['token'], uploaded_file)
                     if 'id' in res:
                         st.success("Resume Updated!")
                         st.session_state['resume_uploaded'] = True
                         # Clear ALL cached analysis data so everything refreshes
                         clear_all_analysis_caches()
                         st.rerun()
    else:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown(f"<h3>{mi('upload_file','mi-green')} Upload Resume</h3>", unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Upload your Resume (PDF/DOCX)", type=['pdf', 'docx'])
    
        if uploaded_file and st.button("Analyze Resume"):
            with st.spinner("Parsing AI Profile..."):
                res = utils.upload_resume(st.session_state['token'], uploaded_file)
                if 'id' in res:
                    st.success("Resume uploaded and parsed successfully.")
                    st.session_state['resume_uploaded'] = True
                    # Clear ALL cached analysis data
                    clear_all_analysis_caches()
                    st.rerun()
                else:
                    st.error("Upload Failed")
        st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.get('resume_uploaded', False):
        tab1, tab2, tab3, tab4 = st.tabs(["Search Jobs", "ATS Changer for Sample JD", "Cover Letter", "Mock Interview"])
        
        with tab1:
            render_search_jobs_tab()
            
        with tab2:
            render_sample_jd_tab()
        
        with tab3:
            cover_letter_ui.render_cover_letter_section()

        with tab4:
            mock_interview_ui.render_mock_interview_section()


# ============================================================
# ADVANCED AI SKILL ENHANCEMENT PANEL
# ============================================================

def render_ai_skill_enhancement_panel(context_key="default"):
    """
    Renders the Advanced AI Skill Enhancement panel.
    The AI reads the resume, detects the user's domain(s), and ONLY suggests
    skills relevant to that specific domain — not all skills.
    """
    
    st.markdown("---")
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, rgba(17,153,142,0.15), rgba(56,239,125,0.15)); 
                border: 1px solid rgba(56,239,125,0.3); border-radius: 12px; padding: 20px; margin: 10px 0;'>
        <h3 style='color: #38ef7d; margin: 0 0 5px 0;'>{mi('auto_awesome','mi-green')} Advanced AI Skill Enhancement</h3>
        <p style='color: rgba(255,255,255,0.7); margin: 0; font-size: 14px;'>
            Our AI reads your resume, detects your domain, and suggests only relevant frameworks,
            libraries and tools you likely know but did not list. Select the ones you are proficient in.
        </p>
    </div>
    """, unsafe_allow_html=True)

    
    # Fetch related skills (cached in session)
    related_key = f'related_skills_data_{context_key}'
    if related_key not in st.session_state:
        with st.spinner("AI is reading your resume and detecting your domain..."):
            related_data = utils.get_related_skills(st.session_state['token'])
            st.session_state[related_key] = related_data
    
    related_data = st.session_state[related_key]
    suggested_skills = related_data.get('suggested_skills', {})
    resume_skills = related_data.get('resume_skills', [])
    detected_domains = related_data.get('detected_domains', [])
    
    selected_additional = []
    
    # Show Detected Domains
    if detected_domains:
        domain_tags = " &nbsp;|&nbsp; ".join([f"<span style='background: linear-gradient(90deg, #11998e, #38ef7d); color: white; padding: 4px 14px; border-radius: 20px; font-size: 13px; font-weight: 600;'>{d}</span>" for d in detected_domains])
        st.markdown(f"""
        <div style='background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); 
                    border-radius: 10px; padding: 14px 18px; margin: 10px 0;'>
            <p style='margin: 0 0 8px 0; font-size: 13px; color: rgba(255,255,255,0.5);'>
                <span class='mi mi-sm mi-muted'>travel_explore</span> AI Detected Domain(s) from your resume:
            </p>
            {domain_tags}
        </div>
        """, unsafe_allow_html=True)
    
    if suggested_skills:
        st.markdown(f"<h4>{mi('checklist','mi-green mi-sm')} Related Skills in Your Domain</h4>", unsafe_allow_html=True)
        st.caption("These skills are specific to your detected domain. Select the ones you are proficient in:")
        
        # Collect all suggested skills (already domain-filtered by backend)
        all_suggested = []
        for parent_skill, related_list in suggested_skills.items():
            all_suggested.extend(related_list)
        
        # Deduplicate
        all_suggested = sorted(list(set(all_suggested)))
        
        if all_suggested:
            selected_from_ai = st.multiselect(
                "Select skills you know (AI-suggested for your domain)",
                options=all_suggested,
                default=[],
                key=f"ai_suggested_skills_{context_key}",
                help="Only skills relevant to your detected domain are shown here"
            )
            selected_additional.extend(selected_from_ai)
        
        # Show which parent skill triggered each suggestion
        with st.expander("Why are these skills suggested?"):
            st.caption("Each suggestion is based on a skill already found in your resume:")
            for parent_skill, related_list in suggested_skills.items():
                related_str = ", ".join(related_list[:8])
                st.markdown(f"- Because you know **{parent_skill}** → you might also know: *{related_str}*")
    else:
        st.info("No domain-specific suggestions available. You can still add skills manually below.")
    
    # Manual Additional Skills
    st.markdown(f"<h4>{mi('edit','mi-blue mi-sm')} Add Any Additional Skills</h4>", unsafe_allow_html=True)
    st.caption("Have skills not listed above? Type them below (comma-separated):")
    
    manual_skills_input = st.text_input(
        "Additional skills (comma separated)", 
        placeholder="e.g., Docker, AWS Lambda, GraphQL, Figma",
        key=f"manual_skills_{context_key}"
    )
    
    if manual_skills_input:
        manual_list = [s.strip().lower() for s in manual_skills_input.split(",") if s.strip()]
        selected_additional.extend(manual_list)
    
    # Deduplicate
    selected_additional = list(set(selected_additional))
    
    if selected_additional:
        st.success(f"{len(selected_additional)} additional skills will be considered for matching: {', '.join(selected_additional[:10])}")
    
    return selected_additional


def render_missing_skills_confirmation(missing_skills, context_key="default"):
    """
    After initial analysis, show missing skills and let user confirm which ones they actually know.
    Returns list of confirmed known skills from the missing list.
    """
    if not missing_skills:
        return []
    
    st.markdown("---")
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, rgba(255,193,7,0.15), rgba(255,152,0,0.15)); 
                border: 1px solid rgba(255,193,7,0.3); border-radius: 12px; padding: 20px; margin: 10px 0;'>
        <h3 style='color: #FFC107; margin: 0 0 5px 0;'>{mi('target','mi-amber')} Do You Know Any of These Missing Skills?</h3>
        <p style='color: rgba(255,255,255,0.7); margin: 0; font-size: 14px;'>
            These skills were found in the job description but not in your resume. 
            If you actually know any of them, select below for a more accurate score!
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    confirmed = st.multiselect(
        "Select skills you actually know from the missing list",
        options=missing_skills,
        default=[],
        key=f"confirm_missing_{context_key}",
        help="Selecting skills here means you know them but didn't add to your resume"
    )
    
    if confirmed:
        st.info(f"{len(confirmed)} skills confirmed. Click 'Re-analyze with Enhanced AI' to recalculate your score.")
    
    return confirmed


def render_bonus_breakdown(bonus_breakdown, bonus_score):
    """Renders a visual breakdown of bonus points."""
    if bonus_score <= 0:
        return
        
    st.markdown(f"<h3>{mi('workspace_premium','mi-amber')} Bonus Points Breakdown</h3>", unsafe_allow_html=True)
    st.markdown(f"**Total Bonus: +{bonus_score} points**")
    
    categories = {
        "certifications": {"icon": "verified", "label": "Certifications", "max": 5, "color": "#4CAF50"},
        "achievements":   {"icon": "military_tech", "label": "Achievements", "max": 4, "color": "#FF9800"},
        "experience":     {"icon": "work", "label": "Experience", "max": 4, "color": "#2196F3"},
        "extracurricular":{"icon": "groups", "label": "Extracurricular", "max": 3, "color": "#9C27B0"},
        "soft_skills":    {"icon": "handshake", "label": "Soft Skills", "max": 2, "color": "#00BCD4"}
    }
    
    cols = st.columns(len(categories))
    for i, (key, meta) in enumerate(categories.items()):
        with cols[i]:
            info = bonus_breakdown.get(key, {"score": 0, "found": []})
            score = info["score"]
            found = info.get("found", [])
            
            # Progress bar style
            pct = (score / meta["max"]) * 100 if meta["max"] > 0 else 0
            st.markdown(f"""
            <div style='text-align: center; padding: 10px; background: rgba(255,255,255,0.05); 
                        border-radius: 10px; border: 1px solid rgba(255,255,255,0.1);'>
                <span class='material-icons' style='font-size:28px; color:{meta["color"]};'>{meta['icon']}</span>
                <p style='margin: 5px 0 2px 0; font-size: 12px; color: rgba(255,255,255,0.6);'>{meta['label']}</p>
                <p style='margin: 0; font-size: 20px; font-weight: bold; color: {meta["color"]};'>+{score}</p>
                <p style='margin: 0; font-size: 10px; color: rgba(255,255,255,0.4);'>/ {meta["max"]} max</p>
            </div>
            """, unsafe_allow_html=True)
            
            if found:
                st.caption(", ".join(found[:3]))


def render_enhanced_results(match_data, context_key="default", job_id=None):
    """Renders the enhanced match results with bonus breakdown."""
    
    score = match_data['match_percentage']
    app_status = match_data.get('application_status', 'N/A')
    is_enhanced = match_data.get('enhanced', False)
    
    # Header with Score & Apply Action
    col_score, col_action = st.columns([1, 1])
    
    with col_score:
        st.markdown(f"**{'Enhanced ' if is_enhanced else ''}Match Score**")
        score_color = '#4CAF50' if score > 70 else '#FFC107' if score > 40 else '#F44336'
        st.markdown(f"<h1 style='text-align: left; font-size: 80px; color: {score_color};'>{int(score)}%</h1>", unsafe_allow_html=True)
        
        if is_enhanced:
            bonus = match_data.get('bonus_score', 0)
            total_skills = match_data.get('total_skills_considered', 0)
            st.caption(f"Enhanced with {total_skills} total skills | +{bonus} bonus points")
    
    with col_action:
        if job_id is not None:
            st.markdown("### Application Status")
            
            if app_status == "Not Applied":
                st.info("You haven't applied to this job yet.")
                if st.button("Apply Now", type="primary", key=f"apply_btn_{context_key}"):
                    with st.spinner("Submitting Application..."):
                        res = utils.apply_for_job(st.session_state['token'], job_id, score)
                        if res:
                            if res.get('status') == 'closed':
                                st.error(f"Application failed: {res.get('msg', 'Job is closed')}")
                            else:
                                final_status = res.get('status', 'pending')
                                st.success(f"Application Submitted! Status: {final_status.upper()}")
                                st.rerun()
            else:
                if app_status == "shortlisted":
                    st.success(f"Status: SHORTLISTED")
                    st.markdown("The recruiter has expressed interest in your profile.")
                elif app_status == "rejected":
                    st.error(f"Status: REJECTED")
                    st.markdown("You were not selected for this role.")
                elif app_status == "pending":
                    st.warning(f"Status: PENDING REVIEW")
                    st.markdown("Your application is under review.")
                else:
                    st.info(f"Status: {app_status.upper()}")
    
    # Bonus Breakdown
    st.markdown("---")
    bonus_breakdown = match_data.get('bonus_breakdown', {})
    bonus_score = match_data.get('bonus_score', 0)
    if bonus_breakdown and bonus_score > 0:
        render_bonus_breakdown(bonus_breakdown, bonus_score)

    # Match Explanation
    st.markdown("---")
    st.markdown(f"<h3>{mi('insights','mi-blue')} Match Analysis</h3>", unsafe_allow_html=True)
    st.markdown(match_data.get('explanation', 'No explanation available.'))
    
    # Resume Optimization Tips
    st.markdown("---")
    st.markdown(f"<h3>{mi('tips_and_updates','mi-amber')} Resume Optimization Tips</h3>", unsafe_allow_html=True)
    st.markdown("Actionable advice to improve your resume for this role:")
    
    feedback_list = match_data.get('resume_feedback', [])
    if feedback_list:
        for tip in feedback_list:
            st.write(tip)
    else:
        st.success("No critical issues found! Your resume looks great.")
        
    st.markdown("---")

    col1, col2 = st.columns(2)
    
    # Skill Gap Chart
    with col1:
        present = len(match_data['gap_analysis']['present_skills'])
        missing = len(match_data['gap_analysis']['missing_skills'])
        fig = go.Figure(data=[go.Pie(
            labels=['Matching Skills', 'Missing Skills'], 
            values=[present, missing], 
            hole=.3,
            marker_colors=['#4CAF50', '#F44336']
        )])
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="white")
        st.plotly_chart(fig, use_container_width=True, key=f"pie_chart_{context_key}")
    
    with col2:
        st.markdown(f"<h3>{mi('rule','mi-green')} Skill Gap</h3>", unsafe_allow_html=True)
        st.success(f"Present: {', '.join(match_data['gap_analysis']['present_skills'])}")
        if match_data['gap_analysis']['missing_skills']:
            st.warning(f"Missing: {', '.join(match_data['gap_analysis']['missing_skills'])}")
        else:
            st.success("No missing skills. All required skills are present.")

    # Roadmap
    st.markdown("---")
    st.markdown(f"<h3>{mi('map','mi-green')} Personalized Learning Roadmap</h3>", unsafe_allow_html=True)
    roadmap = match_data.get('roadmap', {})
    for skill, plan in roadmap.items():
        with st.expander(f"Learn: {skill}"):
            st.write(f"**Month 1:** {plan['30_days']}")
            st.write(f"**Month 2:** {plan['60_days']}")
            st.write(f"**Month 3:** {plan['90_days']}")
            if 'resource_link' in plan:
                st.markdown(f"**Watch Tutorials:** [YouTube Search for {skill}]({plan['resource_link']})")
    
    # Alternative Roles (only for job matching)
    alternatives = match_data.get('alternative_roles', [])
    if alternatives:
        st.markdown("---")
        st.markdown(f"<h3>{mi('compare_arrows','mi-blue')} Alternative Role Suggestions</h3>", unsafe_allow_html=True)
        st.info("Based on your skill set, you may also be a strong fit for:")
        
        cols = st.columns(3)
        for i, role in enumerate(alternatives):
            with cols[i]:
                company_name = role.get('company', 'Unknown')
                st.markdown(f"<div class='glass-card' style='text-align: center;'><h4>{role['title']}</h4><p><i>{company_name}</i></p><h2 style='color: #4CAF50;'>{int(role['score'])}%</h2><small>Match Score</small></div>", unsafe_allow_html=True)
    elif score < 50 and job_id is not None:
        st.warning("No closer matches found. Consider upskilling based on the roadmap!")


# ============================================================
# TAB 1: SEARCH JOBS (Enhanced)
# ============================================================

def render_search_jobs_tab():
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown(f"<h3>{mi('work_history','mi-green')} Find Matches</h3>", unsafe_allow_html=True)
    jobs = utils.fetch_jobs()
    
    if not jobs:
        st.info("No jobs posted yet.")
        st.markdown("</div>", unsafe_allow_html=True)
        return
    
    # Format: ID: Title (Company)
    job_options = {f"{j['id']}: {j['title']} ({j.get('company_name', 'Unknown Company')})": j['id'] for j in jobs}
    selected_job_label = st.selectbox("Select a Job Position", list(job_options.keys()))
    job_id = job_options[selected_job_label]
    
    # ============ STEP 0: AI SKILL ENHANCEMENT ============
    additional_skills = render_ai_skill_enhancement_panel(context_key=f"job_{job_id}")
    
    st.markdown("---")
    
    match_key = f"match_data_{job_id}"
    
    # ============ STEP 1: CHECK MATCH COMPATIBILITY ============
    if st.button("Check Match Compatibility", key=f"basic_match_{job_id}"):
        with st.spinner("Crunching Numbers & Analyzing Skills..."):
            if additional_skills:
                match_data = utils.enhanced_match_job(
                    st.session_state['token'], job_id,
                    additional_skills=additional_skills
                )
            else:
                match_data = utils.match_job(st.session_state['token'], job_id)
            
            if match_data:
                st.session_state[match_key] = match_data
                st.rerun()
    
    # ============ STEP 2: SHOW RESULTS ============
    if match_key in st.session_state:
        match_data = st.session_state[match_key]
        if match_data:
            # Refresh Status
            fresh_status = utils.fetch_application_status(st.session_state['token'], job_id)
            if fresh_status:
                match_data['application_status'] = fresh_status
                st.session_state[match_key] = match_data
            
            # Render results
            render_enhanced_results(match_data, context_key=f"job_{job_id}", job_id=job_id)
            
    st.markdown("</div>", unsafe_allow_html=True)


# ============================================================
# TAB 2: ANALYZE SAMPLE JD (Enhanced)  
# ============================================================

def render_sample_jd_tab():
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown(f"<h3>{mi('science','mi-blue')} Quick Analysis (Sample JD)</h3>", unsafe_allow_html=True)
    st.info("Paste any job description to check compatibility and get feedback. No application will be submitted.")
    
    sample_desc = st.text_area("Paste Job Description", height=200, key="sample_jd_text")
    
    if sample_desc.strip():
        # ============ STEP 1: AI SKILL ENHANCEMENT ============
        additional_skills = render_ai_skill_enhancement_panel(context_key="sample_jd")
        
        st.markdown("---")
    
    sample_key = "sample_match_data"
    enhanced_sample_key = "enhanced_sample_match_data"
    
    if st.button("Analyze Sample", key="analyze_sample_btn"):
        if not sample_desc.strip():
            st.warning("Please paste a description first.")
        else:
            with st.spinner("Analyzing against Sample JD..."):
                additional = st.session_state.get('ai_suggested_skills_sample_jd', [])
                manual_input = st.session_state.get('manual_skills_sample_jd', '')
                if manual_input:
                    manual_list = [s.strip().lower() for s in manual_input.split(",") if s.strip()]
                    additional = list(set(additional + manual_list))
                
                if additional:
                    sample_data = utils.enhanced_analyze_sample_job(
                        st.session_state['token'], sample_desc,
                        additional_skills=additional
                    )
                else:
                    sample_data = utils.analyze_sample_job(st.session_state['token'], sample_desc)
                
                if sample_data:
                    st.session_state[sample_key] = sample_data
                    if enhanced_sample_key in st.session_state:
                        del st.session_state[enhanced_sample_key]
                    # Clear stale missing skill confirmations
                    if "confirm_missing_missing_sample" in st.session_state:
                        del st.session_state["confirm_missing_missing_sample"]
                    st.rerun()
                else:
                    st.error("Analysis failed. Please try again.")
    
    # Show results
    active_sample_key = enhanced_sample_key if enhanced_sample_key in st.session_state else sample_key
    
    if active_sample_key in st.session_state:
        sample_data = st.session_state[active_sample_key]
        if sample_data:
            # Skill Extracted Check
            extracted = sample_data.get('extracted_skills', [])
            with st.expander("View Skills Extracted from Description"):
                st.write(", ".join(extracted) if extracted else "No textual skills found (relying on context match).")
            
            # Render enhanced results
            render_enhanced_results(sample_data, context_key="sample_jd")
            
            # ============ MISSING SKILLS CONFIRMATION ============
            missing_skills = sample_data.get('gap_analysis', {}).get('missing_skills', [])
            if missing_skills:
                confirmed_missing = render_missing_skills_confirmation(
                    missing_skills, context_key="missing_sample"
                )
                
                if confirmed_missing:
                    if st.button("Re-analyze with Enhanced AI", type="primary", key="reanalyze_sample"):
                        with st.spinner("Recalculating with confirmed skills..."):
                            all_additional = list(set(
                                st.session_state.get('ai_suggested_skills_sample_jd', []) +
                                [s.strip().lower() for s in st.session_state.get('manual_skills_sample_jd', '').split(",") if s.strip()]
                            ))
                            
                            enhanced_data = utils.enhanced_analyze_sample_job(
                                st.session_state['token'], 
                                st.session_state.get('sample_jd_text', sample_desc),
                                additional_skills=all_additional,
                                confirmed_missing_skills=confirmed_missing
                            )
                            if enhanced_data:
                                st.session_state[enhanced_sample_key] = enhanced_data
                                st.rerun()

    
    st.markdown("</div>", unsafe_allow_html=True)
