import streamlit as st
from . import utils

def render_cover_letter_section():
    st.markdown("<h2 style='text-align: center; color: white;'>📝 Smart Cover Letter Generator</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #ddd;'>Generate a professionally formatted cover letter in seconds.</p>", unsafe_allow_html=True)
    
    # Initialize session state for this component
    if 'cover_letter_content' not in st.session_state:
        st.session_state['cover_letter_content'] = ""

    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("### 📌 Job & Contact Details")
        company_name = st.text_input("Company Name", placeholder="e.g. Google")
        job_title = st.text_input("Job Title", placeholder="e.g. Senior Software Engineer")
        hiring_manager = st.text_input("Hiring Manager Name (Optional)", placeholder="e.g. John Doe")
        
        with st.expander("Additional Contact Info"):
            phone = st.text_input("Your Phone Number", placeholder="+1 234 567 890")
            city = st.text_input("Your Location (City, Country)", placeholder="New York, USA")
        
        job_desc = st.text_area("Job Description", height=150, placeholder="Paste the JD here...")
        
        template_style = st.selectbox("Choose Template Style", ["Standard", "Creative"])
        st.caption("Standard: Traditional Corporate | Creative: Modern Professional")
        
        generate_btn = st.button("✨ Generate Draft", type="primary")
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("### 👁️ Preview Body (Editable)")
        st.caption("Note: Header, Date, Addresses, and Signature are added automatically in the DOCX.")
        
        if generate_btn:
            if not company_name or not job_title or not job_desc:
                st.warning("Please fill in Company, Job Title, and Description.")
            else:
                with st.spinner("Crafting your professional cover letter..."):
                    content = utils.generate_cover_letter_preview(
                        st.session_state['token'],
                        company_name,
                        job_title,
                        job_desc,
                        template_style,
                        hiring_manager,
                        phone,
                        city
                    )
                    if content:
                        st.session_state['cover_letter_content'] = content
                        # Clear previous file data if new content generated
                        if 'cl_docx_data' in st.session_state:
                            del st.session_state['cl_docx_data']
                        st.success("Draft Generated!")
                        st.rerun()
                    else:
                        st.error("Failed to generate. Ensure you have a resume uploaded.")

        # Editable Text Area
        new_content = st.text_area(
            "Body Paragraphs", 
            value=st.session_state['cover_letter_content'], 
            height=400
        )
        
        # Sync changes from text area back to session state
        if new_content != st.session_state['cover_letter_content']:
            st.session_state['cover_letter_content'] = new_content
            # If content changed, invalidate the old docx download
            if 'cl_docx_data' in st.session_state:
                del st.session_state['cl_docx_data']
            
        if st.session_state['cover_letter_content']:
            st.markdown("---")
            if st.button("🔄 Prepare DOCX for Download"):
                 with st.spinner("Applying strict formatting & borders..."):
                     current_style = template_style 
                     data = utils.download_cover_letter_docx(
                         st.session_state['token'], 
                         st.session_state['cover_letter_content'], # Body text
                         company_name,
                         job_title,
                         current_style,
                         hiring_manager,
                         phone,
                         city
                     )
                     if data:
                         st.session_state['cl_docx_data'] = data
                         st.rerun()
            
            if 'cl_docx_data' in st.session_state:
                 st.download_button(
                     label="📥 Download Professional DOCX",
                     data=st.session_state['cl_docx_data'],
                     file_name=f"Cover_Letter_{company_name or 'Draft'}.docx",
                     mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                     type="primary"
                 )
        
        st.markdown("</div>", unsafe_allow_html=True)
