import os

# ==================== EMAIL CONFIG ====================
SENDER_EMAIL = "project192003@gmail.com"
SENDER_PASSWORD = REMOVED"  "          
ADMIN_EMAIL = "project192003@gmail.com"

# ==================== FILE PATHS ====================
USERS_FILE = "users.json"
HISTORY_FILE = "scan_history.json"
ACTIVITY_FILE = "user_activity.json"

# Dataset path - auto detect
if os.path.exists("fake_job.csv"):
    DATASET_PATH = "fake_job.csv"
elif os.path.exists(r"C:\Users\Lenovo\Desktop\AI fake job\fake_job.csv"):
    DATASET_PATH = r"C:\Users\Lenovo\Desktop\AI fake job\fake_job.csv"
else:
    DATASET_PATH = "fake_job.csv"   # fallback

# ==================== TESSERACT PATH (if OCR needed) ====================
TESSERACT_CMD = r'C:\Program Files\Tesseract-OCR\tesseract.exe'