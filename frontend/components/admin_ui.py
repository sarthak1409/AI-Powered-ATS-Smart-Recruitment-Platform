import streamlit as st
import pandas as pd
from . import utils

# Shorthand for Material Icon span
def mi(name, cls=""):
    extra = f" {cls}" if cls else ""
    return f"<span class='mi{extra}'>{name}</span>"

def render_admin_dashboard():
    st.markdown(
        f"<h2 style='text-align:center; margin-top:20px; margin-bottom:30px; font-size:2.5rem;'>"
        f"{mi('admin_panel_settings','mi-red')} Admin Dashboard</h2>",
        unsafe_allow_html=True
    )

    st.markdown("<div class='glass-card' style='padding:25px;'>", unsafe_allow_html=True)
    st.markdown("<h3>Recruiter Verification</h3>", unsafe_allow_html=True)
    
    recruiters = utils.fetch_admin_recruiters()
    
    if not recruiters:
        st.info("No recruiters found in the system.")
    else:
        for r in recruiters:
            col1, col2, col3 = st.columns([3, 2, 2])
            with col1:
                proof = r.get('company_proof', 'None provided')
                st.markdown(f"**Name:** {r['name']} <br> **Email:** {r['email']} <br> **Proof:** {proof}", unsafe_allow_html=True)
            with col2:
                status = r.get('company_status', 'verified')
                color = "green" if status == "verified" else "red" if status == "banned" else "orange"
                st.markdown(f"**Status:** <span style='color:{color}; font-weight:bold;'>{status.upper()}</span>", unsafe_allow_html=True)
            with col3:
                if status != "verified":
                    if st.button("Verify", key=f"verify_{r['id']}", use_container_width=True):
                        if utils.verify_recruiter(r['id']):
                            st.success(f"Verified {r['name']}")
                            st.rerun()
                if status != "banned":
                    if st.button("Ban", key=f"ban_{r['id']}", type="primary", use_container_width=True):
                        if utils.ban_recruiter(r['id']):
                            st.error(f"Banned {r['name']}")
                            st.rerun()
            st.markdown("---")
            
    st.markdown("</div>", unsafe_allow_html=True)
