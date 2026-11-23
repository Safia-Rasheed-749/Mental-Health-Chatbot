import streamlit as st


def show_session_expired_ui() -> None:
    """Render a themed session-expiry notice and wait for login navigation."""
    
    # CSS to style the button like the app's primary buttons
    st.markdown(
        """
        <style>
            /* Target the specific button by its key container */
            .st-key-session_expired_btn button {
                background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
                color: #ffffff !important;
                border: none !important;
                border-radius: 10px !important;
                font-weight: 600 !important;
                font-size: 15px !important;
                padding: 12px 24px !important;
                box-shadow: 0 4px 14px rgba(99,102,241,0.30) !important;
                transition: all 0.2s ease !important;
            }
            .st-key-session_expired_btn button:hover {
                background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
                box-shadow: 0 6px 20px rgba(99,102,241,0.40) !important;
                transform: translateY(-1px) !important;
            }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="background: linear-gradient(white, white) padding-box,
                    linear-gradient(135deg, #6366f1, #a855f7) border-box;
                    border: 1px solid transparent; border-radius: 16px;
                    padding: 40px; text-align: center; max-width: 600px;
                    margin: 40px auto; box-shadow: 0 10px 25px rgba(99,102,241,0.1);">
            <div style="font-size: 40px; margin-bottom: 16px;">🔒</div>
            <h3 style="color: #1e293b; font-size: 24px; margin-bottom: 10px; font-weight: 700;">Session Expired</h3>
            <p style="color: #64748b; font-size: 15px; margin-bottom: 24px; line-height: 1.6;">
                For your security, your session has timed out. Please log in again to continue.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        # Use a container with a key to apply the custom CSS
        with st.container(key="session_expired_btn"):
            if st.button("Go to Login", use_container_width=True):
                st.session_state.pop("session_expired_notice", None)
                st.session_state["page"] = "auth"
                st.rerun()