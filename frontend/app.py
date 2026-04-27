import streamlit as st
import os

try:
    st.set_page_config(page_title="AI Resume Matcher", layout="wide", page_icon="A")
except:
    pass

from components import auth_ui, candidate_ui, recruiter_ui, admin_ui
from components.utils import API_URL

# Shorthand for Material Icon span
def mi(name, cls=""):
    extra = f" {cls}" if cls else ""
    return f"<span class='mi{extra}'>{name}</span>"

# Load Custom CSS
def load_css(file_path):
    with open(file_path, encoding='utf-8') as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

css_path = os.path.join(os.path.dirname(__file__), 'styles', 'custom.css')
load_css(css_path)

# Handle Google OAuth Callbacks
if "token" in st.query_params:
    st.session_state['token'] = st.query_params['token']
    st.session_state['role'] = st.query_params['role']
    st.session_state['name'] = st.query_params['name']
    st.query_params.clear()
    st.rerun()

# Handle Errors
if "error" in st.query_params:
    err = st.query_params['error']
    if err == "AccountNotFound":
        st.error("Account not found. Please sign up first.")
    elif err == "AuthFailed":
        st.error("Authentication failed. Please try again.")
    elif err == "AccountPending":
        st.error("Your account is under verification. It will take max 24 hours to verify.")
    elif err == "AccountBanned":
        st.error("Your account has been banned. Please contact support.")
    st.query_params.clear()

if "google_email" in st.query_params:
    st.session_state['reg_email'] = st.query_params['google_email']
    if 'google_name' in st.query_params:
        st.session_state['register_name'] = st.query_params['google_name']
    st.session_state['reg_step'] = 3
    st.session_state['is_google_reg'] = True
    st.toast("Google verified. Complete your profile in the Sign Up tab.")
    st.query_params.clear()

# Initialize Session State
if 'token' not in st.session_state:
    st.session_state['token'] = None
if 'role' not in st.session_state:
    st.session_state['role'] = None
if 'name' not in st.session_state:
    st.session_state['name'] = "User"

# Routing Logic
def main():
    with st.sidebar:
        if not st.session_state['token']:
            st.markdown(
                f"<h2 style='margin-bottom:4px;'>{mi('psychology','mi-green mi-md')} Next-Gen Recruitment</h2>",
                unsafe_allow_html=True
            )
            st.info("An AI-driven platform that bridges talent and opportunity through precision engineering.")

            st.markdown(
                f"<h3 style='margin-top:20px;'>{mi('dashboard','mi-blue')} Platform Capabilities</h3>",
                unsafe_allow_html=True
            )
            st.markdown(
                f"""
                <ul style='list-style:none; padding-left:0; line-height:2;'>
                  <li>{mi('document_scanner','mi-green')} <strong>NLP-Powered Parsing</strong>: Deep understanding of resume content.</li>
                  <li>{mi('auto_awesome','mi-green')} <strong>AI Skill Enhancement</strong>: Context-aware detection of unlisted skills.</li>
                  <li>{mi('balance','mi-green')} <strong>Bias-Free Matching</strong>: Pure skill-based algorithms.</li>
                  <li>{mi('analytics','mi-green')} <strong>Skill Gap Analysis</strong>: Precise identification of missing competencies.</li>
                  <li>{mi('workspace_premium','mi-green')} <strong>Bonus Scoring</strong>: Certifications, achievements, and experience weighted.</li>
                  <li>{mi('map','mi-green')} <strong>Smart Roadmaps</strong>: Personalized learning paths for skill gaps.</li>
                </ul>
                """,
                unsafe_allow_html=True
            )
            st.markdown("---")
            st.caption("2025 AI Resume Matcher. Built for excellence.")

        elif st.session_state['role'] == 'candidate':
            st.markdown(
                f"<h2>{mi('person','mi-blue mi-md')} {st.session_state.get('name', 'Candidate')}</h2>",
                unsafe_allow_html=True
            )
            st.markdown(
                f"<h3>{mi('build','mi-green')} Career Toolkit</h3>",
                unsafe_allow_html=True
            )
            st.success("Target: 75%+ match score.")

            st.markdown(
                f"<h4 style='margin-top:14px;'>{mi('lightbulb','mi-amber')} Recommended Actions</h4>",
                unsafe_allow_html=True
            )
            st.markdown(
                f"""
                <ol style='padding-left:18px; line-height:2;'>
                  <li>{mi('edit','mi-muted')} <strong>Tailor your resume</strong> using keywords from the job description.</li>
                  <li>{mi('auto_awesome','mi-muted')} <strong>Use AI Enhancement</strong> to surface related skills for better scores.</li>
                  <li>{mi('check_circle','mi-muted')} <strong>Confirm missing skills</strong> you already know for accurate matching.</li>
                  <li>{mi('school','mi-muted')} <strong>Follow your Roadmap</strong> to learn critical missing skills.</li>
                  <li>{mi('compare_arrows','mi-muted')} <strong>Check Alternative Roles</strong> for unexpected high-match positions.</li>
                </ol>
                """,
                unsafe_allow_html=True
            )
            st.markdown("---")
            if st.button("Logout", width="stretch"):
                st.session_state['token'] = None
                st.session_state['role'] = None
                st.session_state['name'] = None
                st.rerun()

        elif st.session_state['role'] == 'recruiter':
            st.markdown(
                f"<h2>{mi('business','mi-blue mi-md')} {st.session_state.get('name', 'Recruiter')}</h2>",
                unsafe_allow_html=True
            )
            st.markdown(
                f"<h3>{mi('hub','mi-green')} Recruitment Hub</h3>",
                unsafe_allow_html=True
            )
            st.info("Streamline your hiring pipeline.")

            st.markdown(
                f"<h4 style='margin-top:14px;'>{mi('bolt','mi-amber')} Quick Actions</h4>",
                unsafe_allow_html=True
            )
            st.markdown(
                f"""
                <ul style='list-style:none; padding-left:0; line-height:2;'>
                  <li>{mi('post_add','mi-muted')} <strong>Post clear job descriptions</strong> for better AI match accuracy.</li>
                  <li>{mi('leaderboard','mi-muted')} <strong>Review rankings</strong> to identify top talent instantly.</li>
                  <li>{mi('how_to_reg','mi-muted')} <strong>Shortlist or reject</strong> candidates directly from the dashboard.</li>
                  <li>{mi('download','mi-muted')} <strong>Export CSV</strong> to download your final shortlist.</li>
                </ul>
                """,
                unsafe_allow_html=True
            )
            st.markdown("---")
            if st.button("Logout", width="stretch"):
                st.session_state['token'] = None
                st.session_state['role'] = None
                st.session_state['name'] = None
                st.rerun()

        elif st.session_state['role'] == 'admin':
            st.markdown(
                f"<h2>{mi('shield','mi-blue mi-md')} {st.session_state.get('name', 'Admin')}</h2>",
                unsafe_allow_html=True
            )
            st.markdown("---")
            if st.button("Logout", width="stretch"):
                st.session_state['token'] = None
                st.session_state['role'] = None
                st.session_state['name'] = None
                st.rerun()

    # Main Content Area
    if not st.session_state['token']:
        auth_ui.render_auth()
    else:
        if st.session_state['role'] == 'candidate':
            candidate_ui.render_candidate_dashboard()
        elif st.session_state['role'] == 'recruiter':
            recruiter_ui.render_recruiter_dashboard()
        elif st.session_state['role'] == 'admin':
            admin_ui.render_admin_dashboard()
        else:
            st.error("Unknown role. Please log in again.")

if __name__ == "__main__":
    main()
