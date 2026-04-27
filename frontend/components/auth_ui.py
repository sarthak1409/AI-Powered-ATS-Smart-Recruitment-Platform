import streamlit as st
from . import utils
import time

# Shorthand for Material Icon span
def mi(name, cls=""):
    extra = f" {cls}" if cls else ""
    return f"<span class='mi{extra}'>{name}</span>"

def render_auth():
    st.markdown(
        f"<h1 style='text-align:center; margin-top:50px; margin-bottom:30px; font-size:3rem;'>"
        f"{mi('psychology','mi-green mi-lg')} AI Resume Matcher</h1>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align:center; color:#a8b2d1; margin-bottom:50px; font-size:1.2rem;'>"
        "The next-generation recruitment platform powered by artificial intelligence.</p>",
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        tab1, tab2 = st.tabs(["Login", "Sign Up"])

        with tab1:
            st.markdown("<div class='glass-card' style='padding:40px; border-radius:20px;'>", unsafe_allow_html=True)
            if st.session_state.get('forgot_password_view', False):
                st.markdown(
                    f"<h2 style='text-align:center; margin-bottom:20px;'>{mi('lock_reset','mi-amber')} Reset Password</h2>",
                    unsafe_allow_html=True
                )
                if st.session_state.get('reset_step', 1) == 1:
                    st.markdown(
                        f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                        f"{mi('email','mi-muted mi-sm')} Registered Email Address</label>",
                        unsafe_allow_html=True
                    )
                    reset_email = st.text_input("Registered Email", key="reset_email_input", label_visibility="collapsed")
                    if st.button("Send Reset Code", width="stretch"):
                        if reset_email:
                            with st.spinner("Sending code..."):
                                success, msg = utils.forgot_password(reset_email)
                                if success:
                                    st.session_state['reset_email'] = reset_email
                                    st.session_state['reset_step'] = 2
                                    st.success(msg)
                                    st.rerun()
                                else:
                                    st.error(msg)
                        else:
                            st.warning("Please enter your email.")
                            
                    if st.button("Back to Login", width="stretch"):
                        st.session_state['forgot_password_view'] = False
                        st.session_state['reset_step'] = 1
                        st.rerun()
                        
                elif st.session_state.get('reset_step', 1) == 2:
                    st.markdown(
                        f"<p style='color:rgba(255,255,255,0.7);'>"
                        f"{mi('mark_email_read','mi-green mi-sm')} Reset code sent to <strong>{st.session_state.get('reset_email', '')}</strong></p>",
                        unsafe_allow_html=True
                    )
                    st.markdown(
                        f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                        f"{mi('pin','mi-muted mi-sm')} Reset Code</label>",
                        unsafe_allow_html=True
                    )
                    reset_code = st.text_input("Reset Code", key="reset_code_input", label_visibility="collapsed")
                    
                    st.markdown(
                        f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                        f"{mi('lock','mi-muted mi-sm')} New Password</label>",
                        unsafe_allow_html=True
                    )
                    new_pass = st.text_input("New Password", type="password", key="new_pass_input", label_visibility="collapsed")
                    
                    if st.button("Reset Password", width="stretch"):
                        if reset_code and new_pass:
                            with st.spinner("Resetting password..."):
                                success, msg = utils.reset_password(st.session_state['reset_email'], reset_code, new_pass)
                                if success:
                                    st.success("Password reset successfully. Please log in.")
                                    st.session_state['forgot_password_view'] = False
                                    st.session_state['reset_step'] = 1
                                    # Optional: sleep to allow user to see success msg, or just clear and let them login
                                    # We'll just reset view.
                                    time.sleep(1)
                                    st.rerun()
                                else:
                                    st.error(msg)
                        else:
                            st.warning("Please enter code and new password.")
                            
                    if st.button("Back", width="stretch"):
                        st.session_state['reset_step'] = 1
                        st.rerun()
            else:
                st.markdown(
                    f"<h2 style='text-align:center; margin-bottom:20px;'>{mi('waving_hand','mi-amber')} Welcome Back</h2>",
                    unsafe_allow_html=True
                )

                # Google Login
                st.markdown(f"""
                <a href="{utils.API_URL}/login/google?type=login" target="_self" style="text-decoration:none;">
                    <div style="width:100%; background:#fff; color:#333; border:1px solid #ddd;
                        padding:10px; border-radius:8px; margin-bottom:15px; display:flex;
                        align-items:center; justify-content:center; gap:10px; cursor:pointer;
                        font-family:sans-serif; font-weight:500;">
                        <img src="https://www.google.com/favicon.ico" width="18" />
                        Continue with Google
                    </div>
                </a>
                <div style="text-align:center; color:#666; margin-bottom:15px; font-size:0.9rem;">— OR —</div>
                """, unsafe_allow_html=True)

                st.markdown(
                    f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                    f"{mi('email','mi-muted mi-sm')} Email Address</label>",
                    unsafe_allow_html=True
                )
                email = st.text_input("Email Address", key="login_email", label_visibility="collapsed")

                st.markdown(
                    f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                    f"{mi('lock','mi-muted mi-sm')} Password</label>",
                    unsafe_allow_html=True
                )
                password = st.text_input("Password", type="password", key="login_pass", label_visibility="collapsed")

                st.markdown("<br>", unsafe_allow_html=True)

                if st.button("Login", width="stretch"):
                    with st.spinner("Authenticating..."):
                        data = utils.login_user(email, password)
                        if data and "access_token" in data:
                            st.success("Login successful.")
                            st.session_state['token'] = data['access_token']
                            st.session_state['role'] = data['role']
                            st.session_state['name'] = data['name']
                            st.rerun()
                        elif data and "error" in data:
                            st.error(data["error"])
                        else:
                            st.error("Invalid credentials or server error.")
                            
                st.markdown("<div style='text-align:center; margin-top:10px;'>", unsafe_allow_html=True)
                if st.button("Forgot Password?", key="forgot_pw_btn"):
                    st.session_state['forgot_password_view'] = True
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with tab2:
            st.markdown("<div class='glass-card' style='padding:40px; border-radius:20px;'>", unsafe_allow_html=True)
            st.markdown(
                f"<h2 style='text-align:center; margin-bottom:20px;'>{mi('person_add','mi-green')} Create Account</h2>",
                unsafe_allow_html=True
            )

            if st.session_state.get('reg_step', 1) == 1:
                st.markdown(f"""
                <a href="{utils.API_URL}/login/google?type=signup" target="_self" style="text-decoration:none;">
                    <div style="width:100%; background:#fff; color:#333; border:1px solid #ddd;
                         padding:10px; border-radius:8px; margin-bottom:15px; display:flex;
                         align-items:center; justify-content:center; gap:10px; cursor:pointer;
                         font-family:sans-serif; font-weight:500;">
                        <img src="https://www.google.com/favicon.ico" width="18" />
                        Sign up with Google
                    </div>
                </a>
                <div style="text-align:center; color:#666; margin-bottom:15px; font-size:0.9rem;">— OR —</div>
                """, unsafe_allow_html=True)

            if 'reg_step' not in st.session_state:
                st.session_state['reg_step'] = 1
            if 'reg_email' not in st.session_state:
                st.session_state['reg_email'] = ""

            if st.session_state['reg_step'] == 1:
                st.markdown(
                    f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                    f"{mi('email','mi-muted mi-sm')} Email Address</label>",
                    unsafe_allow_html=True
                )
                new_email = st.text_input("Email to verify", key="register_email", label_visibility="collapsed")
                if st.button("Send Verification Code", width="stretch"):
                    if new_email:
                        with st.spinner("Sending verification code..."):
                            if utils.send_otp(new_email):
                                st.session_state['reg_email'] = new_email
                                st.session_state['reg_step'] = 2
                                st.success("Verification code sent. Check your email.")
                                st.rerun()
                            else:
                                st.error("Failed to send code. Email may already be registered.")
                    else:
                        st.warning("Enter a valid email address.")

            elif st.session_state['reg_step'] == 2:
                st.markdown(
                    f"<p style='color:rgba(255,255,255,0.7);'>"
                    f"{mi('mark_email_read','mi-green mi-sm')} Code sent to <strong>{st.session_state['reg_email']}</strong></p>",
                    unsafe_allow_html=True
                )
                st.markdown(
                    f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                    f"{mi('pin','mi-muted mi-sm')} Verification Code</label>",
                    unsafe_allow_html=True
                )
                otp_code = st.text_input("Verification Code", key="otp_input", label_visibility="collapsed")

                if st.button("Verify Code", width="stretch"):
                    with st.spinner("Verifying..."):
                        if utils.verify_otp(st.session_state['reg_email'], otp_code):
                            st.session_state['reg_step'] = 3
                            st.success("Email verified.")
                            st.rerun()
                        else:
                            st.error("Invalid or expired code.")

                if st.button("Change Email"):
                    st.session_state['reg_step'] = 1
                    st.rerun()

            elif st.session_state['reg_step'] == 3:
                st.markdown(
                    f"<p style='color:#38ef7d;'>{mi('verified','mi-green')} Verified: {st.session_state['reg_email']}</p>",
                    unsafe_allow_html=True
                )

                is_google = st.session_state.get('is_google_reg', False)

                if not is_google:
                    st.markdown(
                        f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                        f"{mi('lock','mi-muted mi-sm')} Set Password</label>",
                        unsafe_allow_html=True
                    )
                    new_password = st.text_input("Set Password", type="password", key="register_pass", label_visibility="collapsed")

                st.markdown(
                    f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                    f"{mi('badge','mi-muted mi-sm')} Full Name</label>",
                    unsafe_allow_html=True
                )
                new_name = st.text_input("Full Name", key="register_name",
                                         value=st.session_state.get('register_name', ''),
                                         label_visibility="collapsed")

                st.markdown(
                    f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                    f"{mi('manage_accounts','mi-muted mi-sm')} Account Type</label>",
                    unsafe_allow_html=True
                )
                role = st.selectbox("Account Type", ["candidate", "recruiter", "admin"],
                                    key="register_role", label_visibility="collapsed")
                                    
                company_proof = ""
                if role == "recruiter":
                    st.markdown(
                        f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                        f"{mi('verified','mi-muted mi-sm')} Company Proof (Website URL or ID)</label>",
                        unsafe_allow_html=True
                    )
                    company_proof = st.text_input("Company Proof", key="register_proof", label_visibility="collapsed")
                    
                admin_secret = ""
                if role == "admin":
                    st.markdown(
                        f"<label style='font-size:0.85rem; color:rgba(255,255,255,0.6);'>"
                        f"{mi('key','mi-muted mi-sm')} Admin Secret Key</label>",
                        unsafe_allow_html=True
                    )
                    admin_secret = st.text_input("Admin Secret Key", type="password", key="register_admin_secret", label_visibility="collapsed")

                st.markdown("<br>", unsafe_allow_html=True)

                btn_text = "Complete Registration" if is_google else "Create Account"

                if st.button(btn_text, width="stretch"):
                    with st.spinner("Creating account..."):
                        if is_google:
                            res = utils.register_google_user(st.session_state['reg_email'], new_name, role, company_proof, admin_secret)
                        else:
                            res = utils.register_user(st.session_state['reg_email'], new_password, new_name, role, company_proof, admin_secret)

                        if res:
                            st.success("Account created. Proceed to the Login tab.")
                            st.session_state['reg_step'] = 1
                            st.session_state['reg_email'] = ""
                            st.session_state['is_google_reg'] = False
                        else:
                            st.error("Registration failed. Email may already be in use.")
            st.markdown("</div>", unsafe_allow_html=True)
