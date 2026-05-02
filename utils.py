import pandas as pd
import os
import json
import smtplib
import hashlib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from deep_translator import GoogleTranslator, MyMemoryTranslator
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from langdetect import detect
import warnings
warnings.filterwarnings('ignore')

# ==================== OCR ====================
try:
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except:
    OCR_AVAILABLE = False

# ==================== MATPLOTLIB ====================
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except:
    MATPLOTLIB_AVAILABLE = False

import config

# ==================== USER MANAGEMENT ====================
def load_users():
    if os.path.exists(config.USERS_FILE):
        with open(config.USERS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(config.USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(name, email, password):
    users = load_users()
    if email in users:
        return False, "Email already registered!"
    is_admin = (email == config.ADMIN_EMAIL)
    users[email] = {
        "name": name,
        "password": hash_password(password),
        "email": email,
        "is_admin": is_admin,
        "registered_at": datetime.now().isoformat(),
        "last_login": None,
        "total_scans": 0
    }
    save_users(users)
    log_user_activity(email, name, "registered")
    
    # ===== Send welcome email to user =====
    send_user_registration_alert(email, name)
    
    # ===== Send admin alert ONLY if this is NOT the admin =====
    if email != config.ADMIN_EMAIL:
        send_admin_alert(email, name, "registration")
    
    return True, "Registration successful!"

def login_user(email, password):
    users = load_users()
    if email not in users:
        return False, "Email not found!", False
    if users[email]['password'] != hash_password(password):
        return False, "Wrong password!", False
    users[email]['last_login'] = datetime.now().isoformat()
    save_users(users)
    log_user_activity(email, users[email]['name'], "login")
    
    # ===== Send login alert to user =====
    send_user_login_alert(email, users[email]['name'])
    
    # ===== Send admin alert ONLY if this is NOT the admin =====
    if email != config.ADMIN_EMAIL:
        send_admin_alert(email, users[email]['name'], "login")
    
    return True, users[email]['name'], users[email].get('is_admin', False)

def update_user_scans(email):
    users = load_users()
    if email in users:
        users[email]['total_scans'] = users[email].get('total_scans', 0) + 1
        save_users(users)

# ==================== HISTORY ====================
def save_history(history):
    with open(config.HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=4)

def load_history():
    if os.path.exists(config.HISTORY_FILE):
        with open(config.HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def get_filtered_history(session_history, is_admin, user_email):
    if is_admin:
        return session_history
    else:
        return [
            h for h in session_history
            if h.get('user_email') == user_email
            and user_email not in h.get('deleted_by', [])
        ]

# ==================== ACTIVITY LOGGING ====================
def log_user_activity(user_email, user_name, action, details=None):
    try:
        if os.path.exists(config.ACTIVITY_FILE):
            with open(config.ACTIVITY_FILE, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        logs.append({
            'timestamp': datetime.now().isoformat(),
            'user_email': user_email,
            'user_name': user_name,
            'action': action,
            'details': details
        })
        if len(logs) > 1000:
            logs = logs[-1000:]
        with open(config.ACTIVITY_FILE, 'w') as f:
            json.dump(logs, f, indent=4)
    except Exception as e:
        print(f"Log error: {e}")

def get_user_activity_logs():
    try:
        if os.path.exists(config.ACTIVITY_FILE):
            with open(config.ACTIVITY_FILE, 'r') as f:
                return json.load(f)
    except:
        pass
    return []

# ==================== ADMIN EMAIL ALERTS ====================
def send_admin_alert(user_email, user_name, action="login"):
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"👤 User {action.capitalize()} Alert - JobShield AI"
        msg['From'] = config.SENDER_EMAIL
        msg['To'] = config.ADMIN_EMAIL
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        html = f"""
        <!DOCTYPE html><html><body style="margin:0;padding:0;background:#1a1a2e;">
            <div style="max-width:600px;margin:30px auto;padding:20px;">
                <div style="background:linear-gradient(135deg,#8b5cf6,#a855f7);border-radius:20px;padding:2rem;text-align:center;">
                    <h1 style="color:white;">🛡️ JobShield AI</h1>
                    <p style="color:rgba(255,255,255,0.9);">User Activity Alert</p>
                </div>
                <div style="background:rgba(255,255,255,0.05);border-radius:20px;padding:2rem;">
                    <h2 style="color:#a855f7;">🔔 New User {action.capitalize()}</h2>
                    <div style="background:rgba(139,92,246,0.1);border-radius:15px;padding:1.5rem;">
                        <p style="color:#e2e8f0;"><strong>👤 User:</strong> {user_name}</p>
                        <p style="color:#e2e8f0;"><strong>📧 Email:</strong> {user_email}</p>
                        <p style="color:#e2e8f0;"><strong>⏰ Time:</strong> {current_time}</p>
                    </div>
                </div>
            </div>
        </body></html>
        """
        msg.attach(MIMEText(html, 'html'))
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(config.SENDER_EMAIL, config.SENDER_PASSWORD)
        server.sendmail(config.SENDER_EMAIL, config.ADMIN_EMAIL, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Admin alert failed: {e}")
        return False

# ==================== USER JOB SCAN EMAIL ALERT ====================
def send_email_alert(to_email, user_name, job_text, result, score, suggestions,
                     trigger_hits, detected_lang="en", translated_text=""):
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"🛡️ JobShield AI - {'⚠️ FAKE JOB DETECTED' if result == 'FAKE' else '✅ Genuine Job Verified'}"
        msg['From'] = config.SENDER_EMAIL
        msg['To'] = to_email

        is_fake = (result == "FAKE")
        banner_grad = "linear-gradient(135deg,#ff416c,#ff4b2b)" if is_fake else "linear-gradient(135deg,#11998e,#38ef7d)"
        status_label = "⚠️ FAKE JOB DETECTED" if is_fake else "✅ LIKELY GENUINE JOB"
        score_label = f"Fraud Probability: {score:.1f}%" if is_fake else f"Safety Score: {100-score:.1f}%"
        warning_line = "⛔ Do NOT apply or pay any money for this job!" if is_fake else "Still verify company details before applying."

        lang_map = {
            'ta':'Tamil','hi':'Hindi','en':'English','ar':'Arabic','zh-cn':'Chinese',
            'es':'Spanish','fr':'French','de':'German','ja':'Japanese','ko':'Korean',
            'ru':'Russian','pt':'Portuguese','id':'Indonesian','tr':'Turkish',
            'bn':'Bengali','vi':'Vietnamese','th':'Thai','ur':'Urdu',
        }
        lang_display = lang_map.get(detected_lang, detected_lang.upper())

        sugg_rows = "".join([f"<tr><td style='padding:8px 0;color:#e2e8f0;'>{s}</td></tr>" for s in suggestions])

        badge_html = ""
        if trigger_hits:
            for t in trigger_hits:
                badge_html += f"<span style='display:inline-block;background:rgba(239,68,68,0.2);border:1px solid rgba(239,68,68,0.5);color:#fca5a5;border-radius:30px;padding:5px 15px;margin:3px;'>{t}</span>"
        else:
            badge_html = "<span style='color:#94a3b8;'>✅ No major risk keywords found</span>"

        translation_block = ""
        if detected_lang != 'en' and translated_text:
            translation_block = f"""
            <div style="background:rgba(139,92,246,0.1);border-radius:15px;padding:1rem;margin:15px 0;border-left:4px solid #8b5cf6;">
                <p style="color:#8b5cf6;font-weight:600;">📝 English Translation</p>
                <p style="color:#94a3b8;">{translated_text[:400]}{'...' if len(translated_text)>400 else ''}</p>
            </div>"""

        job_preview = job_text[:300] + ("..." if len(job_text) > 300 else "")

        html = f"""
        <!DOCTYPE html><html><body style="margin:0;padding:0;background:#1a1a2e;">
            <div style="max-width:600px;margin:30px auto;padding:20px;">
                <div style="text-align:center;margin-bottom:30px;">
                    <h1 style="background:linear-gradient(90deg,#8b5cf6,#a855f7);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">🛡️ JobShield AI</h1>
                    <p style="color:#94a3b8;">Fake Job Detection Report</p>
                </div>
                <p style="color:#e2e8f0;">Hello <strong style="color:#8b5cf6;">{user_name}</strong>,</p>
                <div style="background:{banner_grad};border-radius:24px;padding:2rem;text-align:center;margin:20px 0;">
                    <h2 style="color:white;">{status_label}</h2>
                    <p style="color:white;font-size:1.2rem;"><strong>{score_label}</strong></p>
                    <p style="color:rgba(255,255,255,0.9);">{warning_line}</p>
                </div>
                <div style="background:rgba(255,255,255,0.05);border-radius:20px;padding:1.5rem;">
                    <p style="color:#8b5cf6;font-weight:700;">🌍 Language Analysis</p>
                    <p style="color:#e2e8f0;">Detected Language: <strong style="color:#a855f7;">{lang_display}</strong></p>
                    {translation_block}
                </div>
                <div style="background:rgba(255,255,255,0.05);border-radius:20px;padding:1.5rem;margin:15px 0;">
                    <p style="color:#f87171;font-weight:700;">⚠️ Risk Indicators</p>
                    <div>{badge_html}</div>
                </div>
                <div style="background:rgba(139,92,246,0.15);border-radius:20px;padding:1.5rem;">
                    <p style="color:#a78bfa;font-weight:700;">💡 Recommendations</p>
                    <table style="width:100%;border-collapse:collapse;">{sugg_rows}</table>
                </div>
                <div style="background:rgba(255,255,255,0.03);border-radius:15px;padding:1rem;margin:15px 0;">
                    <p style="color:#64748b;">📋 ANALYZED JOB PREVIEW</p>
                    <p style="color:#94a3b8;">{job_preview}</p>
                </div>
            </div>
        </body></html>"""
        msg.attach(MIMEText(html, 'html'))
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(config.SENDER_EMAIL, config.SENDER_PASSWORD)
        server.sendmail(config.SENDER_EMAIL, to_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Email alert failed: {e}")
        return False

# ==================== USER REGISTRATION WELCOME EMAIL ====================
def send_user_registration_alert(user_email, user_name):
    """Send welcome email to user when they register"""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"🎉 Welcome to JobShield AI, {user_name}!"
        msg['From'] = config.SENDER_EMAIL
        msg['To'] = user_email
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0;padding:0;background:#1a1a2e;font-family:'Inter',sans-serif;">
            <div style="max-width:600px;margin:30px auto;padding:20px;">
                <div style="background:linear-gradient(135deg,#8b5cf6,#a855f7);border-radius:20px;padding:2rem;text-align:center;">
                    <h1 style="color:white;margin:0;">🛡️ JobShield AI</h1>
                    <p style="color:rgba(255,255,255,0.9);margin:5px 0 0;">Welcome Aboard!</p>
                </div>
                
                <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);border-radius:20px;padding:2rem;margin-top:20px;">
                    <h2 style="color:#a855f7;margin:0 0 20px;">🎉 Registration Successful!</h2>
                    
                    <div style="background:rgba(139,92,246,0.1);border-radius:15px;padding:1.5rem;">
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>👤 Name:</strong> {user_name}</p>
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>📧 Email:</strong> {user_email}</p>
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>⏰ Registered:</strong> {current_time}</p>
                    </div>
                    
                    <div style="background:rgba(255,215,0,0.1);border-left:4px solid #ffd700;border-radius:10px;padding:1rem;margin:20px 0;">
                        <p style="color:#ffd700;margin:0;">✨ You can now scan job postings and detect fraud instantly!</p>
                    </div>
                    
                    <div style="text-align:center;margin-top:30px;">
                        <p style="color:#94a3b8;">🔍 Start scanning at: <a href="#" style="color:#8b5cf6;">JobShield AI Dashboard</a></p>
                    </div>
                </div>
                
                <div style="text-align:center;margin-top:20px;">
                    <p style="color:#475569;font-size:0.8rem;">🛡️ JobShield AI - Protecting Job Seekers Worldwide</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html, 'html'))
        
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(config.SENDER_EMAIL, config.SENDER_PASSWORD)
        server.sendmail(config.SENDER_EMAIL, user_email, msg.as_string())
        server.quit()
        print(f"✅ Registration welcome email sent to {user_email}")
        return True
    except Exception as e:
        print(f"Registration email failed: {e}")
        return False

# ==================== USER LOGIN ALERT EMAIL ====================
def send_user_login_alert(user_email, user_name):
    """Send login notification to user"""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"🔐 New Login to JobShield AI"
        msg['From'] = config.SENDER_EMAIL
        msg['To'] = user_email
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0;padding:0;background:#1a1a2e;font-family:'Inter',sans-serif;">
            <div style="max-width:600px;margin:30px auto;padding:20px;">
                <div style="background:linear-gradient(135deg,#8b5cf6,#a855f7);border-radius:20px;padding:2rem;text-align:center;">
                    <h1 style="color:white;margin:0;">🛡️ JobShield AI</h1>
                    <p style="color:rgba(255,255,255,0.9);margin:5px 0 0;">Security Alert</p>
                </div>
                
                <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);border-radius:20px;padding:2rem;margin-top:20px;">
                    <h2 style="color:#a855f7;margin:0 0 20px;">🔔 New Login Detected</h2>
                    
                    <div style="background:rgba(139,92,246,0.1);border-radius:15px;padding:1.5rem;">
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>👤 User:</strong> {user_name}</p>
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>📧 Email:</strong> {user_email}</p>
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>⏰ Time:</strong> {current_time}</p>
                    </div>
                    
                    <div style="background:rgba(34,197,94,0.1);border-left:4px solid #22c55e;border-radius:10px;padding:1rem;margin:20px 0;">
                        <p style="color:#22c55e;margin:0;">✅ If this was you, no action needed.</p>
                    </div>
                    
                    <div style="background:rgba(239,68,68,0.1);border-left:4px solid #ef4444;border-radius:10px;padding:1rem;margin:20px 0;">
                        <p style="color:#ef4444;margin:0;">⚠️ If this wasn't you, please change your password immediately.</p>
                    </div>
                </div>
                
                <div style="text-align:center;margin-top:20px;">
                    <p style="color:#475569;font-size:0.8rem;">🛡️ JobShield AI - Security Monitoring System</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html, 'html'))
        
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(config.SENDER_EMAIL, config.SENDER_PASSWORD)
        server.sendmail(config.SENDER_EMAIL, user_email, msg.as_string())
        server.quit()
        print(f"✅ Login alert email sent to {user_email}")
        return True
    except Exception as e:
        print(f"Login email failed: {e}")
        return False

# ==================== MODEL TRAINING ====================
def train_model():
    try:
        try:
            df = pd.read_excel(config.DATASET_PATH, engine='openpyxl')
        except:
            df = None
        if df is None or df.shape[0] < 10:
            for enc in ['utf-8', 'latin1', 'cp1252']:
                try:
                    df = pd.read_csv(config.DATASET_PATH, encoding=enc, engine='python', on_bad_lines='skip')
                    if df.shape[0] > 10:
                        break
                except:
                    continue
        text_cols = [c for c in ['description','company_profile','requirements','benefits','title'] if c in df.columns]
        if not text_cols:
            return None, None, 0
        df['_text'] = df[text_cols].fillna('').astype(str).agg(' '.join, axis=1).str.strip()
        df = df[df['_text'].str.len() > 10]
        label_col = next((c for c in ['fraudulent','label','fake','fraud'] if c in df.columns), df.columns[-1])
        df = df[['_text', label_col]].copy()
        df.columns = ['description', 'fraudulent']
        df['fraudulent'] = df['fraudulent'].astype(str).str.lower().str.strip()
        df['fraudulent'] = df['fraudulent'].replace(
            {'fake':1,'real':0,'genuine':0,'1':1,'0':0,'1.0':1,'0.0':0,'true':1,'false':0}
        )
        df = df[df['fraudulent'].isin([0,1])].dropna()
        df['fraudulent'] = df['fraudulent'].astype(int)
        fake = df[df['fraudulent']==1]
        real = df[df['fraudulent']==0]
        n = min(len(fake), len(real))
        df_bal = pd.concat([fake.sample(n, random_state=42), real.sample(n, random_state=42)])
        vec = TfidfVectorizer(stop_words='english', max_features=5000, min_df=1)
        X = vec.fit_transform(df_bal['description'].astype(str))
        y = df_bal['fraudulent']
        model = LogisticRegression(max_iter=1000)
        model.fit(X, y)
        # accuracy
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        accuracy = model.score(X_test, y_test)
        return model, vec, accuracy
    except Exception as e:
        print(f"Model training error: {e}")
        return None, None, 0

# ==================== TRANSLATION ====================
def translate_to_english(text):
    try:
        detected_lang = detect(text)
    except:
        detected_lang = "unknown"
    if detected_lang == 'en':
        return text, 'en'
    for Translator in [GoogleTranslator, MyMemoryTranslator]:
        try:
            r = Translator(source='auto', target='en').translate(text)
            if r and len(r.strip()) > 5 and r.strip() != text.strip():
                return r, detected_lang
        except:
            pass
    return text, detected_lang

# ==================== JOB ANALYSIS ====================
def analyze_job(job_text, model, vectorizer):
    if not job_text or model is None:
        return None
    try:
        translated, detected_lang = translate_to_english(job_text)
        trigger_keywords = {
            'urgent': '🚨 Urgent Hiring', 'immediate': '⚡ Immediate Joining',
            'work from home': '🏠 Work From Home', 'part time': '⏰ Part Time',
            'registration fee': '💰 Registration Fee', 'processing fee': '💳 Processing Fee',
            'advance payment': '💸 Advance Payment', 'lottery': '🎲 Lottery',
            'prize': '🏆 Prize', 'selected': '✅ You Are Selected',
            'congratulations': '🎉 Congratulations', 'western union': '💱 Western Union',
            'money gram': '💵 Money Gram', 'bitcoin': '₿ Bitcoin',
            'cryptocurrency': '🔷 Cryptocurrency', 'no experience': '🌟 No Experience Needed',
            'fresher': '🎓 Fresher Friendly', 'high salary': '💰 High Salary',
            'lakhs per month': '📈 Lakhs/Month', 'crore': '💎 Crore Package',
            'foreign': '🌏 Foreign Job', 'visa sponsorship': '🛂 Visa Sponsorship',
            'free visa': '🎫 Free Visa', 'air ticketing': '✈️ Air Ticketing',
            'travel free': '🧳 Free Travel', 'accommodation': '🏨 Free Accommodation',
            'food allowance': '🍛 Food Allowance', 'medical insurance': '⚕️ Medical Insurance',
            'join today': '🔜 Join Today', 'limited seats': '🎯 Limited Seats',
            'hurry up': '⏳ Hurry Up', 'last chance': '⌛ Last Chance',
            'whatsapp': '📱 WhatsApp Contact', 'telegram': '📲 Telegram Group',
            'personal email': '📧 Personal Email', 'youtube': '▶️ YouTube Channel',
            'instagram': '📸 Instagram', 'facebook': '👤 Facebook'
        }
        trigger_hits = []
        text_lower = translated.lower()
        for pattern, display in trigger_keywords.items():
            if pattern in text_lower:
                trigger_hits.append(display)
        trigger_hits = list(set(trigger_hits))[:8]
        X = vectorizer.transform([translated])
        proba = model.predict_proba(X)[0]
        score = proba[1] * 100
        trusted_keywords = ['official', 'career', 'company website', 'linkedin', 'naukri',
                            'indeed', 'glassdoor', 'आधिकारिक', 'करियर', 'वेबसाइट']
        trusted_hits = any(k in translated.lower() for k in trusted_keywords)
        threshold = 65 if detected_lang != 'en' else 50
        if trusted_hits and detected_lang != 'en' and score < 65:
            result = "REAL"
        else:
            result = "FAKE" if score >= threshold else "REAL"
        suggestions = [
            "📋 Verify company on LinkedIn and Glassdoor",
            "🔍 Check official website domain carefully",
            "📞 Call company directly using official number",
            "🚫 Never pay for job applications or training",
            "👥 Ask current/former employees on LinkedIn",
            "⚖️ Research legal complaints against company"
        ]
        if trigger_hits:
            suggestions.append(f"⚠️ Be careful: {', '.join(trigger_hits[:3])}")
        return {
            'result': result,
            'score': score,
            'suggestions': suggestions,
            'trigger_hits': trigger_hits,
            'detected_lang': detected_lang,
            'translated_text': translated
        }
    except Exception as e:
        print(f"Analysis error: {e}")
        return None

# ==================== OCR ====================
def extract_text_from_image(uploaded_file, tesseract_cmd):
    if not OCR_AVAILABLE:
        return None, "Tesseract OCR not installed. Please install from https://github.com/UB-Mannheim/tesseract/wiki"
    try:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        image = Image.open(uploaded_file)
        text = pytesseract.image_to_string(image)
        return text, None
    except Exception as e:
        return None, str(e)

# ==================== TRUSTED SITES ====================
def get_trusted_sites():
    return [
        {'name': 'LinkedIn',  'url': 'https://www.linkedin.com/jobs', 'logo': 'https://www.google.com/s2/favicons?domain=linkedin.com&sz=64'},
        {'name': 'Naukri',    'url': 'https://www.naukri.com',        'logo': 'https://www.google.com/s2/favicons?domain=naukri.com&sz=64'},
        {'name': 'Indeed',    'url': 'https://www.indeed.com',        'logo': 'https://www.google.com/s2/favicons?domain=indeed.com&sz=64'},
        {'name': 'Glassdoor', 'url': 'https://www.glassdoor.com',     'logo': 'https://www.google.com/s2/favicons?domain=glassdoor.com&sz=64'},
        {'name': 'Monster',   'url': 'https://www.monster.com',       'logo': 'https://www.google.com/s2/favicons?domain=monster.com&sz=64'},
        {'name': 'Shine',     'url': 'https://www.shine.com',         'logo': 'https://www.google.com/s2/favicons?domain=shine.com&sz=64'},
    ]

# ==================== CLEAN OCR TEXT ====================
def clean_ocr_text(text):
    artifacts = [
        'keyboard_arrowright', 'keyboard_arrowleft', 'arrow_forward',
        'arrow_back', 'arrow_upward', 'arrow_downward', 'chevron_right',
        'chevron_left', '➡️', '⬅️', '⬆️', '⬇️', '▶️', '◀️',
        'keyboard_arrow_right', 'keyboard_arrow_left',
        'keyToaid', 'Entroweight', 'keyToaid Entroweight'
    ]
    cleaned = text
    for artifact in artifacts:
        cleaned = cleaned.replace(artifact, '')
    lines = [line.strip() for line in cleaned.split('\n') if line.strip()]
    return '\n'.join(lines)

# ==================== CONTACT EMAIL ====================
def send_contact_email(user_name, user_email, user_message):
    """Send contact form message to admin"""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"📬 New Contact Message from {user_name}"
        msg['From'] = config.SENDER_EMAIL
        msg['To'] = config.ADMIN_EMAIL
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0;padding:0;background:#1a1a2e;font-family:'Inter',sans-serif;">
            <div style="max-width:600px;margin:30px auto;padding:20px;">
                <div style="background:linear-gradient(135deg,#8b5cf6,#a855f7);border-radius:20px;padding:2rem;text-align:center;">
                    <h1 style="color:white;margin:0;">🛡️ JobShield AI</h1>
                    <p style="color:rgba(255,255,255,0.9);margin:5px 0 0;">New Contact Message</p>
                </div>
                
                <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);border-radius:20px;padding:2rem;margin-top:20px;">
                    <h2 style="color:#a855f7;margin:0 0 20px;">📬 Message Details</h2>
                    
                    <div style="background:rgba(139,92,246,0.1);border-radius:15px;padding:1.5rem;">
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>👤 Name:</strong> {user_name}</p>
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>📧 Email:</strong> {user_email}</p>
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>⏰ Time:</strong> {current_time}</p>
                        <p style="color:#e2e8f0;margin:10px 0;"><strong>💬 Message:</strong></p>
                        <p style="color:#94a3b8;margin:10px 0;background:rgba(0,0,0,0.2);padding:1rem;border-radius:10px;">{user_message}</p>
                    </div>
                </div>
                
                <div style="text-align:center;margin-top:20px;">
                    <p style="color:#475569;font-size:0.8rem;">🛡️ JobShield AI - Contact Form</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html, 'html'))
        
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(config.SENDER_EMAIL, config.SENDER_PASSWORD)
        server.sendmail(config.SENDER_EMAIL, config.ADMIN_EMAIL, msg.as_string())
        server.quit()
        print(f"✅ Contact email sent to admin from {user_email}")
        return True
    except Exception as e:
        print(f"Contact email failed: {e}")
        return False