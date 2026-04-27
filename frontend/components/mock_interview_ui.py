import streamlit as st
from . import utils
import base64
import time
from datetime import datetime

# Shorthand for Material Icon span
def mi(name, cls=""):
    extra = f" {cls}" if cls else ""
    return f"<span class='mi{extra}'>{name}</span>"

def render_mock_interview_section():
    st.markdown("<div class='glass-card' style='text-align: center;'>", unsafe_allow_html=True)

    if 'interview_state' not in st.session_state:
        st.session_state['interview_state'] = 'setup'
        st.session_state['interview_history'] = []
        st.session_state['interview_start_time'] = None
        st.session_state['last_ai_audio'] = None

    state = st.session_state['interview_state']

    # ──────────────────────────────────────────────────────
    # SETUP PHASE
    # ──────────────────────────────────────────────────────
    if state == 'setup':
        st.markdown(f"""
        <div style='padding: 20px 0;'>
            <h2 style='font-size: 2rem; font-weight: 700; letter-spacing: -0.5px;'>
                {mi('record_voice_over','mi-blue mi-lg')} AI Technical Interview
            </h2>
            <p style='color: #a8b2d1; font-size: 1rem; margin-top: 8px;'>
                A resume-grounded, voice-driven interview session. No time limits. Respond naturally.
            </p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.write("")

            related_key = "related_skills_data_default"
            resume_skills = []
            if related_key in st.session_state:
                resume_skills = st.session_state[related_key].get('resume_skills', [])

            st.markdown(
                f"<label style='font-size:0.9rem; color:rgba(255,255,255,0.65);'>"
                f"{mi('tune','mi-muted mi-sm')} Focus Area (Optional)</label>",
                unsafe_allow_html=True
            )
            focus_skill_input = st.selectbox(
                "Focus Area",
                options=["General"] + (resume_skills if resume_skills else []),
                help="Select a skill from your resume to focus technical questions around it.",
                label_visibility="collapsed"
            )

            selected_focus = None if focus_skill_input == "General" else focus_skill_input

            if st.button("Begin Session", type="primary", use_container_width=True):
                with st.spinner("Initializing interview session..."):
                    res = utils.start_interview(st.session_state['token'], focus_skill=selected_focus)
                    if res:
                        st.session_state['interview_history'] = [{"role": "interviewer", "content": res['ai_text']}]
                        st.session_state['last_ai_audio'] = res['ai_audio_base64']
                        st.session_state['interview_state'] = 'active'
                        st.session_state['interview_start_time'] = datetime.now()
                        st.rerun()
                    else:
                        st.error("Connection failed. Verify API configuration.")

    # ──────────────────────────────────────────────────────
    # ACTIVE PHASE
    # ──────────────────────────────────────────────────────
    elif state == 'active':
        st.markdown(f"""
        <div style='padding: 10px 0 20px 0;'>
            <h3 style='font-size: 1.4rem; font-weight: 600; color: #00BFFF; letter-spacing: 0.3px;'>
                {mi('fiber_manual_record','mi-red mi-sm')} Session in Progress
            </h3>
        </div>
        """, unsafe_allow_html=True)

        last_msg = st.session_state['interview_history'][-1]
        interviewer_text = last_msg['content'] if last_msg['role'] == 'interviewer' else "Processing..."

        # Animated AI Orb
        st.markdown("""
        <div style='
            background: radial-gradient(circle, #001f3f, #000);
            padding: 30px;
            border-radius: 50%;
            width: 140px;
            height: 140px;
            margin: 0 auto 24px auto;
            border: 2px solid #00BFFF;
            box-shadow: 0 0 30px rgba(0,191,255,0.4);
            display: flex;
            align-items: center;
            justify-content: center;
        '>
            <span class="material-icons" style="
                font-size: 52px;
                color: #00BFFF;
                text-shadow: 0 0 12px rgba(0,191,255,0.8);
            ">smart_toy</span>
        </div>
        """, unsafe_allow_html=True)

        if last_msg['role'] == 'interviewer':
            st.markdown(
                f"<div style='font-size: 1.15rem; color: #00BFFF; font-family: monospace; "
                f"font-weight: 600; margin-bottom: 20px; line-height: 1.6;'>"
                f"&ldquo;{interviewer_text}&rdquo;</div>",
                unsafe_allow_html=True
            )

            # Auto-play audio — unique ID per turn prevents browser from reusing stale DOM element
            if st.session_state.get('last_ai_audio'):
                audio_base64 = st.session_state['last_ai_audio']
                # Use turn count + timestamp to guarantee a brand-new element every question
                audio_uid = f"ai_audio_{len(st.session_state['interview_history'])}_{int(time.time() * 1000)}"
                audio_html = f'''
                    <audio id="{audio_uid}" autoplay style="display:none; visibility:hidden; width:0; height:0;">
                        <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3">
                    </audio>
                    <script>
                        (function() {{
                            var player = document.getElementById("{audio_uid}");
                            if (player) {{
                                player.load();
                                player.play().catch(function(e) {{ console.log("Autoplay blocked:", e); }});
                            }}
                        }})();
                    </script>
                '''
                st.markdown(audio_html, unsafe_allow_html=True)
        else:
            st.markdown(
                f"<div style='font-size: 1rem; color: #a8b2d1; margin-bottom: 20px;'>"
                f"{mi('hourglass_top','mi-blue mi-sm')} Analyzing response...</div>",
                unsafe_allow_html=True
            )

        st.markdown("<hr style='border-color: rgba(255,255,255,0.08); margin: 24px 0;'>", unsafe_allow_html=True)

        turn_id = len(st.session_state['interview_history'])
        
        # CSS to hide ONLY the audio playback timeline, leaving the mic button fully functioning
        st.markdown("""
        <style>
        [data-testid="stAudioInput"] audio {
            display: none !important;
        }
        </style>
        """, unsafe_allow_html=True)

        st.markdown(
            f"<div style='text-align: center; color: #00BFFF; font-size: 1.1rem; font-weight: bold; margin-bottom: 5px;'>"
            f"🎤 You can answer now...</div>"
            f"<div style='text-align: center; color: rgba(255,255,255,0.5); font-size: 0.85rem; margin-bottom: 20px;'>"
            f"(Click the mic below, speak your answer, and click it again to submit)</div>",
            unsafe_allow_html=True
        )

        audio_value = st.audio_input(label="empty", key=f"rec_{turn_id}", label_visibility="collapsed")
        
        if audio_value:
            with st.spinner("Candidate stopped talking. Fetching and analyzing context..."):
                audio_bytes_data = audio_value.read()
                res = utils.process_interview_turn(
                    st.session_state['token'],
                    audio_bytes=audio_bytes_data,
                    history=st.session_state['interview_history']
                )

                if res:
                    user_text = res.get('user_text', '')
                    ai_text = res.get('ai_text', '')
                    ai_audio = res.get('ai_audio_base64')

                    # Session termination detection
                    if user_text and user_text.strip().lower() in ['over', 'its over', "it's over", 'end', 'stop interview']:
                        st.session_state['interview_history'].append({"role": "candidate", "content": user_text})
                        st.session_state['interview_state'] = 'review'
                        st.rerun()
                    elif user_text:
                        st.session_state['interview_history'].append({"role": "candidate", "content": user_text})
                        st.session_state['interview_history'].append({"role": "interviewer", "content": ai_text})
                        st.session_state['last_ai_audio'] = ai_audio
                        st.rerun()
                    else:
                        st.warning("No response detected. Please try again.")

        st.markdown("<hr style='border-color: rgba(255,255,255,0.08); margin: 24px 0;'>", unsafe_allow_html=True)
        col_end = st.columns([1, 4, 1])
        with col_end[1]:
            if st.button("Conclude Interview", type="primary", use_container_width=True):
                st.session_state['interview_state'] = 'review'
                st.rerun()

    # ──────────────────────────────────────────────────────
    # REVIEW / FINAL SUMMARY PHASE
    # ──────────────────────────────────────────────────────
    elif state == 'review':
        st.markdown(f"""
        <div style='padding: 10px 0 20px 0;'>
            <h3 style='font-size: 1.4rem; font-weight: 600; letter-spacing: 0.3px;'>
                {mi('assessment','mi-green mi-md')} Session Report
            </h3>
        </div>
        """, unsafe_allow_html=True)

        if 'interview_feedback' not in st.session_state:
            with st.spinner("Compiling performance report..."):
                feedback = utils.get_interview_feedback(
                    st.session_state['token'],
                    st.session_state['interview_history']
                )
                st.session_state['interview_feedback'] = feedback

        feedback_text = st.session_state.get('interview_feedback', '')

        st.markdown(
            f"<div style='text-align: left; line-height: 1.8; font-size: 0.98rem;'>{feedback_text}</div>",
            unsafe_allow_html=True
        )

        st.markdown("<hr style='border-color: rgba(255,255,255,0.08); margin: 24px 0;'>", unsafe_allow_html=True)

        col_r1, col_r2 = st.columns(2)
        with col_r1:
            if st.button("Start New Session", use_container_width=True):
                for key in ['interview_state', 'interview_history', 'interview_feedback', 'last_ai_audio', 'interview_start_time']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)
