import io
import os
import zipfile
import re
import base64
from datetime import datetime, timedelta

import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib.pyplot as plt
import pandas as pd
from bs4 import BeautifulSoup
import streamlit as st
import streamlit.components.v1 as components
import time
from PIL import Image, ImageOps

# --- GitHub Integration ---
from github import Github

# --- Selenium Imports for University Portal ---
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

# ==========================================
# 1. STREAMLIT CONFIGURATION & THEME STYLING
# ==========================================
st.set_page_config(page_title="Dynamic Timetable Solver", layout="wide")

st.markdown("""
    <style>
        /* Import Tajawal from Google Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700&display=swap');

        /* Apply Tajawal globally to standard text elements and tables */
        h1, h2, h3, h4, h5, h6, p, label, table, th, td {
            font-family: 'Tajawal', sans-serif !important;
        }

        /* Target sidebar text containers and widgets explicitly so subject names use Tajawal */
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"], 
        [data-testid="stSidebar"] label, 
        [data-testid="stSidebar"] div[data-baseweb="select"] span {
            font-family: 'Tajawal', sans-serif !important;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown(
"""
<style>
    /* Hide Streamlit elements */
    .stCaption {display: none;}
    [data-testid="stTickBar"], [data-testid="stTickBarMin"], [data-testid="stTickBarMax"], 
    div[data-baseweb="tooltip"], div[role="tooltip"], div[data-testid="stThumbValue"] {
        display: none !important; opacity: 0 !important; visibility: hidden !important;
    }

    /* Base theme */
    .stApp { background-color: #000000; color: #ffffff; }
    div.block-container { padding: 3.5rem 1.5rem 1.5rem 1.5rem !important; }
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] { gap: 0.3rem !important; }

    /* =========================================
       1,000,000% EXACT HTML PAGINATOR
       ========================================= */

    #my-paginator { display: none !important; }

    /* 1. Main Black Wrapper Container */
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] {
        background-color: #000000 !important;
        padding: 12px 16px !important;
        border-top: 1px solid #1a1a1a !important;
        border-bottom: 1px solid #1a1a1a !important;
        align-items: center !important;
    }

    /* 2. Scrollable Row */
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) > div > div[data-testid="stVerticalBlock"] {
        display: flex !important;
        flex-direction: row !important; 
        overflow-x: auto !important;
        scroll-behavior: smooth !important;
        gap: 8px !important;
        padding: 4px 0 !important;
        flex-wrap: nowrap !important;
        -ms-overflow-style: none !important;
        scrollbar-width: none !important;
    }
    
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) > div > div[data-testid="stVerticalBlock"]::-webkit-scrollbar {
        display: none !important;
    }

    /* 3. ANTI-SQUISH: Lock each button's parent container to EXACTLY 44px */
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) > div > div[data-testid="stVerticalBlock"] > div.element-container {
        flex: 0 0 44px !important; 
        width: 44px !important;
        min-width: 44px !important;
        max-width: 44px !important;
        display: block !important;
    }

    /* 4. The Option Button Square (KILL STREAMLIT'S FLEXBOX) */
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) button {
        background-color: #1f1f1f !important;
        border: 1px solid #333333 !important;
        border-radius: 6px !important;
        width: 44px !important;
        height: 44px !important;
        min-width: 44px !important;
        max-width: 44px !important;
        padding: 0 !important;
        margin: 0 !important;
        display: block !important; /* <--- REMOVES FLEXBOX SQUISH */
        text-align: center !important;
        box-shadow: none !important;
        transition: all 0.2s ease !important;
    }

    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) button:hover {
        background-color: #2a2a2a !important;
        border-color: #555555 !important;
    }

    /* 5. THE TEXT FIX: Old-School Block Centering */
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) button > div,
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) button p {
        display: block !important;
        width: 100% !important;
        height: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 42px !important; /* Centers text vertically exactly inside the 44px box */
        color: #e0e0e0 !important;
        font-size: 14px !important;
        font-weight: 400 !important;
        font-variant-numeric: tabular-nums !important;
        white-space: nowrap !important; /* FORBIDS STACKING */
        word-break: keep-all !important;
        letter-spacing: 0px !important;
    }

    /* 6. Active State (Vibrant Green) */
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) button[kind="primary"] {
        border: 2px solid #75d466 !important;
        background-color: #1a2218 !important;
    }
    
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) button[kind="primary"] p {
        color: #ffffff !important;
        font-weight: 600 !important;
    }

    /* 7. Navigation Arrows */
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(1) button,
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(3) button {
        background-color: transparent !important;
        border: none !important;
        color: #6b6b6b !important;
        box-shadow: none !important;
        padding: 0 !important;
        display: block !important;
        line-height: 42px !important; /* Perfectly align arrows with the text */
        text-align: center !important;
    }
    
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(1) button:hover,
    div.element-container:has(#my-paginator) + div.element-container > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(3) button:hover {
        opacity: 0.7 !important;
        background-color: transparent !important;
    }
</style>    
""",
    unsafe_allow_html=True,
)

st.title("DYNAMIC TIMETABLE GENERATOR")

# ==========================================
# 2. INITIALIZE SESSION STATES
# ==========================================
if "live_html_data" not in st.session_state:
    st.session_state.live_html_data = None
if "waiting_for_captcha" not in st.session_state:
    st.session_state.waiting_for_captcha = False
if "sso_logged_in" not in st.session_state:
    st.session_state.sso_logged_in = False
if "portal_user" not in st.session_state:
    st.session_state.portal_user = ""
if "live_driver" not in st.session_state:
    st.session_state.live_driver = None
if "captcha_img_bytes" not in st.session_state:
    st.session_state.captcha_img_bytes = None
if "sync_notice" not in st.session_state:
    st.session_state.sync_notice = None
if "auto_sync_enabled" not in st.session_state:
    st.session_state.auto_sync_enabled = False
if "last_auto_check" not in st.session_state:
    st.session_state.last_auto_check = ""


# ==========================================
# 3. GET SYNC TIME FOR UI
# ==========================================
html_content = ""
if st.session_state.get("live_html_data"):
    html_content = st.session_state.live_html_data
elif os.path.exists("data.html"):
    with open("data.html", "r", encoding="utf-8") as f:
        html_content = f.read()

time_match = re.search(r"<!-- SYNC_TIME: (.*?) -->", html_content)
updated_str = time_match.group(1) if time_match else "No data file found"

# Display Last Update on the Main Page
st.markdown(
    f"<p style='color: #a0a0a0; font-size: 15px; margin-top: -5px; margin-bottom: 10px;'>"
    f"<b>LAST UPDATE:</b> {updated_str}"
    f"</p>",
    unsafe_allow_html=True,
)

# CAPTCHA CSS INJECTION (Inverted & Background Removed)
captcha_b64 = ""
if st.session_state.get("captcha_img_bytes"):
    try:
        image_stream = io.BytesIO(st.session_state.captcha_img_bytes)
        img = Image.open(image_stream).convert("RGB")
        # Invert colors (White background becomes black, dark text becomes bright)
        inverted_img = ImageOps.invert(img)
        rgba_img = inverted_img.convert("RGBA")
        data = rgba_img.getdata()

        new_data = []
        for item in data:
            # Turn the new black background transparent
            if item[0] < 60 and item[1] < 60 and item[2] < 60:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)

        rgba_img.putdata(new_data)
        buffered = io.BytesIO()
        rgba_img.save(buffered, format="PNG")
        captcha_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
    except Exception:
        captcha_b64 = base64.b64encode(st.session_state.captcha_img_bytes).decode("utf-8")


st.markdown(
    f"""
    <style>
        .stCaption {{display: none;}}
        
        /* 4-Color Theme: Black, Dark Gray, Light Gray, White */
        .stApp {{
            background-color: #000000;
            color: #ffffff;
        }}

        h1 {{
            font-size: clamp(1.2rem, 2.5vw, 2.2rem) !important;
            white-space: nowrap !important;
            color: #ffffff !important;
        }}

        .nav-row {{
            display: flex;
            flex-direction: row;
            align-items: center;
            width: 100%;
            gap: 8px;
            margin-bottom: 15px;
        }}
        .nav-row > div:nth-child(1),
        .nav-row > div:nth-child(3) {{
            flex: 0 0 50px !important;
        }}
        .nav-row > div:nth-child(2) {{
            flex: 1 1 auto !important;
        }}

        .center-download {{
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            width: 100%;
            margin-top: 20px;
            text-align: center;
        }}
        
        /* UI TIGHTENING CSS (Squish Elements in Card) */
        [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {{
            padding: 0.2rem 0.8rem 0.2rem 0.8rem !important; 
            background-color: #1a1a1a !important;
            border-radius: 8px !important;
            border: 1px solid #2a2a2a !important;
            margin-bottom: 12px !important;
        }}
        
        /* Pull the button closer to the header text */
        [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] div[data-testid="stMarkdownContainer"] {{
            margin-bottom: -10px !important;
        }}

        [data-testid="stSidebar"] div[data-testid="stTextInput"] {{
            border: 1px solid #777777 !important; 
            border-radius: 6px !important;
            background-color: #1a1a1a !important;
            overflow: hidden !important; 
            margin-bottom: 0px !important; 
        }}
        
        /* NUCLEAR CSS: DESTROY TOOLTIPS & TICK BARS */
        [data-testid="stTickBar"], 
        [data-testid="stTickBarMin"], 
        [data-testid="stTickBarMax"] {{
            display: none !important;
            opacity: 0 !important;
            visibility: hidden !important;
        }}

        div[data-baseweb="tooltip"], 
        div[role="tooltip"],
        div[data-testid="stThumbValue"] {{
            display: none !important;
            opacity: 0 !important;
            visibility: hidden !important;
        }}

        div[data-baseweb="slider"] div[role="slider"] {{
            background-color: #ff4d4d !important;
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
        }}
        
        div[data-baseweb="slider"][aria-disabled="true"] div[role="slider"] {{
            background-color: #555555 !important;
        }}

        [data-testid="stHorizontalBlock"] {{
            align-items: center !important;
        }}

        /* CAPTCHA INJECTION & FORM STYLING */
        [data-testid="stSidebar"] input[aria-label^="CAPTCHA"] {{
            background-image: url("data:image/png;base64,{captcha_b64}") !important;
            background-position: right 6px center !important;
            background-size: 106px 34px !important;
            background-repeat: no-repeat !important;
            padding-right: 120px !important; 
        }}
        
        [data-testid="stSidebar"] div[data-testid="stTextInput"]:focus-within {{
            border: 1px solid #ff4b4b !important;
            box-shadow: 0 0 0 1px #ff4b4b !important;
        }}

        [data-testid="stSidebar"] div[data-testid="stTextInput"] div[data-baseweb="input"],
        [data-testid="stSidebar"] div[data-testid="stTextInput"] div[data-baseweb="base-input"],
        [data-testid="stSidebar"] div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within,
        [data-testid="stSidebar"] div[data-testid="stTextInput"] div[data-baseweb="base-input"]:focus-within,
        [data-testid="stSidebar"] div[data-testid="stTextInput"] div[data-baseweb="input"]:focus,
        [data-testid="stSidebar"] div[data-testid="stTextInput"] div[data-baseweb="base-input"]:focus {{
            border: none !important;
            background-color: transparent !important;
            box-shadow: none !important;
            outline: none !important;
            border-radius: 0px !important; 
        }}

        [data-testid="stSidebar"] [data-testid="stTextInput"] input {{
            color: #ffffff !important;
            background-color: transparent !important; 
            height: 44px !important; 
            padding: 10px 12px !important;
            font-size: 15px !important;
            border: none !important; 
            outline: none !important;
            box-shadow: none !important;
        }}

        [data-testid="stSidebar"] [data-testid="stTextInput"] input::placeholder {{
            color: #888888 !important; 
        }}

        [data-testid="stSidebar"] [data-testid="stTextInput"] div[role="button"] {{
            background-color: transparent !important;
        }}
        
        [data-testid="stForm"] {{
            border: none !important;
            padding: 0 !important;
            margin-top: 0px !important; 
            background-color: transparent !important;
        }}

        [data-testid="stSidebar"] [data-testid="InputInstructions"], 
        [data-testid="stSidebar"] div[data-testid="stFormSubmitInstructions"] {{
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            height: 0 !important;
            width: 0 !important;
        }}
        
        [data-testid="stSidebar"] button[kind="primary"] {{
            background-color: #ff4b4b !important; 
            border: none !important;
            color: #ffffff !important;
            font-weight: bold !important;
            font-size: 16px !important;
            border-radius: 6px !important;
            padding: 12px !important;
            margin-top: 4px !important;
        }}
        [data-testid="stSidebar"] button[kind="primary"]:hover {{
            background-color: #ff3333 !important;
        }}
        [data-testid="stSidebarUserContent"] {{
            padding-top: 0rem !important; 
        }}
        [data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {{
            gap: 0.4rem !important; 
        }}
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {{
            margin-top: 0 !important;
            margin-bottom: 0 !important;
            padding-top: 0 !important;
            padding-bottom: 0 !important;
            line-height: 1.3 !important;
        }}

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {{
            margin-top: 0 !important;
            margin-bottom: 0 !important;
            padding-top: 0 !important;
            padding-bottom: 16px !important;
            line-height: 1.3 !important;
        }}

        /* FIX SPINNER ALIGNMENT */
        [data-testid="stSpinner"] {{
            align-items: center !important;
            margin-top: 10px !important;
        }}
        
        [data-testid="stSpinner"] div[data-testid="stMarkdownContainer"] {{
            margin: 0 !important;
            padding: 0 !important;
            display: flex !important;
            align-items: center !important;
        }}
        
        [data-testid="stSpinner"] p {{
            margin: 0 !important;
            padding: 0 !important;
        }}
        
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# 4. FUNCTIONS LOGIC
# ==========================================
import threading


class SSOSessionExpiredError(Exception):
    pass


@st.cache_resource
def _get_portal_manager():
    return {
        "lock": threading.Lock(),
        "driver": None,
        "sso_logged_in": False,
        "portal_user": "",
        "auto_sync_enabled": False,
        "is_syncing": False,
        "last_sync_ts": 0.0,
        "last_check_str": "",
        "last_status": "",
        "last_error": "",
        "latest_live_html": None,
        "latest_enrolled_html": None,
        "latest_auto_enrolled": "",
        "sync_count": 0,
        "session_expired": False,
        "github_token": None,
        "github_repo": None,
        "stop_event": None,
        "worker_thread": None,
    }


def is_driver_alive(driver):
    if driver is None:
        return False
    try:
        _ = driver.current_url
        return True
    except Exception:
        return False


def _stop_worker_thread(mgr):
    stop_ev = mgr.get("stop_event")
    if stop_ev is not None:
        stop_ev.set()
    mgr["stop_event"] = None
    mgr["worker_thread"] = None


def close_portal_session():
    mgr = _get_portal_manager()
    _stop_worker_thread(mgr)

    with mgr["lock"]:
        for drv in (mgr.get("driver"), st.session_state.get("live_driver")):
            if drv is not None:
                try:
                    drv.quit()
                except Exception:
                    pass
        mgr["driver"] = None
        mgr["sso_logged_in"] = False
        mgr["portal_user"] = ""
        mgr["auto_sync_enabled"] = False
        mgr["is_syncing"] = False
        mgr["last_status"] = ""
        mgr["last_error"] = ""
        mgr["session_expired"] = False

    st.session_state.live_driver = None
    st.session_state.waiting_for_captcha = False
    st.session_state.captcha_img_bytes = None
    st.session_state.auto_sync_toggle = False


def init_browser_and_get_captcha():
    close_portal_session()

    options = Options()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

    options.binary_location = "/usr/bin/chromium"
    service = Service("/usr/bin/chromedriver")

    driver = webdriver.Chrome(service=service, options=options)
    driver.set_page_load_timeout(30)

    try:
        driver.get("https://sso.iu.edu.sa")
        time.sleep(2)

        try:
            uni_login_btn = driver.find_element(By.XPATH, "//*[contains(text(), 'الجامعي') or contains(text(), 'Employee')]")
            if uni_login_btn.is_displayed():
                driver.execute_script("arguments[0].click();", uni_login_btn)
                time.sleep(1)
        except Exception:
            pass

        try:
            captcha_img_element = driver.find_element(By.XPATH, "//img[contains(translate(@src, 'CAPTCHA', 'captcha'), 'captcha')]")
        except Exception:
            captcha_img_element = driver.find_element(By.XPATH, "(//form//img)[last()]")

        img_bytes = captcha_img_element.screenshot_as_png

        st.session_state.live_driver = driver
        st.session_state.captcha_img_bytes = img_bytes
        st.session_state.waiting_for_captcha = True

    except Exception as e:
        driver.quit()
        raise Exception(f"Failed to initialize login page. {str(e)}")


def _scrape_with_driver(driver, username):
    if not is_driver_alive(driver):
        raise SSOSessionExpiredError("Browser session closed. Please login again.")

    expired = False
    try:
        ksa_time = datetime.utcnow() + timedelta(hours=3)
        time_str = ksa_time.strftime("%d/%m/%Y at %I:%M %p")

        driver.get("https://cas.iu.edu.sa/cas/eregister")

        def _eregister_or_login_loaded(drv):
            url = drv.current_url.lower()
            if "homeindex.faces" in url:
                return "eregister"
            if "sso.iu.edu.sa" in url and "dashboard" not in url:
                if (
                    drv.find_elements(By.XPATH, "//input[@type='password']")
                    or drv.find_elements(By.XPATH, "//*[contains(text(), 'الجامعي') or contains(text(), 'Employee')]")
                ):
                    return "login_required"
            return False

        landing_state = WebDriverWait(driver, 35).until(_eregister_or_login_loaded)
        if landing_state == "login_required":
            expired = True
            raise SSOSessionExpiredError("SSO session expired. Please login again.")

        # 1. Scrape Enrolled Courses
        electronic_reg_menu = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//a[contains(., 'التسجيل الإلكتروني') or contains(., 'Electronic')]"))
        )
        driver.execute_script("arguments[0].click();", electronic_reg_menu)

        enrolled_menu = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//a[contains(., 'المقررات المسجلة')]"))
        )
        driver.execute_script("arguments[0].click();", enrolled_menu)

        try:
            WebDriverWait(driver, 4).until(
                lambda d: any(
                    len(tr.find_elements(By.XPATH, "./td")) >= 4
                    for tr in d.find_elements(By.CSS_SELECTOR, "tr.ROW1, tr.ROW2")
                )
            )
            time.sleep(0.4)
        except Exception:
            time.sleep(1.0)

        soup_enrolled = BeautifulSoup(driver.page_source, "html.parser")

        enrolled_tbody = None
        for tbody in reversed(soup_enrolled.find_all("tbody")):
            if tbody.find(id=lambda x: x and "dataTblMessages" in x):
                continue
            direct_rows = tbody.find_all("tr", recursive=False)
            if any(
                tr.has_attr("class")
                and any(c in ["ROW1", "ROW2"] for c in tr["class"])
                and len(tr.find_all("td", recursive=False)) >= 4
                for tr in direct_rows
            ):
                enrolled_tbody = tbody
                break

        enrolled_ids = []
        if enrolled_tbody:
            for tr in enrolled_tbody.find_all("tr", class_=lambda c: c in ["ROW1", "ROW2"], recursive=False):
                cols = tr.find_all("td", recursive=False)
                if len(cols) >= 4:
                    shuba = cols[3].text.strip()
                    if shuba.isdigit():
                        enrolled_ids.append(shuba)

        enrolled_str = ", ".join(enrolled_ids)
        raw_enrolled_html = f"<!-- SYNC_TIME: {time_str} -->\n" + str(enrolled_tbody) if enrolled_tbody else f"<!-- SYNC_TIME: {time_str} -->\n<tbody></tbody>"

        # 2. Scrape Offered Courses (Course Plan)
        electronic_reg_menu = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, "//a[contains(., 'التسجيل الإلكتروني') or contains(., 'Electronic')]"))
        )
        driver.execute_script("arguments[0].click();", electronic_reg_menu)

        course_plan_menu = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//a[contains(., 'المقررات المطروحة وفق الخطة') or contains(., 'Course')]"))
        )
        driver.execute_script("arguments[0].click();", course_plan_menu)

        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[id$=':section']"))
            )
            time.sleep(0.5)
        except Exception:
            time.sleep(2.5)

        soup = BeautifulSoup(driver.page_source, "html.parser")

        for msg_el in soup.find_all(id=lambda x: x and "dataTblMessages" in x):
            if msg_el.parent is None:
                continue
            msg_table = msg_el.find_parent("table")
            if msg_table and not msg_table.find("input", id=lambda x: x and x.endswith(":section")):
                msg_table.decompose()

        target_tbody = None

        section_input_tag = soup.find("input", id=lambda x: x and x.endswith(":section"))
        if section_input_tag:
            for parent_tbody in section_input_tag.find_parents("tbody"):
                direct_rows = parent_tbody.find_all("tr", recursive=False)
                if any(len(tr.find_all("td", recursive=False)) >= 7 for tr in direct_rows):
                    target_tbody = parent_tbody
                    break

        if target_tbody is None:
            for tbody in reversed(soup.find_all("tbody")):
                direct_rows = tbody.find_all("tr", recursive=False)
                if any(len(tr.find_all("td", recursive=False)) >= 7 for tr in direct_rows):
                    target_tbody = tbody
                    break

        if target_tbody is None:
            driver.save_screenshot("error_screenshot.png")
            raise Exception("Could not find the main timetable <tbody>.")

        final_html = f"<!-- SYNC_TIME: {time_str} -->\n<!-- STUDENT_ID: {username} -->\n" + str(target_tbody)
        return final_html, raw_enrolled_html, enrolled_str

    finally:
        if not expired and is_driver_alive(driver):
            try:
                driver.get("https://sso.iu.edu.sa")
            except Exception:
                pass


def parse_html_to_dataframe(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    extracted_rows = []

    rows = soup.find_all("tr")
    for row in rows:
        cols = row.find_all("td", recursive=False)
        if not cols or len(cols) < 7:
            continue

        instructor_input = cols[6].find(
            "input", id=lambda x: x and x.endswith(":instructor")
        )
        section_input = cols[6].find(
            "input", id=lambda x: x and x.endswith(":section")
        )

        if not instructor_input and not section_input:
            continue

        code = cols[0].text.strip()
        name = cols[1].text.strip()
        course_id = cols[2].text.strip()
        status = cols[5].text.strip()

        raw_instructor = (
            instructor_input["value"].strip() if instructor_input else ""
        )
        raw_section = section_input["value"].strip() if section_input else ""

        teacher = "TBD" if "لم يحدد" in raw_instructor else raw_instructor

        venue_list = []
        hall = ""

        if "@t" in raw_section and "@r" in raw_section:
            sessions = raw_section.split("@n")
            for session in sessions:
                session = session.strip()
                if not session:
                    continue

                parts = session.split("@t")
                days = parts[0].strip().split()
                time_and_room = parts[1].split("@r")
                time_str = time_and_room[0].strip()
                room = time_and_room[1].strip()

                start_time = time_str.split("-")[0].strip()
                try:
                    raw_hour = int(start_time.split(":")[0].strip())
                    if "م" in start_time and raw_hour != 12:
                        raw_hour += 12
                    elif "ص" in start_time and raw_hour == 12:
                        raw_hour = 0
                    hour = f"{raw_hour:02d}"
                except ValueError:
                    hour = time_str.split(":")[0].strip()

                for day in days:
                    venue_list.append(f"{day}- {hour}")

                if not hall:
                    hall = f"SHR {room}"

        venue_list.sort()
        venue_final = ", ".join(venue_list)
        if venue_final:
            venue_final = f"{venue_final}"

        extracted_rows.append({
            "CODE": code,
            "NAME": name,
            "ID": int(course_id) if course_id.isdigit() else course_id,
            "HALL": hall,
            "VENUE": venue_final,
            "TEACHER": teacher,
            "STATUS": status,
        })

    return pd.DataFrame(extracted_rows)


def push_to_github(repo, file_path, content, commit_message):
    try:
        contents = repo.get_contents(file_path)
        repo.update_file(contents.path, commit_message, content, contents.sha)
    except Exception:
        repo.create_file(file_path, commit_message, content)


def _strip_sync_time(html_str):
    return re.sub(r"<!--\s*SYNC_TIME:.*?-->\s*", "", html_str or "").strip()


def _save_and_push_worker_data(
    mgr, raw_live_html, raw_enrolled_html, auto_enrolled, student_id, only_push_if_changed=False
):
    if parse_html_to_dataframe(raw_live_html).empty:
        raise Exception("Scraped table had no valid courses. Existing data.html was not overwritten.")

    prev_live_html = mgr.get("latest_live_html") or ""
    if not prev_live_html and os.path.exists("data.html"):
        with open("data.html", "r", encoding="utf-8") as f:
            prev_live_html = f.read()

    prev_enrolled_html = ""
    if os.path.exists("enrolled.html"):
        with open("enrolled.html", "r", encoding="utf-8") as f:
            prev_enrolled_html = f.read()

    enrolled_to_save = f"<!-- STUDENT_ID: {student_id} -->\n{raw_enrolled_html}"

    data_changed = (
        _strip_sync_time(raw_live_html) != _strip_sync_time(prev_live_html)
        or _strip_sync_time(enrolled_to_save) != _strip_sync_time(prev_enrolled_html)
    )

    # Atomic local writes so active UI tabs never read a half-written file
    with open("data.html.tmp", "w", encoding="utf-8") as f:
        f.write(raw_live_html)
    os.replace("data.html.tmp", "data.html")

    with open("enrolled.html.tmp", "w", encoding="utf-8") as f:
        f.write(enrolled_to_save)
    os.replace("enrolled.html.tmp", "enrolled.html")

    ksa_now = (datetime.utcnow() + timedelta(hours=3)).strftime("%I:%M:%S %p")
    mgr["latest_live_html"] = raw_live_html
    mgr["latest_enrolled_html"] = enrolled_to_save
    mgr["latest_auto_enrolled"] = auto_enrolled
    mgr["last_sync_ts"] = time.time()
    mgr["last_check_str"] = ksa_now
    mgr["last_error"] = ""
    mgr["sync_count"] += 1

    if os.path.exists("error_screenshot.png"):
        os.remove("error_screenshot.png")

    if only_push_if_changed and not data_changed:
        mgr["last_status"] = "no seat changes"
        return ("info", "Checked — no seat changes.")

    if mgr.get("github_token") and mgr.get("github_repo"):
        try:
            g = Github(mgr["github_token"])
            repo = g.get_repo(mgr["github_repo"])
            push_to_github(repo, "data.html", raw_live_html, "Bot synced timetable <tbody>")
            push_to_github(repo, "enrolled.html", enrolled_to_save, "Bot synced enrolled classes <tbody>")
            mgr["last_status"] = "updated & pushed to GitHub"
            return ("success", "✅ Synced and pushed to GitHub!")
        except Exception as github_e:
            mgr["last_status"] = "saved locally (GitHub push failed)"
            return ("warning", f"Saved locally, but GitHub push failed: {github_e}")
    else:
        mgr["last_status"] = "saved locally"
        return ("success", "✅ Saved locally (GitHub secrets not configured).")


def _run_locked_sync(mgr, only_push_if_changed=False):
    with mgr["lock"]:
        if not mgr["sso_logged_in"] or not is_driver_alive(mgr.get("driver")):
            mgr["sso_logged_in"] = False
            mgr["auto_sync_enabled"] = False
            mgr["session_expired"] = True
            raise SSOSessionExpiredError("SSO session expired. Please login again.")

        mgr["is_syncing"] = True
        try:
            raw_live_html, raw_enrolled_html, auto_enrolled = _scrape_with_driver(
                mgr["driver"], mgr["portal_user"]
            )
            return _save_and_push_worker_data(
                mgr,
                raw_live_html,
                raw_enrolled_html,
                auto_enrolled,
                mgr["portal_user"],
                only_push_if_changed=only_push_if_changed,
            )
        except SSOSessionExpiredError:
            try:
                if mgr.get("driver"):
                    mgr["driver"].quit()
            except Exception:
                pass
            mgr["driver"] = None
            mgr["sso_logged_in"] = False
            mgr["auto_sync_enabled"] = False
            mgr["session_expired"] = True
            raise
        finally:
            mgr["is_syncing"] = False


def _ensure_auto_sync_thread_running(mgr):
    existing = mgr.get("worker_thread")
    if existing is not None and existing.is_alive():
        return

    stop_event = threading.Event()
    mgr["stop_event"] = stop_event

    def _worker_loop():
        while not stop_event.is_set():
            if not mgr["sso_logged_in"]:
                break

            if mgr["auto_sync_enabled"] and (time.time() - mgr["last_sync_ts"] >= 60):
                try:
                    _run_locked_sync(mgr, only_push_if_changed=True)
                except SSOSessionExpiredError:
                    break
                except Exception as e:
                    mgr["last_error"] = str(e)
                    mgr["last_sync_ts"] = time.time()
                    mgr["last_check_str"] = (
                        datetime.utcnow() + timedelta(hours=3)
                    ).strftime("%I:%M:%S %p")

            # Wake every second so logout/toggle changes take effect immediately
            stop_event.wait(1.0)

    t = threading.Thread(target=_worker_loop, daemon=True)
    mgr["worker_thread"] = t
    t.start()


def login_sso_with_captcha(username, password, captcha_val):
    driver = st.session_state.live_driver
    if not is_driver_alive(driver):
        close_portal_session()
        raise Exception("Browser session expired before login. Please click Login again.")

    try:
        text_inputs = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.XPATH, "//input[@type='text' and not(@type='hidden')]"))
        )
        user_field = text_inputs[0]
        captcha_input = text_inputs[-1]
        pass_field = driver.find_element(By.XPATH, "//input[@type='password']")

        user_field.clear()
        user_field.send_keys(username)
        pass_field.clear()
        pass_field.send_keys(password)
        captcha_input.clear()
        captcha_input.send_keys(captcha_val)

        time.sleep(0.5)
        captcha_input.send_keys(Keys.RETURN)

        try:
            WebDriverWait(driver, 15).until(EC.url_contains("Dashboard"))
        except Exception:
            driver.save_screenshot("error_screenshot.png")
            raise Exception("Login rejected! Please check your Student ID, Password, or CAPTCHA.")

        mgr = _get_portal_manager()
        with mgr["lock"]:
            mgr["driver"] = driver
            mgr["portal_user"] = username
            mgr["sso_logged_in"] = True
            mgr["auto_sync_enabled"] = True
            mgr["session_expired"] = False
            mgr["last_error"] = ""
            mgr["github_token"] = st.secrets["GITHUB_TOKEN"] if "GITHUB_TOKEN" in st.secrets else None
            mgr["github_repo"] = st.secrets["GITHUB_REPO"] if "GITHUB_REPO" in st.secrets else None

        st.session_state.waiting_for_captcha = False
        st.session_state.captcha_img_bytes = None
        st.session_state.auto_sync_toggle = True

    except Exception:
        close_portal_session()
        raise


@st.fragment(run_every=5)
def _render_auto_sync_status():
    mgr = _get_portal_manager()

    if not mgr["sso_logged_in"]:
        if mgr["session_expired"]:
            mgr["session_expired"] = False
            st.session_state.sync_notice = ("warning", "⚠️ SSO session expired. Please login again.")
            st.rerun(scope="app")
        return

    # Refresh the entire app (including LAST UPDATE & tables) whenever the background thread completes a sync
    if mgr["sync_count"] > st.session_state.get("seen_sync_count", 0):
        st.session_state.seen_sync_count = mgr["sync_count"]
        if mgr["latest_live_html"]:
            st.session_state.live_html_data = mgr["latest_live_html"]
        st.session_state.auto_enrolled = mgr["latest_auto_enrolled"]
        st.rerun(scope="app")

    if mgr["is_syncing"]:
        st.markdown(
            "<p style='color: #f5c542; font-size: 12px; padding-bottom: 10px;'>"
            "🔄 Auto-syncing from eRegister right now..."
            "</p>",
            unsafe_allow_html=True,
        )
    elif mgr["auto_sync_enabled"]:
        secs_left = max(0, int(60 - (time.time() - mgr["last_sync_ts"])))
        last_chk = mgr["last_check_str"] or "just now"
        status_note = f" ({mgr['last_status']})" if mgr["last_status"] else ""
        err_html = (
            f"<br><span style='color:#ff6b6b;'>⚠️ {mgr['last_error']}</span>"
            if mgr["last_error"]
            else ""
        )
        st.markdown(
            f"<p style='color: #a0a0a0; font-size: 12px; padding-bottom: 10px;'>"
            f"⏱️ Last check: <b>{last_chk}</b> • Next in ~{secs_left}s{status_note}{err_html}"
            f"</p>",
            unsafe_allow_html=True,
        )


# ==========================================
# 5. SIDEBAR - FETCH PORTAL DATA (CONTAINER)
# ==========================================
mgr = _get_portal_manager()

if "sync_notice" not in st.session_state:
    st.session_state.sync_notice = None
if "seen_sync_count" not in st.session_state:
    st.session_state.seen_sync_count = mgr["sync_count"]
if "auto_sync_toggle" not in st.session_state:
    st.session_state.auto_sync_toggle = mgr["auto_sync_enabled"]

# Pull latest background-synced HTML into this browser tab if behind
if mgr["latest_live_html"] and mgr["sync_count"] > st.session_state.seen_sync_count:
    st.session_state.seen_sync_count = mgr["sync_count"]
    st.session_state.live_html_data = mgr["latest_live_html"]
    st.session_state.auto_enrolled = mgr["latest_auto_enrolled"]


def _on_auto_sync_toggle_change():
    m = _get_portal_manager()
    m["auto_sync_enabled"] = bool(st.session_state.get("auto_sync_toggle", False))
    if m["auto_sync_enabled"] and m["sso_logged_in"]:
        _ensure_auto_sync_thread_running(m)


with st.sidebar.container(border=True):
    st.markdown("### 🌐 Sync Data From Portal")

    if st.session_state.get("sync_notice"):
        notice_type, notice_msg = st.session_state.sync_notice
        if notice_type == "success":
            st.success(notice_msg)
        elif notice_type == "warning":
            st.warning(notice_msg)
        else:
            st.error(notice_msg)
        st.session_state.sync_notice = None

    # Auto-clean if Chromium closed/crashed while idle
    if mgr["sso_logged_in"] and not mgr["is_syncing"] and not is_driver_alive(mgr.get("driver")):
        close_portal_session()

    # --- PHASE 3: SSO Parked & Active (Background 1-Min Auto-Sync + 1-Click Sync) ---
    if mgr["sso_logged_in"]:
        if mgr["auto_sync_enabled"]:
            _ensure_auto_sync_thread_running(mgr)

        st.markdown(
            f"<p style='color: #75d466; font-size: 13px; padding-bottom: 12px;'>"
            f"🟢 SSO Connected ({mgr['portal_user']}) — Auto-Sync Ready"
            f"</p>",
            unsafe_allow_html=True,
        )

        st.toggle(
            "⏱️ Auto-Sync every 1 min",
            key="auto_sync_toggle",
            on_change=_on_auto_sync_toggle_change,
        )

        _render_auto_sync_status()

        if st.button("⚡ Sync Now (1-Click)", type="primary", use_container_width=True):
            with st.spinner("Quick syncing from eRegister..."):
                try:
                    notice_type, notice_msg = _run_locked_sync(mgr, only_push_if_changed=False)
                    st.session_state.seen_sync_count = mgr["sync_count"]
                    st.session_state.live_html_data = mgr["latest_live_html"]
                    st.session_state.auto_enrolled = mgr["latest_auto_enrolled"]
                    st.session_state.sync_notice = (notice_type, notice_msg)
                    st.rerun()
                except SSOSessionExpiredError as exp_e:
                    st.session_state.sync_notice = ("warning", f"⚠️ {exp_e}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Quick sync failed: {e}")

        if st.button("Logout / Close Browser", use_container_width=True):
            close_portal_session()
            st.rerun()

    # --- PHASE 1: Fetch Captcha Session ---
    elif not st.session_state.waiting_for_captcha:
        if st.button("Login And Scrap Data from Portal", use_container_width=True):
            if os.path.exists("error_screenshot.png"):
                os.remove("error_screenshot.png")

            with st.spinner("Connecting to sso.iu.edu.sa"):
                try:
                    init_browser_and_get_captcha()
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    # --- PHASE 2: The UI Form ---
    else:
        if st.session_state.get("captcha_img_bytes"):
            try:
                image_stream = io.BytesIO(st.session_state.captcha_img_bytes)
                img = Image.open(image_stream).convert("RGB")
                inverted_img = ImageOps.invert(img)
                rgba_img = inverted_img.convert("RGBA")
                data = rgba_img.getdata()

                new_data = []
                for item in data:
                    if item[0] < 50 and item[1] < 50 and item[2] < 50:
                        new_data.append((255, 255, 255, 0))
                    else:
                        new_data.append(item)

                rgba_img.putdata(new_data)
                buffered = io.BytesIO()
                rgba_img.save(buffered, format="PNG")
                captcha_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")

            except Exception:
                captcha_b64 = base64.b64encode(st.session_state.captcha_img_bytes).decode("utf-8")

            st.markdown(
                f"""
                <style>
                [data-testid="stSidebar"] input[aria-label^="CAPTCHA"] {{
                    background-image: url("data:image/png;base64,{captcha_b64}") !important;
                    background-position: right 6px center !important;
                    background-size: 106px 34px !important;
                    background-repeat: no-repeat !important;
                    padding-right: 120px !important;
                }}
                </style>
                """,
                unsafe_allow_html=True,
            )

        with st.form(key="login_form", clear_on_submit=False):
            portal_user = st.text_input("ID", placeholder="Enter Student ID", label_visibility="collapsed")
            portal_pass = st.text_input("Pass", type="password", placeholder="Enter Password", label_visibility="collapsed")
            user_captcha = st.text_input("CAPTCHA", placeholder="Enter Captcha Code", max_chars=5, label_visibility="collapsed")
            submit_form = st.form_submit_button("Continue", type="primary", use_container_width=True)

        if submit_form:
            if not portal_user or not portal_pass:
                st.error("Please enter your Student ID and Password.")
            elif not user_captcha or len(user_captcha) != 5:
                st.error("Please enter exactly 5 digits for the CAPTCHA.")
            else:
                with st.spinner("Logging into SSO & Fetching Data..."):
                    try:
                        login_sso_with_captcha(portal_user, portal_pass, user_captcha)
                        notice_type, notice_msg = _run_locked_sync(mgr, only_push_if_changed=False)
                        _ensure_auto_sync_thread_running(mgr)
                        st.session_state.seen_sync_count = mgr["sync_count"]
                        st.session_state.live_html_data = mgr["latest_live_html"]
                        st.session_state.auto_enrolled = mgr["latest_auto_enrolled"]
                        st.session_state.sync_notice = (notice_type, notice_msg)
                        st.rerun()
                    except SSOSessionExpiredError as exp_e:
                        st.error(f"Session expired: {exp_e}")
                        st.stop()
                    except Exception as e:
                        st.error(f"Sync failed: {e}")
                        if not mgr["sso_logged_in"]:
                            close_portal_session()
                        st.stop()


# ==========================================
# 6. READ SCRAPED DATA (CRITICAL)
# ==========================================
raw_df = pd.DataFrame()
if st.session_state.live_html_data:
    raw_df = parse_html_to_dataframe(st.session_state.live_html_data)
elif os.path.exists("data.html"):
    with open("data.html", "r", encoding="utf-8") as f:
        file_html_content = f.read()
        if file_html_content.strip():
            raw_df = parse_html_to_dataframe(file_html_content)

# Safety kill switch
if raw_df is None or raw_df.empty:
    if st.session_state.waiting_for_captcha:
        pass  # Let the user fill out the form
    else:
        st.error("⚠️ No schedule data found. Please login to fetch fresh data.")
        if os.path.exists("error_screenshot.png"):
            st.image("error_screenshot.png", caption="Bot's view during the last failed attempt:")
    st.stop()


def _norm_sec_id(val):
    s = re.sub(r"\.0$", "", str(val).strip())
    return str(int(s)) if s.isdigit() else s


def parse_enrolled_rows(enrolled_html):
    soup_enc = BeautifulSoup(enrolled_html, "html.parser")
    rows_out = []
    for tr in soup_enc.find_all("tr", class_=lambda c: c in ["ROW1", "ROW2"]):
        cols = tr.find_all("td", recursive=False)
        if len(cols) < 4:
            continue

        shuba = cols[3].text.strip()
        if not shuba.isdigit():
            continue

        code = cols[0].text.strip()
        name = cols[1].text.strip()

        instructor_input = tr.find("input", id=lambda x: x and x.endswith(":instructor"))
        section_input = tr.find("input", id=lambda x: x and x.endswith(":section"))

        raw_instructor = instructor_input["value"].strip() if instructor_input else ""
        raw_section = section_input["value"].strip() if section_input else ""
        teacher = "TBD" if (not raw_instructor or "لم يحدد" in raw_instructor) else raw_instructor

        venue_list = []
        hall = ""
        if "@t" in raw_section and "@r" in raw_section:
            for session in raw_section.split("@n"):
                session = session.strip()
                if not session:
                    continue
                parts = session.split("@t")
                days = parts[0].strip().split()
                time_and_room = parts[1].split("@r")
                time_str = time_and_room[0].strip()
                room = time_and_room[1].strip()

                start_time = time_str.split("-")[0].strip()
                try:
                    raw_hour = int(start_time.split(":")[0].strip())
                    if "م" in start_time and raw_hour != 12:
                        raw_hour += 12
                    elif "ص" in start_time and raw_hour == 12:
                        raw_hour = 0
                    hour = f"{raw_hour:02d}"
                except ValueError:
                    hour = time_str.split(":")[0].strip()

                for day in days:
                    venue_list.append(f"{day}- {hour}")
                if not hall:
                    hall = f"SHR {room}"

        venue_list.sort()
        rows_out.append({
            "CODE": code,
            "NAME": name,
            "ID": int(shuba),
            "HALL": hall,
            "VENUE": ", ".join(venue_list),
            "TEACHER": teacher,
            "STATUS": "مضافة",
        })
    return rows_out


# Mark sections in both matrooha & enrolled as "مسجلة", and enrolled-only sections as "مضافة"
enrolled_html_source = mgr.get("latest_enrolled_html") or ""
if not enrolled_html_source and os.path.exists("enrolled.html"):
    with open("enrolled.html", "r", encoding="utf-8") as f:
        enrolled_html_source = f.read()

enrolled_parsed = parse_enrolled_rows(enrolled_html_source) if enrolled_html_source else []

enrolled_ids = [_norm_sec_id(r["ID"]) for r in enrolled_parsed]
if not enrolled_ids:
    enrolled_ids = [
        _norm_sec_id(s)
        for s in st.session_state.get("auto_enrolled", "").split(",")
        if s.strip()
    ]

if "STATUS" in raw_df.columns and enrolled_ids:
    raw_norm_ids = raw_df["ID"].apply(_norm_sec_id)

    # 1. Present in BOTH matrooha & enrolled -> "مسجلة"
    raw_df.loc[raw_norm_ids.isin(enrolled_ids), "STATUS"] = "مسجلة"

    # 2. Present ONLY in enrolled -> append as "مضافة"
    existing_id_set = set(raw_norm_ids)
    muzafaa_rows = [
        r for r in enrolled_parsed if _norm_sec_id(r["ID"]) not in existing_id_set
    ]
    if muzafaa_rows:
        raw_df = pd.concat([raw_df, pd.DataFrame(muzafaa_rows)], ignore_index=True)


# ==========================================
# 7. SIDEBAR - EXPORT DATA (CONTAINER)
# ==========================================
with st.sidebar.container(border=True):
    st.markdown("### 📥 Export Raw Data")
    try:
        import re
        import os
        import pandas as pd

        # 1. Extract and format the exact sync time & ID from data.html
        formatted_time = "UnknownTime"
        extracted_id = "UnknownID"

        if os.path.exists("data.html"):
            with open("data.html", "r", encoding="utf-8") as f:
                content = f.read(500)  # Increased size to catch both comments

                # Get Time
                match_time = re.search(r'<!-- SYNC_TIME:\s*(.*?)\s*-->', content)
                if match_time:
                    raw_time_str = match_time.group(1)
                    parsed_time = pd.to_datetime(raw_time_str)
                    formatted_time = parsed_time.strftime("%d%m%y%H%M")

                # Get Student ID
                match_id = re.search(r'<!-- STUDENT_ID:\s*(.*?)\s*-->', content)
                if match_id:
                    extracted_id = match_id.group(1).strip()

        # 2. Build the exact filename requested
        excel_filename = f"MATROOHAT ({extracted_id}) {formatted_time}.xlsx"

        raw_excel_buffer = io.BytesIO()
        with pd.ExcelWriter(raw_excel_buffer, engine='openpyxl') as writer:
            raw_df.to_excel(writer, index=False, sheet_name="
