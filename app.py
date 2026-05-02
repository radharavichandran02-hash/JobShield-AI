import streamlit as st
from datetime import datetime

import config
import utils
import ui_components as ui

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="JobShield AI - Premium Security",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== SESSION STATE INIT ====================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'history' not in st.session_state:
    st.session_state.history = utils.load_history()
if 'user_email' not in st.session_state:
    st.session_state.user_email = ""
if 'user_name' not in st.session_state:
    st.session_state.user_name = ""
if 'is_admin' not in st.session_state:
    st.session_state.is_admin = False
if 'page' not in st.session_state:
    st.session_state.page = "Home"
if 'email_sent_for_scan' not in st.session_state:
    st.session_state.email_sent_for_scan = False

# ==================== TRAIN MODEL ONCE ====================
@st.cache_resource
def get_model():
    return utils.train_model()

model, vectorizer, model_accuracy = get_model()

# ==================== APPLY CUSTOM CSS ====================
ui.apply_custom_css()

# ==================== MAIN ROUTER ====================
if st.session_state.logged_in:
    # Admin badge
    if st.session_state.is_admin:
        st.markdown('<div class="admin-badge">👑 ADMIN MODE</div>', unsafe_allow_html=True)

    # Sidebar for logged-in users
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding:1rem;">
            <h1 style="font-size:2rem;">🛡️</h1>
            <h3 style="color:#8b5cf6;">JobShield AI</h3>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(f"""
        <div class="sidebar-user-premium">
            <p style="color:white;">👤 {st.session_state.user_name}</p>
            <p style="color:rgba(255,255,255,0.9); font-size:0.8rem;">{st.session_state.user_email}</p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")

        # Dashboard navigation after login
        dash_options = ["📊 Dashboard", "🔍 Scanner", "📜 History", "📈 Analytics", "👤 Profile"]
        if st.session_state.is_admin:
            dash_options.append("👑 Admin")
        for option in dash_options:
            if st.button(option, key=f"nav_{option}", use_container_width=True):
                st.session_state.page = option
                st.rerun()

        st.markdown("---")

        # Quick Stats
        filtered_history = utils.get_filtered_history(st.session_state.history, st.session_state.is_admin, st.session_state.user_email)
        if st.session_state.is_admin:
            total_scans = len(st.session_state.history)
            admin_scans = len([h for h in st.session_state.history if h.get('user_email') == st.session_state.user_email])
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"""<div style="background:rgba(139,92,246,0.15); border-radius:15px; padding:1rem; text-align:center;"><p style="color:#8b5cf6; font-size:1.5rem;">{total_scans}</p><p style="color:#4a4a6a;">Total Scans</p></div>""", unsafe_allow_html=True)
            with col2:
                st.markdown(f"""<div style="background:rgba(139,92,246,0.15); border-radius:15px; padding:1rem; text-align:center;"><p style="color:#8b5cf6; font-size:1.5rem;">{admin_scans}</p><p style="color:#4a4a6a;">My Scans</p></div>""", unsafe_allow_html=True)
        else:
            user_scans = len(filtered_history)
            st.markdown(f"""<div style="background:rgba(139,92,246,0.15); border-radius:15px; padding:1rem; text-align:center;"><p style="color:#8b5cf6; font-size:1.5rem;">{user_scans}</p><p style="color:#4a4a6a;">My Scans</p></div>""", unsafe_allow_html=True)
        st.markdown("---")

        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.is_admin = False
            st.session_state.user_email = ""
            st.session_state.user_name = ""
            st.session_state.page = "Home"
            st.rerun()

    # Page routing after login
    if st.session_state.page == "📊 Dashboard":
        ui.show_dashboard_page(model, vectorizer)
    elif st.session_state.page == "🔍 Scanner":
        ui.show_scanner_page(model, vectorizer)
    elif st.session_state.page == "📜 History":
        ui.show_history_page()
    elif st.session_state.page == "📈 Analytics":
        ui.show_analytics_page()
    elif st.session_state.page == "👤 Profile":
        ui.show_profile_page()
    elif st.session_state.page == "👑 Admin":
        ui.show_admin_panel()
else:
    # Not logged in – show public pages
    # Sidebar for public pages
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding:1rem;">
            <h1 style="font-size:2rem;">🛡️</h1>
            <h3 style="color:#8b5cf6;">JobShield AI</h3>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")
        public_options = ["🏠 Home", "ℹ️ About", "🛠️ Services", "📞 Contact", "🔐 Login"]
        for option in public_options:
            if st.button(option, key=f"nav_{option}", use_container_width=True):
                st.session_state.page = option
                st.rerun()
        st.markdown("---")
        # Show some stats for visitors
        total_users = len(utils.load_users())
        total_scans = len(st.session_state.history)
        st.markdown(f"""
        <div style="background:rgba(139,92,246,0.15); border-radius:15px; padding:1rem; text-align:center;">
            <p style="color:#8b5cf6; font-size:1.2rem;">👥 {total_users}+ Users</p>
            <p style="color:#8b5cf6; font-size:1.2rem;">🔍 {total_scans}+ Scans</p>
        </div>
        """, unsafe_allow_html=True)

    # Public page routing
    if st.session_state.page == "🏠 Home":
        ui.show_home_page()
    elif st.session_state.page == "ℹ️ About":
        ui.show_about_page()
    elif st.session_state.page == "🛠️ Services":
        ui.show_services_page()
    elif st.session_state.page == "📞 Contact":
        ui.show_contact_page()
    elif st.session_state.page == "🔐 Login":
        ui.show_auth_page()
    else:
        ui.show_home_page()

# Footer
st.markdown("""
<div class="footer-premium">
    🛡️ JobShield AI v4.0 | ML + AI + 20+ Languages | Premium Security System
    <br><span style="font-size:0.7rem;">© 2026 JobShield AI - All Rights Reserved</span>
</div>
""", unsafe_allow_html=True)