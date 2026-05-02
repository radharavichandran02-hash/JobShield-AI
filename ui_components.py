import streamlit as st
import pandas as pd
import base64
import urllib.parse
import io
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px

import utils
import config

# ==================== PREMIUM CSS ====================
def apply_custom_css():
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
        @import url('https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css');
        
        * { font-family: 'Inter', sans-serif !important; }
        
        /* Light Purple Background */
        .stApp {
            background: linear-gradient(145deg, #f3e8ff, #e9d9ff, #f3e8ff);
            background-size: 400% 400%;
            animation: gradient 15s ease infinite;
            min-height: 100vh;
        }
        
        @keyframes gradient {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        p, span, label, div, h1, h2, h3, h4, h5, li {
            color: #1e1e3f !important;
        }
        
        /* Light Purple Sidebar */
        section[data-testid="stSidebar"] {
            background: rgba(139, 92, 246, 0.15) !important;
            backdrop-filter: blur(10px);
            border-right: 1px solid rgba(139, 92, 246, 0.3) !important;
        }
        
        section[data-testid="stSidebar"] * {
            color: #1e1e3f !important;
        }
        
        .sidebar-user-premium {
            background: linear-gradient(135deg, #8b5cf6, #a855f7);
            border-radius: 15px;
            padding: 1rem;
            margin: 1rem 0;
            animation: slideInRight 0.5s ease;
        }
        
        .sidebar-user-premium p {
            color: white !important;
        }
        
        .hero-premium {
            text-align: center;
            padding: 2rem 0;
            animation: fadeInDown 1s ease;
        }
        
        .hero-title-premium {
            font-size: 4rem;
            font-weight: 800;
            background: linear-gradient(90deg, #6b21a5, #9333ea, #c084fc);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            background-size: 300% 300%;
            animation: gradientShift 5s ease infinite;
            margin-bottom: 0.5rem;
        }
        
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        .hero-sub-premium {
            color: #6b21a5 !important;
            font-size: 1.2rem;
            animation: fadeInUp 1s ease 0.3s both;
        }
        
        /* No glass card wrapper - removed */
        
        .fake-banner-premium {
            background: linear-gradient(135deg, #ff416c, #ff4b2b);
            border-radius: 24px;
            padding: 2.5rem;
            text-align: center;
            animation: pulse 2s infinite, slideIn 0.5s ease !important;
            box-shadow: 0 0 50px rgba(255, 65, 108, 0.5);
            margin: 1rem 0;
        }
        
        .genuine-banner-premium {
            background: linear-gradient(135deg, #11998e, #38ef7d);
            border-radius: 24px;
            padding: 2.5rem;
            text-align: center;
            animation: slideIn 0.5s ease !important;
            box-shadow: 0 0 50px rgba(56, 239, 125, 0.4);
            margin: 1rem 0;
        }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.02); }
            100% { transform: scale(1); }
        }
        
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(30px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .fake-banner-premium h2,
        .fake-banner-premium p,
        .genuine-banner-premium h2,
        .genuine-banner-premium p {
            color: white !important;
        }
        
        .stats-card-premium {
            background: linear-gradient(135deg, #8b5cf6, #a78bfa);
            border-radius: 20px;
            padding: 1.5rem;
            text-align: center;
            animation: float 3s ease infinite;
            box-shadow: 0 10px 30px rgba(139, 92, 246, 0.4);
        }
        
        @keyframes float {
            0% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
            100% { transform: translateY(0px); }
        }
        
        .stats-card-premium h3,
        .stats-card-premium p {
            color: white !important;
        }
        
        .risk-badge-premium {
            display: inline-block;
            background: rgba(239, 68, 68, 0.2);
            backdrop-filter: blur(5px);
            border: 1px solid rgba(239, 68, 68, 0.5);
            color: #fca5a5 !important;
            border-radius: 30px;
            padding: 0.4rem 1.2rem;
            margin: 0.3rem;
            font-size: 0.85rem;
            font-weight: 500;
            animation: badgePop 0.3s ease;
        }
        
        @keyframes badgePop {
            0% { transform: scale(0); }
            80% { transform: scale(1.1); }
            100% { transform: scale(1); }
        }
        
        .stButton > button {
            background: linear-gradient(90deg, #8b5cf6, #a855f7) !important;
            color: white !important;
            border: none !important;
            border-radius: 50px !important;
            padding: 0.75rem 2rem !important;
            font-weight: 700 !important;
            font-size: 1rem !important;
            width: 100% !important;
            box-shadow: 0 4px 15px rgba(139, 92, 246, 0.4) !important;
            transition: all 0.3s ease !important;
            position: relative;
            overflow: hidden;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 25px rgba(139, 92, 246, 0.6) !important;
        }
        
        .stButton > button::after {
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            width: 0;
            height: 0;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.3);
            transform: translate(-50%, -50%);
            transition: width 0.6s, height 0.6s;
        }
        
        .stButton > button:hover::after {
            width: 300px;
            height: 300px;
        }
        
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {
            background: rgba(255, 255, 255, 0.9) !important;
            border: 2px solid rgba(139, 92, 246, 0.4) !important;
            border-radius: 15px !important;
            color: #1a1a2e !important;
            font-size: 1rem !important;
            padding: 0.75rem !important;
            transition: all 0.3s ease !important;
        }
        
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus {
            border-color: #8b5cf6 !important;
            box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.3) !important;
            transform: scale(1.02);
        }
        
        .email-alert-premium {
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(168, 85, 247, 0.2));
            border-left: 5px solid #8b5cf6;
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 1rem;
            margin: 1rem 0;
            animation: slideInLeft 0.5s ease;
        }
        
        @keyframes slideInLeft {
            from { opacity: 0; transform: translateX(-30px); }
            to { opacity: 1; transform: translateX(0); }
        }
        
        .site-card {
            background: rgba(255, 255, 255, 0.15);
            backdrop-filter: blur(5px);
            border: 1px solid rgba(139, 92, 246, 0.3);
            border-radius: 20px;
            padding: 1.5rem;
            text-align: center;
            transition: all 0.3s ease;
            animation: fadeInScale 0.5s ease, float 3s ease infinite !important;
        }
        
        .site-card:hover {
            transform: scale(1.05) rotateY(5deg);
            border-color: #8b5cf6;
            box-shadow: 0 10px 30px rgba(139, 92, 246, 0.3);
        }
        
        @keyframes fadeInScale {
            from { opacity: 0; transform: scale(0.9); }
            to { opacity: 1; transform: scale(1); }
        }
        
        .site-card a {
            color: #8b5cf6 !important;
            text-decoration: none;
            font-weight: 600;
            display: block;
            margin-top: 0.5rem;
        }
        
        .stProgress > div > div {
            background: linear-gradient(90deg, #8b5cf6, #a855f7) !important;
            border-radius: 10px !important;
            transition: width 1s ease !important;
        }
        
        .stTabs [data-baseweb="tab-list"] {
            background: rgba(255, 255, 255, 0.2);
            backdrop-filter: blur(5px);
            border-radius: 50px;
            padding: 0.3rem;
            gap: 0.5rem;
            border: 1px solid rgba(139, 92, 246, 0.3);
        }
        
        .stTabs [data-baseweb="tab"] {
            color: #1e1e3f !important;
            font-weight: 600;
            border-radius: 50px;
            padding: 0.5rem 1.5rem;
            transition: all 0.3s ease;
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(90deg, #8b5cf6, #a855f7) !important;
            color: white !important;
            transform: scale(1.05);
        }
        
        hr {
            border: none;
            height: 2px;
            background: linear-gradient(90deg, transparent, #8b5cf6, #a855f7, transparent);
            margin: 2rem 0;
        }
        
        .footer-premium {
            text-align: center;
            color: #6b21a5 !important;
            padding: 2rem;
            font-size: 0.85rem;
            position: relative;
            overflow: hidden;
        }
        
        .footer-premium::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 1px;
            background: linear-gradient(90deg, transparent, #8b5cf6, #a855f7, transparent);
            animation: slide 3s infinite;
        }
        
        @keyframes slide {
            0% { left: -100%; }
            100% { left: 100%; }
        }
        
        .admin-badge {
            position: fixed;
            top: 10px;
            right: 10px;
            background: linear-gradient(135deg, #ff416c, #ff4b2b);
            color: white;
            padding: 0.3rem 1rem;
            border-radius: 50px;
            font-size: 0.7rem;
            font-weight: 600;
            z-index: 999;
            animation: bounce 2s infinite;
        }
        
        @keyframes bounce {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-5px); }
        }
        
        .share-button {
            background: linear-gradient(135deg, #8b5cf6, #a855f7);
            color: white !important;
            border: none;
            border-radius: 40px;
            padding: 0.6rem 1.2rem;
            font-size: 0.9rem;
            font-weight: 600;
            text-decoration: none;
            display: inline-block;
            margin: 0.2rem;
            transition: all 0.3s ease;
            animation: float 3s ease-in-out infinite;
            box-shadow: 0 4px 10px rgba(139, 92, 246, 0.3);
            text-align: center;
        }
        
        .share-button:hover {
            transform: scale(1.05);
            box-shadow: 0 8px 20px rgba(139, 92, 246, 0.4);
        }
        
        div[data-testid="stFileUploader"] {
            background: #f3e8ff !important;
            border: 2px dashed #8b5cf6 !important;
            border-radius: 16px !important;
            padding: 2rem !important;
        }
        
        div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {
            background: #f3e8ff !important;
        }
        
        div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] div {
            color: #4a1d6d !important;
        }
    </style>
    """, unsafe_allow_html=True)


# ==================== NEW PUBLIC PAGES ====================

def show_home_page():
    st.markdown("""
    <div class="hero-premium">
        <h1 class="hero-title-premium">🛡️ JobShield AI</h1>
        <p class="hero-sub-premium">AI-Powered Fake Job Detection System</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        ### 🔍 Smart Detection
        Analyze job postings in 20+ languages using Machine Learning.
        
        ### 📧 Email Alerts
        Get detailed HTML reports for every scan.
        """)
    with col2:
        st.markdown("""
        ### 🖼️ OCR Support
        Extract text from job screenshots and images.
        
        ### 📊 Analytics Dashboard
        Track your scan history and activity.
        """)
    
    st.markdown("---")
    st.markdown("### 🚀 Get Started")
    if st.button("Login / Register", use_container_width=True):
        st.session_state.page = "🔐 Login"
        st.rerun()


def show_about_page():
    st.markdown("## ℹ️ About JobShield AI")
    st.markdown("""
    **Problem:** Online job scams are increasing rapidly. Fraudsters cheat job seekers using fake portals and urgent hiring tricks.

    **Solution:** JobShield AI uses Machine Learning to automatically detect fake job postings.

    **How it works:**
    - Enter job description, URL, or upload screenshot
    - System detects language (20+ supported) and translates to English
    - ML model (Logistic Regression + TF-IDF) calculates fraud probability
    - Result displayed with risk indicators and recommendations
    - Email report sent to user
    """)


def show_services_page():
    st.markdown("## 🛠️ Our Services")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        ### 🔍 Fake Job Detection
        AI-powered classification of job postings as FAKE or REAL.

        ### 🌐 Multi-Language Support
        Detects and translates 20+ languages including Hindi, Tamil, Bengali.

        ### 📧 Email Reports
        Detailed HTML reports sent to your inbox after each scan.
        """)
    with col2:
        st.markdown("""
        ### 🖼️ OCR Extraction
        Extract text from job screenshots and images.

        ### 📊 Analytics Dashboard
        Track your scans, view charts, and monitor activity.

        ### 👑 Admin Panel
        Manage users and view all scan history.
        """)


def show_contact_page():
    st.markdown("## 📞 Contact Us")
    
    with st.form("contact_form"):
        name = st.text_input("Your Name")
        email = st.text_input("Your Email")
        message = st.text_area("Message")
        submitted = st.form_submit_button("Send Message")
        
        if submitted:
            if name and email and message:
                # Send email to admin
                success = utils.send_contact_email(name, email, message)
                if success:
                    st.success("✅ Message sent successfully! Admin will get back to you soon.")
                else:
                    st.error("❌ Failed to send message. Please try again later.")
            else:
                st.warning("⚠️ Please fill all fields!")
    
    st.markdown("---")
    st.markdown("### 📧 Admin Email")
    st.markdown(config.ADMIN_EMAIL)
    


# ==================== DASHBOARD PAGE (after login) ====================

def show_dashboard_page(model, vectorizer):
    st.markdown("""
    <div class="hero-premium">
        <h1 class="hero-title-premium">📊 Dashboard</h1>
        <p class="hero-sub-premium">Welcome back! Here's your activity summary.</p>
    </div>
    """, unsafe_allow_html=True)
    
    filtered_history = utils.get_filtered_history(st.session_state.history, st.session_state.is_admin, st.session_state.user_email)
    total = len(filtered_history)
    fake = sum(1 for h in filtered_history if h['result'] == 'FAKE')
    real = total - fake
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""<div class="stats-card-premium"><h3>📊 Total Scans</h3><h2>{total}</h2></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="stats-card-premium" style="background:linear-gradient(135deg,#ff416c,#ff4b2b);"><h3>⚠️ Fake Jobs</h3><h2>{fake}</h2></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="stats-card-premium" style="background:linear-gradient(135deg,#11998e,#38ef7d);"><h3>✅ Safe Jobs</h3><h2>{real}</h2></div>""", unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### 🔍 Quick Scan")
    if st.button("Go to Scanner", use_container_width=True):
        st.session_state.page = "🔍 Scanner"
        st.rerun()
    
    if filtered_history:
        st.markdown("### 📜 Recent Scans")
        recent = filtered_history[-3:]
        for scan in reversed(recent):
            icon = "🚨 FAKE" if scan['result'] == "FAKE" else "✅ REAL"
            st.markdown(f"- {icon} | {scan['timestamp'][:16]} | {scan['job_text'][:60]}...")


# ==================== ORIGINAL PAGE FUNCTIONS ====================

def show_auth_page():
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.markdown("""
        <div class="hero-premium">
            <h1 class="hero-title-premium">🛡️ JobShield AI</h1>
            <p class="hero-sub-premium">Premium Fake Job Detection System</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔐 LOGIN", "📝 REGISTER"])
        
        with tab1:
            st.markdown("### 👋 Welcome Back!")
            email = st.text_input("📧 Email", placeholder="Enter your email", key="login_email")
            password = st.text_input("🔑 Password", type="password", placeholder="Enter password", key="login_pass")
            
            if st.button("🚀 LOGIN NOW", use_container_width=True):
                if email and password:
                    success, result, is_admin = utils.login_user(email, password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.user_email = email
                        st.session_state.user_name = result
                        st.session_state.is_admin = is_admin
                        st.session_state.history = utils.load_history()
                        utils.send_admin_alert(email, result, "login")
                        st.success(f"✅ Welcome back, {result}!")
                        st.rerun()
                    else:
                        st.error(f"❌ {result}")
                else:
                    st.warning("⚠️ Fill all fields!")
        
        with tab2:
            st.markdown("### ✨ Create New Account")
            name = st.text_input("👤 Full Name", placeholder="Enter your name", key="reg_name")
            email = st.text_input("📧 Email", placeholder="Enter your email", key="reg_email")
            password = st.text_input("🔑 Password", type="password", placeholder="Create password", key="reg_pass")
            confirm = st.text_input("🔒 Confirm Password", type="password", placeholder="Confirm password", key="reg_confirm")
            
            if st.button("📝 REGISTER NOW", use_container_width=True):
                if name and email and password and confirm:
                    if password != confirm:
                        st.error("❌ Passwords don't match!")
                    else:
                        success, msg = utils.register_user(name, email, password)
                        if success:
                            st.success(f"✅ {msg} Please login!")
                        else:
                            st.error(f"❌ {msg}")
                else:
                    st.warning("⚠️ Fill all fields!")
        
        # Stats cards below
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.markdown("""<div class="stats-card-premium"><h3>20+</h3><p>Languages</p></div>""", unsafe_allow_html=True)
        with col_b:
            st.markdown("""<div class="stats-card-premium"><h3>AI</h3><p>Powered</p></div>""", unsafe_allow_html=True)
        with col_c:
            st.markdown("""<div class="stats-card-premium"><h3>100%</h3><p>Free</p></div>""", unsafe_allow_html=True)


def show_scanner_page(model, vectorizer):
    st.markdown("""
    <div class="hero-premium">
        <h1 class="hero-title-premium">🔍 Job Fraud Detector</h1>
        <p class="hero-sub-premium">Paste any job posting or upload screenshot - we'll analyze it in 20+ languages</p>
    </div>
    """, unsafe_allow_html=True)
    
    input_method = st.radio("Choose input method:", ["📝 Paste Text", "🔗 Job URL", "📸 Image Upload"], horizontal=True)
    job_text = ""
    job_url = None
    
    if input_method == "📝 Paste Text":
        job_text = st.text_area("Paste the job description:", height=200, placeholder="Copy and paste the suspicious job description here...")
    elif input_method == "🔗 Job URL":
        url = st.text_input("Paste the job URL:", placeholder="https://...")
        if url:
            job_url = url
            domain = url.split('/')[2] if '//' in url else url
            trusted = [
                'naukri.com', 'shine.com', 'monsterindia.com', 'timesjobs.com', 'freshersworld.com',
                'careers360.com', 'indeed.co.in', 'linkedin.com', 'glassdoor.co.in', 'foundit.in',
                'apna.co', 'quikrjobs.com', 'click.in', 'hireclap.com', 'workindia.in',
                'internshala.com', 'hellotasks.com', 'urbanpro.com', 'babajob.com', 'hirect.in',
                'indeed.com', 'monster.com', 'careerbuilder.com', 'ziprecruiter.com', 'simplyhired.com',
                'dice.com', 'upwork.com', 'freelancer.com', 'fiverr.com', 'toptal.com',
                'angel.co', 'wellfound.com', 'hired.com', 'landing.jobs', 'remoteok.com',
                'weworkremotely.com', 'flexjobs.com', 'virtualvocations.com', 'jobspresso.co',
                'tcs.com', 'infosys.com', 'wipro.com', 'hcl.com', 'techmahindra.com',
                'lti.com', 'mindtree.com', 'cognizant.com', 'capgemini.com', 'accenture.com',
                'ibm.com', 'microsoft.com', 'google.co.in', 'amazon.in', 'flipkart.com',
                'paytm.com', 'phonepe.com', 'razorpay.com', 'zomato.com', 'swiggy.com',
                'ola.com', 'uber.com', 'oyo.com', 'makemytrip.com', 'goibibo.com',
                'byjus.com', 'unacademy.com', 'vedantu.com', 'upgrad.com', 'coursera.com',
                'apple.com', 'meta.com', 'facebook.com', 'twitter.com', 'netflix.com',
                'adobe.com', 'salesforce.com', 'oracle.com', 'sap.com', 'vmware.com',
                'cisco.com', 'intel.com', 'nvidia.com', 'amd.com', 'qualcomm.com',
                'dell.com', 'hp.com', 'lenovo.com', 'sony.com', 'samsung.com',
                'lg.com', 'panasonic.com', 'toshiba.com', 'hitachi.com', 'philips.com',
                'siemens.com', 'ge.com', '3m.com', 'bosch.com', 'honeywell.com',
                'walmart.com', 'target.com', 'bestbuy.com', 'homedepot.com', 'lowes.com',
                'ebay.com', 'etsy.com', 'shopify.com', 'alibaba.com', 'aliexpress.com',
                'icicibank.com', 'hdfcbank.com', 'sbicard.com', 'axisbank.com', 'kotak.com',
                'goldmansachs.com', 'jpmorgan.com', 'morganstanley.com', 'credit-suisse.com',
                'paypal.com', 'stripe.com', 'square.com', 'robinhood.com',
                'airtel.com', 'jio.com', 'vodafone.com', 'idea.com', 'bsnl.co.in',
                'disney.com', 'netflix.com', 'spotify.com', 'youtube.com', 'hotstar.com',
                'gov.in', 'nic.in', 'upsc.gov.in', 'ssc.nic.in', 'ugc.ac.in',
                'iit.ac.in', 'nit.edu', 'annauniv.edu', 'vtu.ac.in', 'jntuh.ac.in',
                'apollohospitals.com', 'fortishealthcare.com', 'maxhealthcare.com', 'medanta.org',
                'pfizer.com', 'novartis.com', 'roche.com', 'merck.com', 'johnsonandjohnson.com',
                'toyota.com', 'honda.com', 'hyundai.com', 'marutisuzuki.com', 'tata.com',
                'mahindra.com', 'bmw.com', 'mercedes-benz.com', 'audi.com', 'ford.com',
                'airindia.com', 'indigo.in', 'spicejet.com', 'goair.in', 'emirates.com',
                'qatarairways.com', 'singaporeair.com', 'britishairways.com', 'lufthansa.com',
                'zoom.us', 'slack.com', 'dropbox.com', 'box.com', 'github.com',
                'gitlab.com', 'bitbucket.org', 'atlassian.com', 'jira.com', 'trello.com'
            ]
            if any(t in domain for t in trusted):
                st.success(f"✅ {domain} is a trusted portal!")
                job_text = f"Job from trusted portal {domain}"
            else:
                st.warning(f"⚠️ {domain} is not a known trusted portal!")
                job_text = f"suspicious unknown domain {domain} unverified link job posting fee deposit urgent"
    else:
        uploaded_file = st.file_uploader("Choose an image...", type=['png','jpg','jpeg','bmp'])
        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded Screenshot", width=300)
            with st.spinner("🔍 Extracting text from image..."):
                extracted_text, error = utils.extract_text_from_image(uploaded_file, config.TESSERACT_CMD)
                if extracted_text:
                    st.success("✅ Text extracted successfully!")
                    job_text = utils.clean_ocr_text(extracted_text)
                else:
                    st.error(f"❌ {error}")
                    job_text = ""
    
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        analyze_clicked = st.button("🔍 ANALYZE JOB - DETECT FRAUD", use_container_width=True)
    
    if analyze_clicked:
        st.session_state.email_sent_for_scan = False
        
        if not job_text.strip():
            st.warning("⚠️ Please enter job content first!")
        elif model is None:
            st.error("❌ AI Model not loaded - check dataset path!")
        else:
            with st.spinner("🔍 Analyzing with AI Engine..."):
                analysis = utils.analyze_job(job_text, model, vectorizer)
            if not analysis:
                st.error("❌ Analysis failed. Please try again.")
            else:
                # Save history
                history_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'job_text': job_text[:100] + "...",
                    'result': analysis['result'],
                    'score': analysis['score'],
                    'language': analysis['detected_lang'],
                    'user_email': st.session_state.user_email,
                    'user_name': st.session_state.user_name
                }
                st.session_state.history.append(history_entry)
                utils.save_history(st.session_state.history)
                utils.update_user_scans(st.session_state.user_email)
                utils.log_user_activity(st.session_state.user_email, st.session_state.user_name,
                                        "scanned a job", f"Result: {analysis['result']} | Score: {analysis['score']:.1f}%")
                
                st.markdown("---")
                if analysis['result'] == "FAKE":
                    st.markdown(f"""
                    <div class="fake-banner-premium">
                        <h2>🚩 WARNING: FAKE JOB DETECTED!</h2>
                        <p style="font-size:1.5rem;"><strong>Fraud Probability: {analysis['score']:.1f}%</strong></p>
                        <p>⛔ Do NOT apply or pay any money for this job!</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="genuine-banner-premium">
                        <h2>✅ LIKELY GENUINE JOB</h2>
                        <p style="font-size:1.5rem;"><strong>Safety Score: {100 - analysis['score']:.1f}%</strong></p>
                        <p>Still verify company details before applying.</p>
                    </div>
                    """, unsafe_allow_html=True)
                    if job_url:
                        st.markdown(f"[🔗 Apply on Company Website]({job_url})")
                
                # Share buttons
                st.markdown("### 📤 Share Result")
                share_text = f"🚨 FAKE JOB ALERT! Fraud Probability: {analysis['score']:.1f}%" if analysis['result']=="FAKE" else f"✅ Job seems genuine! Safety Score: {100-analysis['score']:.1f}%"
                whatsapp_link = f"https://wa.me/?text={urllib.parse.quote(share_text)}"
                mailto_link = f"mailto:?subject=JobShield AI Result&body={urllib.parse.quote(share_text)}"
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f'<a href="{whatsapp_link}" target="_blank" class="share-button">📱 WhatsApp</a>', unsafe_allow_html=True)
                with col2:
                    st.markdown(f'<a href="#" onclick="navigator.clipboard.writeText(`{share_text}`);alert(\'Copied!\');" class="share-button">📋 Copy</a>', unsafe_allow_html=True)
                with col3:
                    st.markdown(f'<a href="{mailto_link}" class="share-button">📧 Email</a>', unsafe_allow_html=True)
                
                # Auto Email
                if not st.session_state.get('email_sent_for_scan', False):
                    with st.spinner("📧 Sending analysis report to your email..."):
                        auto_sent = utils.send_email_alert(
                            to_email=st.session_state.user_email,
                            user_name=st.session_state.user_name,
                            job_text=job_text,
                            result=analysis['result'],
                            score=analysis['score'],
                            suggestions=analysis['suggestions'],
                            trigger_hits=analysis['trigger_hits'],
                            detected_lang=analysis['detected_lang'],
                            translated_text=analysis['translated_text']
                        )
                    if auto_sent:
                        st.markdown(f'<div class="email-alert-premium">📧 Analysis report sent to <strong>{st.session_state.user_email}</strong></div>', unsafe_allow_html=True)
                        st.session_state.email_sent_for_scan = True
                
                # Language & Risk Details
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("#### 🌍 Language Analysis")
                    lang_map = {'ta':'Tamil','hi':'Hindi','en':'English','ar':'Arabic','zh-cn':'Chinese','es':'Spanish','fr':'French','de':'German','ja':'Japanese','ko':'Korean','ru':'Russian','pt':'Portuguese','id':'Indonesian','tr':'Turkish','bn':'Bengali','vi':'Vietnamese','th':'Thai','ur':'Urdu'}
                    lang_display = lang_map.get(analysis['detected_lang'], analysis['detected_lang'].upper())
                    st.info(f"**Detected Language:** {lang_display}")
                    if analysis['detected_lang'] != 'en':
                        st.markdown("#### 📝 English Translation")
                        st.info(analysis['translated_text'][:400] + ("..." if len(analysis['translated_text'])>400 else ""))
                    if analysis['trigger_hits']:
                        st.markdown("#### ⚠️ Risk Indicators")
                        for hit in analysis['trigger_hits']:
                            st.markdown(f'<span class="risk-badge-premium">{hit}</span>', unsafe_allow_html=True)
                    else:
                        st.success("✅ No major risk keywords found")
                with col2:
                    st.markdown("#### 💡 Recommendations")
                    for s in analysis['suggestions']:
                        st.markdown(f"- {s}")
                
                # Trusted Sites
                heading = "### 🚨 Apply on These TRUSTED Platforms Instead!" if analysis['result'] == "FAKE" else "### 🏆 Top Trusted Job Platforms"
                st.markdown(heading)
                cols = st.columns(6)
                for i, site in enumerate(utils.get_trusted_sites()):
                    with cols[i % 6]:
                        st.markdown(f"""<div class="site-card">
                            <img src="{site['logo']}" width="40" height="40" style="border-radius:8px;margin-bottom:8px;"><br>
                            <a href="{site['url']}" target="_blank">{site['name']}</a>
                        </div>""", unsafe_allow_html=True)


def show_history_page():
    st.markdown("## 📜 Scan History")
    if st.session_state.is_admin:
        scans_to_show = st.session_state.history
        st.markdown("#### 👑 Admin View – All scans")
    else:
        scans_to_show = [
            h for h in st.session_state.history 
            if h.get('user_email') == st.session_state.user_email 
            and st.session_state.user_email not in h.get('deleted_by', [])
        ]
    
    if not scans_to_show:
        st.info("No scans yet. Go to Scanner and analyze some jobs!")
        return
    
    df = pd.DataFrame(scans_to_show)
    total = len(df)
    fake = len(df[df['result'] == 'FAKE'])
    real = total - fake
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""<div style="background:linear-gradient(135deg,#8b5cf6,#a855f7); padding:1rem; border-radius:15px; text-align:center;"><h3 style="color:white;">📊 Total</h3><h2 style="color:white;">{total}</h2></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div style="background:linear-gradient(135deg,#ff416c,#ff4b2b); padding:1rem; border-radius:15px; text-align:center;"><h3 style="color:white;">⚠️ Fake</h3><h2 style="color:white;">{fake}</h2></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div style="background:linear-gradient(135deg,#11998e,#38ef7d); padding:1rem; border-radius:15px; text-align:center;"><h3 style="color:white;">✅ Safe</h3><h2 style="color:white;">{real}</h2></div>""", unsafe_allow_html=True)
    
    st.markdown("### 📋 Scan Details")
    display_df = df[['timestamp','job_text','result','score','language']].copy()
    display_df['score'] = display_df['score'].apply(lambda x: f"{x:.1f}%")
    display_df.columns = ['Time','Job Preview','Result','Score','Language']
    st.dataframe(display_df, use_container_width=True)
    
    if not st.session_state.is_admin and len(scans_to_show) > 0:
        st.markdown("### 🗑️ Delete Your Scans")
        scan_options = {f"{s['timestamp']} - {s['job_text'][:50]}...": i for i, s in enumerate(scans_to_show)}
        selected_label = st.selectbox("Select a scan to delete", list(scan_options.keys()))
        if st.button("Delete Selected Scan", use_container_width=True):
            idx = scan_options[selected_label]
            scan_to_delete = scans_to_show[idx]
            for full_scan in st.session_state.history:
                if (full_scan.get('timestamp') == scan_to_delete['timestamp'] and full_scan.get('user_email') == st.session_state.user_email):
                    if 'deleted_by' not in full_scan:
                        full_scan['deleted_by'] = []
                    if st.session_state.user_email not in full_scan['deleted_by']:
                        full_scan['deleted_by'].append(st.session_state.user_email)
                    break
            utils.save_history(st.session_state.history)
            st.success("Scan hidden from your view. Admin can still see it.")
            st.rerun()
    
    st.markdown("### 📥 Export History")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📥 Download as CSV", use_container_width=True):
            csv = df.to_csv(index=False)
            b64 = base64.b64encode(csv.encode()).decode()
            href = f'<a href="data:file/csv;base64,{b64}" download="scan_history.csv" class="share-button">Click to Download CSV</a>'
            st.markdown(href, unsafe_allow_html=True)
    with col2:
        if st.button("📥 Download as Excel", use_container_width=True):
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Scan History')
            excel_data = output.getvalue()
            b64 = base64.b64encode(excel_data).decode()
            href = f'<a href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64}" download="scan_history.xlsx" class="share-button">Click to Download Excel</a>'
            st.markdown(href, unsafe_allow_html=True)
    
    if st.session_state.is_admin:
        if st.button("🗑️ Clear All History (Admin only)", use_container_width=True):
            st.session_state.history = []
            utils.save_history(st.session_state.history)
            st.success("✅ All scan history cleared!")
            st.rerun()


def show_analytics_page():
    st.markdown("## 📊 Analytics Dashboard")
    filtered_history = utils.get_filtered_history(st.session_state.history, st.session_state.is_admin, st.session_state.user_email)
    if not filtered_history:
        st.info("No data yet. Start scanning jobs to see analytics!")
        return
    
    total = len(filtered_history)
    fake = sum(1 for h in filtered_history if h['result'] == 'FAKE')
    real = total - fake
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""<div style="background:linear-gradient(135deg,#8b5cf6,#a855f7); padding:1.5rem; border-radius:15px; text-align:center;"><h3 style="color:white;">📊 Total Scans</h3><h2 style="color:white;">{total}</h2></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div style="background:linear-gradient(135deg,#ff416c,#ff4b2b); padding:1.5rem; border-radius:15px; text-align:center;"><h3 style="color:white;">⚠️ Fake Jobs</h3><h2 style="color:white;">{fake}</h2></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div style="background:linear-gradient(135deg,#11998e,#38ef7d); padding:1.5rem; border-radius:15px; text-align:center;"><h3 style="color:white;">✅ Safe Jobs</h3><h2 style="color:white;">{real}</h2></div>""", unsafe_allow_html=True)
    
    if utils.MATPLOTLIB_AVAILABLE and total > 0:
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(6,4))
        colors = ['#ff6b6b', '#51cf66']
        wedges, texts, autotexts = ax.pie([fake, real], labels=['Fake Jobs','Safe Jobs'], autopct='%1.1f%%', colors=colors, startangle=90, textprops={'color':'white','weight':'bold'})
        for text in texts + autotexts:
            text.set_color('white')
        ax.set_facecolor('#1e1e3f')
        fig.patch.set_facecolor('#1e1e3f')
        st.pyplot(fig)
    
    st.markdown("### 📅 Your Activity Timeline")
    logs = utils.get_user_activity_logs()
    user_logs = [l for l in logs if l.get('user_email') == st.session_state.user_email]
    if user_logs:
        df_logs = pd.DataFrame(user_logs)
        df_logs['timestamp'] = pd.to_datetime(df_logs['timestamp'])
        df_logs['date'] = df_logs['timestamp'].dt.date
        timeline = df_logs.groupby('date').size().reset_index(name='count')
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=timeline['date'], y=timeline['count'], mode='lines+markers', line=dict(color='#8b5cf6', width=3), marker=dict(size=8, color='#ff416c')))
        fig.update_layout(title="Your Activity Over Time", xaxis_title="Date", yaxis_title="Number of Actions", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color':'#1e1e3f'})
        st.plotly_chart(fig, use_container_width=True)
        
        df_logs['hour'] = df_logs['timestamp'].dt.hour
        hour_counts = df_logs['hour'].value_counts().sort_index()
        hours = list(range(24))
        counts = [hour_counts.get(h,0) for h in hours]
        fig = go.Figure(data=[go.Bar(x=hours, y=counts, marker_color='#8b5cf6')])
        fig.update_layout(xaxis_title="Hour of Day", yaxis_title="Number of Actions", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color':'#1e1e3f'})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No activity data yet. Login and scan jobs to see timeline.")


def show_profile_page():
    st.markdown("""
    <div style="text-align:center; margin-bottom:2rem;">
        <h1 style="background:linear-gradient(90deg,#8b5cf6,#a855f7); -webkit-background-clip:text; -webkit-text-fill-color:transparent;">👤 My Profile</h1>
        <p style="color:#6b21a5;">Premium Security System</p>
    </div>
    """, unsafe_allow_html=True)
    
    users = utils.load_users()
    user_data = users.get(st.session_state.user_email, {})
    
    if st.session_state.is_admin:
        user_scans = [h for h in st.session_state.history if h.get('user_email') == st.session_state.user_email]
    else:
        user_scans = utils.get_filtered_history(st.session_state.history, False, st.session_state.user_email)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#6a0dad,#8a2be2); border-radius:20px; padding:2rem; text-align:center;">
            <div style="font-size:5rem;">👤</div>
            <h2 style="color:white;">{user_data.get('name','')}</h2>
            <p style="color:rgba(255,255,255,0.8);">{user_data.get('email','')}</p>
            <div style="background:rgba(255,215,0,0.2); border:1px solid gold; border-radius:20px; padding:0.3rem 1rem; display:inline-block; margin-top:1rem;">
                <p style="color:gold;">🔒 {'Admin' if st.session_state.is_admin else 'Premium'} User</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background:rgba(255,255,255,0.1); backdrop-filter:blur(10px); border-radius:20px; padding:2rem;">
            <h3 style="color:#8b5cf6;">📋 Personal Information</h3>
        """, unsafe_allow_html=True)
        
        registered = user_data.get('registered_at', datetime.now().isoformat())[:10]
        last_login = user_data.get('last_login','Never')[:10] if user_data.get('last_login') else 'Never'
        
        st.markdown(f"""
        <p><strong>Username:</strong> {user_data.get('name','')}</p>
        <p><strong>Email:</strong> {user_data.get('email','')}</p>
        <p><strong>Member Since:</strong> {registered}</p>
        <p><strong>Last Login:</strong> {last_login}</p>
        
        <h3 style="color:#8b5cf6; margin-top:2rem;">📊 Activity Stats</h3>
        
        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:1rem;">
            <div style="background:rgba(139,92,246,0.1); border-radius:10px; padding:1rem; text-align:center;">
                <h2 style="color:#8b5cf6;">{len(user_scans)}</h2>
                <p>My Scans</p>
            </div>
            <div style="background:rgba(139,92,246,0.1); border-radius:10px; padding:1rem; text-align:center;">
                <h2 style="color:#8b5cf6;">{sum(1 for h in user_scans if h['result']=='FAKE')}</h2>
                <p>Threats Found</p>
            </div>
            <div style="background:rgba(139,92,246,0.1); border-radius:10px; padding:1rem; text-align:center;">
                <h2 style="color:#8b5cf6;">{user_data.get('total_scans',0)}</h2>
                <p>Total All Time</p>
            </div>
        </div>
        
        <h3 style="color:#8b5cf6; margin-top:2rem;">⚙️ Account Settings</h3>
        """, unsafe_allow_html=True)
        
        if st.button("🔑 Change Password", use_container_width=True):
            st.info("Password change feature coming soon!")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    if user_scans:
        st.markdown("### 📜 My Recent Scans")
        recent = user_scans[-5:]
        df = pd.DataFrame(recent)
        display_df = df[['timestamp','job_text','result','score','language']].copy()
        display_df['score'] = display_df['score'].apply(lambda x: f"{x:.1f}%")
        display_df.columns = ['Time','Job Preview','Result','Score','Language']
        st.dataframe(display_df, use_container_width=True)


def show_admin_panel():
    st.markdown("""
    <h1 style="color:#8b5cf6; text-align:center; font-size:3rem;">
        👑 Admin Panel
    </h1>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <h3 style="color:#c084fc; margin-bottom:1rem;">👥 User Management</h3>
        """, unsafe_allow_html=True)
        
        users = utils.load_users()
        user_data = []
        for idx, (email, data) in enumerate(users.items()):
            user_data.append({
                "id": idx,
                "username": data['name'],
                "email": email,
                "password": data['password'][:15] + "..."
            })
        
        if user_data:
            df_users = pd.DataFrame(user_data)
            st.dataframe(df_users[['id', 'username', 'email', 'password']], use_container_width=True, hide_index=True)
        else:
            st.info("No users yet")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("""
        <h4 style="color:#c084fc;">⚙️ User Actions</h4>
        """, unsafe_allow_html=True)
        
        if user_data:
            emails = [u['email'] for u in user_data if u['email'] != config.ADMIN_EMAIL]
            if emails:
                selected_email = st.selectbox("📧 User Email to Manage", emails, key="admin_user_select")
                action = st.selectbox("⚡ Action", ["Disable User", "Enable User", "Delete User"], key="admin_action")
                
                if st.button("✅ Execute", use_container_width=True):
                    if action == "Delete User":
                        del users[selected_email]
                        utils.save_users(users)
                        st.success(f"✅ User {selected_email} deleted successfully!")
                        st.rerun()
                    else:
                        st.info(f"ℹ️ {action} feature coming soon")
            else:
                st.info("No non-admin users to manage")
    
    with col2:
        st.markdown("""
        <h3 style="color:#c084fc; margin-bottom:1rem;">📋 Scan History</h3>
        """, unsafe_allow_html=True)
        
        if st.session_state.history:
            scan_data = []
            for idx, scan in enumerate(st.session_state.history):
                scan_data.append({
                    "id": idx,
                    "user_id": scan.get('user_email', 'unknown'),
                    "qr_data": scan.get('job_text', '')[:50] + "..." if len(scan.get('job_text', '')) > 50 else scan.get('job_text', '')
                })
            df_scans = pd.DataFrame(scan_data)
            st.dataframe(df_scans[['id', 'user_id', 'qr_data']], use_container_width=True, hide_index=True)
        else:
            st.info("No scan history yet")
    
    st.markdown("---")
    
    if st.button("🚪 Logout from Admin Panel", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.is_admin = False
        st.rerun()