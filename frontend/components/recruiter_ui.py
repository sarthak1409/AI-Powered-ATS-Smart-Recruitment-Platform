import streamlit as st
from . import utils

# Shorthand for Material Icon span
def mi(name, cls=""):
    extra = f" {cls}" if cls else ""
    return f"<span class='mi{extra}'>{name}</span>"

def render_recruiter_dashboard():
    name = st.session_state.get('name', 'Recruiter')
    st.markdown(f"<h1 style='text-align:center; color:white; margin-bottom:30px;'>{mi('waving_hand','mi-amber mi-lg')} Hello, {name}!</h1>", unsafe_allow_html=True)
    
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown(f"<h3>{mi('post_add','mi-green')} Post a New Job</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        title = st.text_input("Job Title", placeholder="e.g. Senior Python Developer")
    with col2:
        company = st.text_input("Company Name", placeholder="e.g. Tech Corp")
        
    # Auto-generate JD Option
    st.markdown(f"<h4>{mi('auto_awesome','mi-green')} AI Job Description Generator</h4>", unsafe_allow_html=True)
    st.caption("Enter Job Title and Company Name above, then specify details to auto-generate a description.")
    
    ai_col1, ai_col2, ai_col3 = st.columns([2, 2, 1])
    with ai_col1:
        skills = st.text_input("Key Skills (Optional)", placeholder="e.g. Python, AWS, React")
    with ai_col2:
        seniority = st.selectbox("Experience Level", ["Entry-Level", "Mid-Level", "Senior", "Lead / Manager"])
    with ai_col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Generate JD", use_container_width=True):
            if not title or not company:
                st.warning("Please enter a Title and Company Name first.")
            else:
                with st.spinner("Generating professional Job Description..."):
                    generated_jd = utils.generate_jd(st.session_state['token'], title, company, skills, seniority)
                    if generated_jd:
                        # Write directly to the widget's key state
                        st.session_state["jd_content_area"] = generated_jd
                        st.rerun()
                    else:
                        st.error("Failed to generate JD.")
                        
    st.markdown("---")
    
    # Single Text area for editing generated JD or manual pasting
    st.markdown(f"<h4>{mi('description','mi-blue')} Job Description Content</h4>", unsafe_allow_html=True)
    description = st.text_area("Paste or edit the full job description here", height=300, key="jd_content_area", label_visibility="collapsed")

    # Hiring Logic Options
    st.markdown(f"<h4>{mi('settings','mi-blue')} Hiring Configuration</h4>", unsafe_allow_html=True)
    col3, col4 = st.columns(2)
    with col3:
        hiring_type = st.radio("Hiring Mode", ["Minimal Hiring (Individual Review)", "Mass Hiring (Auto-Shortlist)"])
    
    cutoff_score = 0
    if "Mass Hiring" in hiring_type:
        with col4:
            cutoff_score = st.slider("Auto-Shortlist Threshold Score", min_value=0, max_value=100, value=75, help="Candidates scoring above this will be automatically marked as Shortlisted.")
            st.warning(f"Candidates matching above {cutoff_score}% will be instantly shortlisted.")
    else:
        with col4:
            st.info("Minimal Hiring: You will review every application manually.")
            
    openings = st.number_input("Number of Openings", min_value=1, max_value=100, value=1, step=1)
            
    if st.button("Post Job"):
        if title and company and description:
            with st.spinner("Posting Job..."):
                # Map readable string to backend value
                h_type_value = 'mass' if "Mass Hiring" in hiring_type else 'minimal'
                
                res = utils.post_job(st.session_state['token'], title, company, description, h_type_value, cutoff_score, openings)
                if res:
                    st.success("Job Posted Successfully!")
                else:
                    st.error("Failed to post job")
        else:
            st.warning("Please fill all fields")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown(f"<h3>{mi('list_alt','mi-blue')} Your Posted Jobs</h3>", unsafe_allow_html=True)
    jobs_posted = utils.fetch_jobs() # Fetch jobs specifically for this section
    if jobs_posted:
        for job in jobs_posted:
            st.markdown(f"**{job['title']}** - ID: {job['id']}")
            st.markdown(f"<div class='job-description-box'>{job['description'][:150]}...</div>", unsafe_allow_html=True)
            st.markdown("---")
    else:
        st.info("You haven't posted any jobs yet.")
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown(f"<h3>{mi('leaderboard','mi-green')} Active Listings and Candidate Rankings</h3>", unsafe_allow_html=True)
    jobs = utils.fetch_jobs()
    if jobs:
        # Create tabs for each job to view candidates
        job_titles = [f"{j['id']}: {j['title']}" for j in jobs]
        selected_job_str = st.selectbox("Select Role to View Candidates", job_titles)
        
        if selected_job_str:
            job_id = int(selected_job_str.split(":")[0])
            st.markdown(f"<h4>{mi('emoji_events','mi-amber')} Top Candidates (Bias-Free ID View)</h4>", unsafe_allow_html=True)
            
            if st.button("Refresh Rankings"):
                  with st.spinner("Analyzing all resumes against this JD..."):
                      matches = utils.fetch_job_matches(st.session_state['token'], job_id)
                      st.session_state[f'matches_{job_id}'] = matches
            
            matches = st.session_state.get(f'matches_{job_id}', [])
            
            if matches:
                for idx, candidate in enumerate(matches):
                   
                    # Interactive Score visualization
                    score = candidate['match_score']
                    status = candidate.get('status', 'pending')
                    
                    # Status Indicator
                    # Status Indicator
                    if status == "shortlisted":
                        status_icon = "check_circle"
                        status_icon_color = "#4CAF50"
                        status_text = "Shortlisted"
                    elif status == "rejected":
                        status_icon = "cancel"
                        status_icon_color = "#F44336"
                        status_text = "Rejected"
                    else:
                        status_icon = "schedule"
                        status_icon_color = "#FFC107"
                        status_text = "Pending"
                    
                    with st.expander(f"#{idx+1} {candidate['candidate_name']} — {score}% Match ({status_text})"):
                        st.markdown(
                            f"<span class='material-icons' style='color:{status_icon_color}; vertical-align:middle; font-size:1rem;'>{status_icon}</span> "
                            f"<strong>{candidate['candidate_name']}</strong>",
                            unsafe_allow_html=True
                        )
                        st.markdown(f"**Email:** {candidate['email']}")
                        st.markdown(f"**Top Skills:** {', '.join(candidate['skills'][:5])}")
                        st.progress(score / 100)
                        
                        st.markdown(f"<h4>{mi('article','mi-muted mi-sm')} Resume / Profile Summary</h4>", unsafe_allow_html=True)
                        st.text_area("Profile Extract", candidate.get('summary', 'No content avaliable'), height=100, disabled=True, key=f"summary_{candidate['resume_id']}")
                        
                        # Shortlist Actions
                        col1, col2 = st.columns(2)
                        with col1:
                            # Disable if already shortlisted
                            if status != "shortlisted":
                                if st.button("Shortlist", key=f"short_{candidate['resume_id']}"):
                                    if utils.update_candidate_status_for_job(st.session_state['token'], job_id, candidate['resume_id'], 'shortlisted'):
                                        st.success("Candidate Shortlisted!")
                                        # Clear cache for this job to force refresh next time
                                        st.session_state[f'matches_{job_id}'] = utils.fetch_job_matches(st.session_state['token'], job_id)
                                        st.rerun() 
                            else:
                                st.success("Already Shortlisted")
                                
                        with col2:
                            # Disable if already rejected
                            if status != "rejected":
                                if st.button("Reject", key=f"reject_{candidate['resume_id']}"):
                                    if utils.update_candidate_status_for_job(st.session_state['token'], job_id, candidate['resume_id'], 'rejected'):
                                        st.warning("Candidate Rejected")
                                        st.session_state[f'matches_{job_id}'] = utils.fetch_job_matches(st.session_state['token'], job_id)
                                        st.rerun()
                            else:
                                st.error("Already Rejected")
                
                # Filter Shortlisted for Export
                shortlisted_candidates = [c for c in matches if c.get('status') == 'shortlisted']
                
                st.markdown("---")
                if shortlisted_candidates:
                    csv_data = "Name,Email,Score,Status,Skills\n"
                    for c in shortlisted_candidates:
                        skills_str = "|".join(c['skills']).replace(",", ";")
                        csv_data += f"{c['candidate_name']},{c['email']},{c['match_score']},{c['status']},{skills_str}\n"
                    
                    st.download_button(
                        label=f"Download Shortlisted Candidates CSV ({len(shortlisted_candidates)})",
                        data=csv_data,
                        file_name=f"shortlisted_job_{job_id}.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("No candidates shortlisted yet for export.")
            else:
                st.info("Click Refresh to see candidates.")
            
    else:
        st.markdown("No active jobs.")
    st.markdown("</div>", unsafe_allow_html=True)
