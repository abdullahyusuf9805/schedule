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
    unsafe_allow_html=True
)

# ==========================================
# 4. FUNCTIONS LOGIC
# ==========================================

class SSOSessionExpiredError(Exception):
    pass


def is_driver_alive(driver):
    if driver is None:
        return False
    try:
        _ = driver.current_url
        return True
    except Exception:
        return False


def close_portal_session():
    driver = st.session_state.get("live_driver")
    if driver is not None:
        try:
            driver.quit()
        except Exception:
            pass
    st.session_state.live_driver = None
    st.session_state.sso_logged_in = False
    st.session_state.waiting_for_captcha = False
    st.session_state.captcha_img_bytes = None


def init_browser_and_get_captcha():
    # Close any previous lingering browser before opening a fresh one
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

        # Keep browser alive on sso.iu.edu.sa for fast 1-click re-syncs
        st.session_state.portal_user = username
        st.session_state.sso_logged_in = True
        st.session_state.waiting_for_captcha = False
        st.session_state.captcha_img_bytes = None

    except Exception:
        close_portal_session()
        raise


def scrape_eregister_from_active_sso(username):
    driver = st.session_state.live_driver
    if not is_driver_alive(driver):
        close_portal_session()
        raise SSOSessionExpiredError("Browser session closed. Please login again.")

    try:
        ksa_time = datetime.utcnow() + timedelta(hours=3)
        time_str = ksa_time.strftime("%d/%m/%Y at %I:%M %p")

        # Jump from parked sso.iu.edu.sa straight into eRegister (auto-auth via SSO cookie)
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
            close_portal_session()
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

        # Wait briefly for enrolled rows (short fallback in case 0 courses are enrolled)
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

        # Wait directly for the course table's :section inputs instead of a blind 5s sleep
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[id$=':section']"))
            )
            time.sleep(0.5)
        except Exception:
            time.sleep(2.5)

        soup = BeautifulSoup(driver.page_source, "html.parser")

        # Remove the motivational/alert messages table before searching
        for msg_el in soup.find_all(id=lambda x: x and "dataTblMessages" in x):
            if msg_el.parent is None:
                continue
            msg_table = msg_el.find_parent("table")
            if msg_table and not msg_table.find("input", id=lambda x: x and x.endswith(":section")):
                msg_table.decompose()

        target_tbody = None

        # Walk up from an actual :section input to its innermost 7+ column <tbody>
        section_input_tag = soup.find("input", id=lambda x: x and x.endswith(":section"))
        if section_input_tag:
            for parent_tbody in section_input_tag.find_parents("tbody"):
                direct_rows = parent_tbody.find_all("tr", recursive=False)
                if any(len(tr.find_all("td", recursive=False)) >= 7 for tr in direct_rows):
                    target_tbody = parent_tbody
                    break

        # Fallback: inspect innermost <tbody> tags first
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
        # Park Chromium back on sso.iu.edu.sa so it stays logged in and ready for the next 1-click sync
        if st.session_state.get("sso_logged_in") and is_driver_alive(st.session_state.get("live_driver")):
            try:
                st.session_state.live_driver.get("https://sso.iu.edu.sa")
            except Exception:
                pass


def parse_html_to_dataframe(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    extracted_rows = []

    rows = soup.find_all("tr")
    for row in rows:
        # Inspect direct <td> children only so outer wrapper rows are skipped
        cols = row.find_all("td", recursive=False)
        if not cols or len(cols) < 7:
            continue

        instructor_input = cols[6].find(
            "input", id=lambda x: x and x.endswith(":instructor")
        )
        section_input = cols[6].find(
            "input", id=lambda x: x and x.endswith(":section")
        )

        # Ignore message banners, headers, and popup tables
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


def save_and_push_scraped_data(raw_live_html, raw_enrolled_html, auto_enrolled, student_id):
    # Guard: prevent overwriting data.html if no valid courses were scraped
    if parse_html_to_dataframe(raw_live_html).empty:
        raise Exception("Scraped table had no valid courses. Existing data.html was not overwritten.")

    st.session_state.live_html_data = raw_live_html
    st.session_state.auto_enrolled = auto_enrolled

    with open("data.html", "w", encoding="utf-8") as f:
        f.write(raw_live_html)

    enrolled_to_save = f"<!-- STUDENT_ID: {student_id} -->\n{raw_enrolled_html}"
    with open("enrolled.html", "w", encoding="utf-8") as f:
        f.write(enrolled_to_save)

    if "GITHUB_TOKEN" in st.secrets and "GITHUB_REPO" in st.secrets:
        try:
            g = Github(st.secrets["GITHUB_TOKEN"])
            repo = g.get_repo(st.secrets["GITHUB_REPO"])
            push_to_github(repo, "data.html", raw_live_html, "Bot synced timetable <tbody>")
            push_to_github(repo, "enrolled.html", enrolled_to_save, "Bot synced enrolled classes <tbody>")
            st.session_state.sync_notice = ("success", "✅ Synced Sucessfully")
        except Exception as github_e:
            st.session_state.sync_notice = ("warning", f"Saved Sucessfully: {github_e}")
    else:
        st.session_state.sync_notice = ("success", "Saved Successfully!")

    if os.path.exists("error_screenshot.png"):
        os.remove("error_screenshot.png")

# ==========================================
# 5. SIDEBAR - FETCH PORTAL DATA (CONTAINER)
# ==========================================
if "sso_logged_in" not in st.session_state:
    st.session_state.sso_logged_in = False
if "portal_user" not in st.session_state:
    st.session_state.portal_user = ""
if "sync_notice" not in st.session_state:
    st.session_state.sync_notice = None

with st.sidebar.container(border=True):
    st.markdown("### 🌐 Sync Data From Portal")

    # Show status feedback from the previous sync rerun
    if st.session_state.get("sync_notice"):
        notice_type, notice_msg = st.session_state.sync_notice
        if notice_type == "success":
            st.success(notice_msg)
        elif notice_type == "warning":
            st.warning(notice_msg)
        else:
            st.error(notice_msg)
        st.session_state.sync_notice = None

    # Auto-clean flag if Chromium closed/crashed in the background
    if st.session_state.sso_logged_in and not is_driver_alive(st.session_state.live_driver):
        close_portal_session()

    # --- PHASE 3: SSO Parked & Active (1-Click Fast Sync) ---
    if st.session_state.sso_logged_in:
        st.markdown(
            f"<p style='color: #75d466; font-size: 13px; padding-bottom: 14px;'>"
            f" "
            f"</p>",
            unsafe_allow_html=True,
        )

        if st.button("Sync Now", type="primary", use_container_width=True):
            with st.spinner("Syncing Now"):
                try:
                    raw_live_html, raw_enrolled_html, auto_enrolled = scrape_eregister_from_active_sso(
                        st.session_state.portal_user
                    )
                    save_and_push_scraped_data(
                        raw_live_html,
                        raw_enrolled_html,
                        auto_enrolled,
                        st.session_state.portal_user,
                    )
                    st.rerun()
                except SSOSessionExpiredError as exp_e:
                    st.session_state.sync_notice = ("warning", f"⚠️ {exp_e}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Quick sync failed: {e}")

        if st.button("Close Browser", use_container_width=True):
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
        # Dynamically invert, remove background, and inject the CAPTCHA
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
                with st.spinner("Fetching Data From Portal"):
                    try:
                        login_sso_with_captcha(portal_user, portal_pass, user_captcha)
                        raw_live_html, raw_enrolled_html, auto_enrolled = scrape_eregister_from_active_sso(portal_user)
                        save_and_push_scraped_data(
                            raw_live_html,
                            raw_enrolled_html,
                            auto_enrolled,
                            portal_user,
                        )
                        st.rerun()
                    except SSOSessionExpiredError as exp_e:
                        st.error(f"Session expired: {exp_e}")
                        st.stop()
                    except Exception as e:
                        st.error(f"Sync failed: {e}")
                        if not st.session_state.sso_logged_in:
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
        pass # Let the user fill out the form
    else:
        st.error("⚠️ No schedule data found. Please login to fetch fresh data.")
        if os.path.exists("error_screenshot.png"):
            st.image("error_screenshot.png", caption="Bot's view during the last failed attempt:")
    st.stop()

# Override STATUS to "مسجلة" for enrolled sections (applies to Excel export + B. Excel View)
enrolled_ids_str = st.session_state.get("auto_enrolled", "")
enrolled_ids = [
    str(int(s.strip())) if s.strip().isdigit() else s.strip()
    for s in enrolled_ids_str.split(",")
    if s.strip()
]

if not enrolled_ids and os.path.exists("enrolled.html"):
    with open("enrolled.html", "r", encoding="utf-8") as f:
        soup_enc = BeautifulSoup(f.read(), "html.parser")
        for tr in soup_enc.find_all("tr", class_=lambda c: c in ["ROW1", "ROW2"]):
            cols = tr.find_all("td", recursive=False)
            if len(cols) >= 4:
                sh = cols[3].text.strip()
                if sh.isdigit():
                    enrolled_ids.append(str(int(sh)))

if "STATUS" in raw_df.columns and enrolled_ids:
    raw_df.loc[
        raw_df["ID"].astype(str).str.strip().isin(enrolled_ids), "STATUS"
    ] = "مسجلة"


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
                content = f.read(500) # Increased size to catch both comments
                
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
            raw_df.to_excel(writer, index=False, sheet_name="Scraped_Data")
        
        st.download_button(
            label="Download All Scraped Data (Excel)",
            data=raw_excel_buffer.getvalue(),
            file_name=excel_filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    except ModuleNotFoundError:
        st.error("Can't Export Raw Data!")

# ==========================================
# 8. PARSE VALID SCHEDULE BLOCKS
# ==========================================
@st.cache_data
def parse_schedule_blocks(df_input):
    parsed_rows = []
    for index, row in df_input.iterrows():
        venue_str = str(row["VENUE"]).strip()
        if venue_str == "nan" or not venue_str:
            continue
    
        blocks = [b.strip() for b in venue_str.split(",")]
        for block in blocks:
            if "-" in block:
                parts = block.split("-")
                try:
                    day = int(parts[0].strip())
                    start_time = int(parts[1].strip())
                    new_row = row.copy()
                    new_row["day"] = day
                    new_row["start_time"] = start_time
                    new_row["end_time"] = start_time + 1
                    parsed_rows.append(new_row)
                except ValueError:
                    continue
    return pd.DataFrame(parsed_rows)

parsed_df = parse_schedule_blocks(raw_df)

if parsed_df.empty:
    st.error("⚠️ The scraped data contains no valid schedule blocks. The university portal might be empty.")
    st.stop()

# =========================================================================================================================
# =========================================================================================================================
# ===============================================Filters===================================================================
# =========================================================================================================================
# =========================================================================================================================
# ==========================================
# 9. PURE NATIVE STREAMLIT FILTERS (Auto-Saved Across Devices via filters.json + GitHub)
# ==========================================
import json
import threading

FILTERS_FILE = "filters.json"

for exp_key in ["exp_day", "exp_avail", "exp_halls", "exp_teachers"]:
    if exp_key not in st.session_state:
        st.session_state[exp_key] = False


@st.cache_resource
def _get_filter_sync_manager():
    return {
        "lock": threading.Lock(),
        "push_lock": threading.Lock(),
        "timer": None,
        "last_json": None,
        "boot_loaded": False,
    }


def _load_persisted_filters():
    sync_mgr = _get_filter_sync_manager()

    # On cold server start, pull the latest filters.json from GitHub if configured
    if not sync_mgr["boot_loaded"]:
        with sync_mgr["lock"]:
            if not sync_mgr["boot_loaded"]:
                if "GITHUB_TOKEN" in st.secrets and "GITHUB_REPO" in st.secrets:
                    try:
                        g = Github(st.secrets["GITHUB_TOKEN"])
                        repo = g.get_repo(st.secrets["GITHUB_REPO"])
                        remote_file = repo.get_contents(FILTERS_FILE)
                        remote_text = remote_file.decoded_content.decode("utf-8")
                        if remote_text.strip():
                            with open(FILTERS_FILE, "w", encoding="utf-8") as f:
                                f.write(remote_text)
                    except Exception:
                        pass
                sync_mgr["boot_loaded"] = True

    if os.path.exists(FILTERS_FILE):
        try:
            with open(FILTERS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}
    return {}


def _schedule_github_filter_push(json_str):
    if "GITHUB_TOKEN" not in st.secrets or "GITHUB_REPO" not in st.secrets:
        return

    token = st.secrets["GITHUB_TOKEN"]
    repo_name = st.secrets["GITHUB_REPO"]
    sync_mgr = _get_filter_sync_manager()

    def _bg_push(payload_text):
        with sync_mgr["push_lock"]:
            # Skip if a newer filter change has already superseded this payload
            if payload_text != sync_mgr["last_json"]:
                return
            try:
                g = Github(token)
                repo = g.get_repo(repo_name)
                push_to_github(repo, FILTERS_FILE, payload_text, "Auto-saved timetable filters")
            except Exception:
                pass

    with sync_mgr["lock"]:
        if sync_mgr["timer"] is not None:
            sync_mgr["timer"].cancel()
        timer = threading.Timer(3.0, _bg_push, args=(json_str,))
        timer.daemon = True
        sync_mgr["timer"] = timer
        timer.start()


# Restore saved filters once whenever a new browser session or device connects
if not st.session_state.get("_filters_restored"):
    st.session_state["_filters_restored"] = True
    st.session_state["_filters_just_restored"] = True
    saved_filters = _load_persisted_filters()

    for k, val in saved_filters.items():
        if k.startswith("slide_") or k == "prev_slide_2":
            if isinstance(val, (list, tuple)) and len(val) == 2:
                lo = max(8, min(17, int(val[0])))
                hi = max(lo, min(17, int(val[1])))
                st.session_state[k] = (lo, hi)
        elif k.startswith(("preset_", "chk_", "avail_")):
            st.session_state[k] = bool(val)
        elif k in ("global_included", "global_exceptions"):
            st.session_state[k] = str(val)
        elif (
            k in ("global_ban_halls", "global_req_halls", "global_ban_shubas", "global_req_shubas")
            or k.startswith(("ban_", "req_"))
        ):
            if isinstance(val, list):
                st.session_state[k] = [str(x) for x in val]

# Initialize remaining default filter states (only if not already restored)
for preset_key in [
    "preset_all",
    "preset_morning",
    "preset_evening",
    "preset_except_mon",
    "preset_only_mon",
]:
    if preset_key not in st.session_state:
        st.session_state[preset_key] = False

if "global_included" not in st.session_state:
    st.session_state["global_included"] = ""
if "global_exceptions" not in st.session_state:
    st.session_state["global_exceptions"] = ""

for d_init in range(1, 6):
    if f"chk_{d_init}" not in st.session_state:
        st.session_state[f"chk_{d_init}"] = True
    if f"slide_{d_init}" not in st.session_state:
        st.session_state[f"slide_{d_init}"] = (8, 12)

if "prev_slide_2" not in st.session_state:
    st.session_state["prev_slide_2"] = (8, 12)

if "avail_opened" not in st.session_state:
    st.session_state["avail_opened"] = True
if "avail_enrolled" not in st.session_state:
    st.session_state["avail_enrolled"] = True
if "avail_closed" not in st.session_state:
    st.session_state["avail_closed"] = False


def parse_day_hour_slots(slot_str):
    """
    Parses global Day-Hour inputs into a set of (day, hour) tuples.
    Supports formats like: '2-10', '2-10, 1-11', '2- 08', '2-8&9', '2-10 & 3-11', '2-10:00', and Arabic numerals.
    """
    if not slot_str or not str(slot_str).strip():
        return set()

    arabic_to_western = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    cleaned = str(slot_str).translate(arabic_to_western)
    cleaned = cleaned.replace("–", "-").replace("—", "-")
    cleaned = re.sub(r":\d+", "", cleaned)

    slots = set()
    pattern = r"(\d+)\s*-\s*(\d+(?:\s*&\s*\d+(?!\s*-))*)"
    for day_str, hours_group in re.findall(pattern, cleaned):
        day_num = int(day_str)
        for hour_str in re.findall(r"\d+", hours_group):
            slots.add((day_num, int(hour_str)))
    return slots


def _active_base_range():
    if st.session_state.get("preset_all"):
        return (8, 17)
    if st.session_state.get("preset_morning"):
        return (8, 12)
    if st.session_state.get("preset_evening"):
        return (13, 17)
    prev = st.session_state.get("prev_slide_2", (8, 12))
    return prev if prev != (8, 9) else (8, 12)


def on_range_preset_change(selected_key):
    range_map = {
        "preset_all": (8, 17),
        "preset_morning": (8, 12),
        "preset_evening": (13, 17),
    }
    if not st.session_state[selected_key]:
        return

    for k in range_map:
        if k != selected_key:
            st.session_state[k] = False

    target_range = range_map[selected_key]
    st.session_state["prev_slide_2"] = target_range

    for d in range(1, 6):
        st.session_state[f"chk_{d}"] = True
        if d == 2 and st.session_state.get("preset_only_mon"):
            st.session_state["slide_2"] = (8, 9)
        elif d == 2 and st.session_state.get("preset_except_mon"):
            st.session_state["slide_2"] = (
                max(11, target_range[0]),
                max(11, target_range[1]),
            )
        else:
            st.session_state[f"slide_{d}"] = target_range


def on_except_mon_change():
    if st.session_state["preset_except_mon"]:
        was_only_mon = st.session_state.get("preset_only_mon", False)
        st.session_state["preset_only_mon"] = False
        st.session_state["chk_2"] = True

        cur_2 = st.session_state.get("slide_2", (8, 12))
        if not was_only_mon and cur_2 != (8, 9):
            st.session_state["prev_slide_2"] = cur_2

        base_start, base_end = _active_base_range()
        st.session_state["slide_2"] = (max(11, base_start), max(11, base_end))
    else:
        st.session_state["slide_2"] = _active_base_range()


def on_only_mon_change():
    if st.session_state["preset_only_mon"]:
        was_except_mon = st.session_state.get("preset_except_mon", False)
        st.session_state["preset_except_mon"] = False
        st.session_state["chk_2"] = True

        cur_2 = st.session_state.get("slide_2", (8, 12))
        if not was_except_mon and cur_2 != (8, 9):
            st.session_state["prev_slide_2"] = cur_2

        st.session_state["slide_2"] = (8, 9)
    else:
        st.session_state["slide_2"] = _active_base_range()


def on_manual_day_change(day_num):
    if not st.session_state[f"chk_{day_num}"]:
        st.session_state["preset_all"] = False
        st.session_state["preset_morning"] = False
        st.session_state["preset_evening"] = False
        if day_num == 2:
            st.session_state["preset_except_mon"] = False
            st.session_state["preset_only_mon"] = False
        return

    if day_num == 2:
        cur_2 = st.session_state["slide_2"]
        if cur_2 != (8, 9):
            st.session_state["preset_only_mon"] = False
        if cur_2[0] < 11:
            st.session_state["preset_except_mon"] = False

        if not st.session_state["preset_only_mon"] and not st.session_state["preset_except_mon"]:
            st.session_state["prev_slide_2"] = cur_2
        elif st.session_state["preset_except_mon"]:
            prev_start = st.session_state.get("prev_slide_2", (8, 12))[0]
            st.session_state["prev_slide_2"] = (prev_start, cur_2[1])

    for k, expected in [
        ("preset_all", (8, 17)),
        ("preset_morning", (8, 12)),
        ("preset_evening", (13, 17)),
    ]:
        if st.session_state[k]:
            matches_all = True
            for d in range(1, 6):
                if not st.session_state[f"chk_{d}"]:
                    matches_all = False
                    break
                if d == 2 and st.session_state["preset_only_mon"]:
                    expected_d = (8, 9)
                elif d == 2 and st.session_state["preset_except_mon"]:
                    expected_d = (max(11, expected[0]), max(11, expected[1]))
                else:
                    expected_d = expected
                if st.session_state[f"slide_{d}"] != expected_d:
                    matches_all = False
                    break
            if not matches_all:
                st.session_state[k] = False


with st.sidebar.expander("⚙️ Filter By Day & Time", expanded=st.session_state["exp_day"]):
    # --- Instant Preset Checkboxes ---
    with st.container(border=True):
        st.checkbox(
            "All Schedule",
            key="preset_all",
            on_change=on_range_preset_change,
            args=("preset_all",),
        )
        st.checkbox(
            "Morning Schedule",
            key="preset_morning",
            on_change=on_range_preset_change,
            args=("preset_morning",),
        )
        st.checkbox(
            "Evening Schedule",
            key="preset_evening",
            on_change=on_range_preset_change,
            args=("preset_evening",),
        )
        st.checkbox(
            "Monday Until 9:50 AM",
            key="preset_only_mon",
            on_change=on_only_mon_change,
        )
        st.checkbox(
            "Monday from 11AM",
            key="preset_except_mon",
            on_change=on_except_mon_change,
        )

    # --- Global Included & Excepted Hours ---
    with st.container(border=True):
        st.markdown(
            "<div style='font-size: 13px; color: #cccccc; padding-bottom: 12px;'>Included Hours</div>",
            unsafe_allow_html=True,
        )
        global_included_str = st.text_input(
            "Global Included Hours",
            placeholder="e.g. 2-13, 3-14",
            key="global_included",
            label_visibility="collapsed",
        )

        st.markdown(
            "<div style='font-size: 13px; color: #cccccc; padding-top: 8px; padding-bottom: 12px;'>Excepted Hours</div>",
            unsafe_allow_html=True,
        )
        global_exception_str = st.text_input(
            "Global Exceptions",
            placeholder="e.g. 2-10, 1-11",
            key="global_exceptions",
            label_visibility="collapsed",
        )

    days_config = {
        1: "1 Sunday",
        2: "2 Monday",
        3: "3 Tuesday",
        4: "4 Wednesday",
        5: "5 Thursday",
    }

    day_filters = {}

    for day_num, label in days_config.items():
        with st.container(border=True):
            is_on = st.checkbox(
                label,
                key=f"chk_{day_num}",
                on_change=on_manual_day_change,
                args=(day_num,),
            )

            time_range = st.slider(
                "Hours",
                8,
                17,
                format="%02d",
                key=f"slide_{day_num}",
                label_visibility="collapsed",
                disabled=not is_on,
                on_change=on_manual_day_change,
                args=(day_num,),
            )

            day_filters[day_num] = {"range": time_range} if is_on else None

included_slots = parse_day_hour_slots(global_included_str)
excepted_slots = parse_day_hour_slots(global_exception_str)


def is_valid_time(row):
    day = int(row["day"])
    start = int(row["start_time"])
    if (day, start) in excepted_slots:
        return False
    if (day, start) in included_slots:
        return True
    config = day_filters.get(day)
    if config is None:
        return False
    r_start, r_end = config["range"]
    return r_start <= start <= r_end


is_valid_mask = parsed_df.apply(is_valid_time, axis=1)
invalid_ids = parsed_df.loc[~is_valid_mask, "ID"].unique()
valid_blocks_df = parsed_df[~parsed_df["ID"].isin(invalid_ids)].copy()


# ==========================================
# 9B. ENROLLMENT & AVAILABILITY OVERRIDES
# ==========================================
with st.sidebar.expander("⚙️ Filter By Availability", expanded=st.session_state["exp_avail"]):
    enrolled_ids_str = st.session_state.get("auto_enrolled", "")
    enrolled_ids = [s.strip() for s in enrolled_ids_str.split(",") if s.strip()]

    if not enrolled_ids and os.path.exists("enrolled.html"):
        with open("enrolled.html", "r", encoding="utf-8") as f:
            soup_enc = BeautifulSoup(f.read(), "html.parser")
            for tr in soup_enc.find_all("tr", class_=lambda c: c in ["ROW1", "ROW2"]):
                cols = tr.find_all("td", recursive=False)
                if len(cols) >= 4:
                    sh = cols[3].text.strip()
                    if sh.isdigit():
                        enrolled_ids.append(sh)

    if "STATUS" in raw_df.columns:
        show_opened = st.checkbox("Opened", key="avail_opened")
        show_enrolled = st.checkbox("Enrolled", key="avail_enrolled")
        show_closed = st.checkbox("Closed", key="avail_closed")

        closed_mask = valid_blocks_df["STATUS"].astype(str).str.contains("مغلقة", na=False)
        is_enrolled_mask = valid_blocks_df["ID"].astype(str).isin(enrolled_ids) if enrolled_ids else pd.Series(False, index=valid_blocks_df.index)

        allowed_masks = []
        if show_opened:
            allowed_masks.append(~closed_mask & ~is_enrolled_mask)
        if show_enrolled:
            allowed_masks.append(is_enrolled_mask)
        if show_closed:
            allowed_masks.append(closed_mask & ~is_enrolled_mask)

        if allowed_masks:
            final_mask = allowed_masks[0]
            for m in allowed_masks[1:]:
                final_mask = final_mask | m
            valid_blocks_df = valid_blocks_df[final_mask]
        else:
            valid_blocks_df = valid_blocks_df.iloc[0:0]


# ==========================================
# 10. GLOBAL HALL & SHUBA RULES (REQUIRE / BAN)
# ==========================================
with st.sidebar.expander("⚙️ Filter By Hall & IDs", expanded=st.session_state["exp_halls"]):
    all_halls = sorted(
        [str(h) for h in raw_df["HALL"].dropna().astype(str).unique() if h.strip()]
    )
    all_shubas = sorted(
        [str(s) for s in raw_df["ID"].dropna().astype(str).unique() if s.strip()]
    )

    if "global_ban_halls" in st.session_state:
        st.session_state["global_ban_halls"] = [
            h for h in st.session_state["global_ban_halls"] if h in all_halls
        ]
    banned_halls = st.multiselect(
        "Ban Halls", options=all_halls, key="global_ban_halls"
    )
    remaining_halls = [h for h in all_halls if h not in banned_halls]
    if "global_req_halls" in st.session_state:
        st.session_state["global_req_halls"] = [
            h for h in st.session_state["global_req_halls"] if h in remaining_halls
        ]
    required_halls = st.multiselect(
        "Require Halls", options=remaining_halls, key="global_req_halls"
    )

    if "global_ban_shubas" in st.session_state:
        st.session_state["global_ban_shubas"] = [
            s for s in st.session_state["global_ban_shubas"] if s in all_shubas
        ]
    banned_shubas = st.multiselect(
        "Ban Shubas (IDs)", options=all_shubas, key="global_ban_shubas"
    )
    remaining_shubas = [s for s in all_shubas if s not in banned_shubas]
    if "global_req_shubas" in st.session_state:
        st.session_state["global_req_shubas"] = [
            s for s in st.session_state["global_req_shubas"] if s in remaining_shubas
        ]
    required_shubas = st.multiselect(
        "Require Shubas (IDs)", options=remaining_shubas, key="global_req_shubas"
    )

if banned_halls:
    valid_blocks_df = valid_blocks_df[
        ~valid_blocks_df["HALL"].astype(str).isin(banned_halls)
    ]
if required_halls:
    valid_blocks_df = valid_blocks_df[
        valid_blocks_df["HALL"].astype(str).isin(required_halls)
    ]

if banned_shubas:
    valid_blocks_df = valid_blocks_df[
        ~valid_blocks_df["ID"].astype(str).isin(banned_shubas)
    ]
if required_shubas:
    valid_blocks_df = valid_blocks_df[
        valid_blocks_df["ID"].astype(str).isin(required_shubas)
    ]


# ==========================================
# 11. SUBJECT-SPECIFIC TEACHER RULES
# ==========================================
with st.sidebar.expander("⚙️ Filter By teachers", expanded=st.session_state["exp_teachers"]):
    all_subjects = [str(c) for c in raw_df["CODE"].dropna().drop_duplicates().astype(str)]
    subject_rules = {}

    if not all_subjects:
        st.markdown("<p style='color: #888888; font-size: 14px;'>No subjects available to filter.</p>", unsafe_allow_html=True)

    for subj in all_subjects:
        subj_name_row = raw_df[raw_df["CODE"].astype(str) == subj]
        subj_name = subj_name_row["NAME"].iloc[0] if not subj_name_row.empty else ""

        with st.container(border=True):
            st.markdown(f"<div dir='rtl' style='font-size: 14px; font-weight: bold; margin-bottom: 4px; color: #ffffff; text-align: right;'>📚 {subj_name}</div>", unsafe_allow_html=True)

            teachers_for_subj = sorted(
                raw_df[raw_df["CODE"].astype(str) == subj]["TEACHER"].astype(str).unique()
            )

            ban_key = f"ban_{subj}"
            req_key = f"req_{subj}"
            if ban_key in st.session_state:
                st.session_state[ban_key] = [
                    t for t in st.session_state[ban_key] if t in teachers_for_subj
                ]
            banned_t = st.multiselect(
                "Ban Teachers", options=teachers_for_subj, key=ban_key
            )
            remaining_t = [t for t in teachers_for_subj if t not in banned_t]
            if req_key in st.session_state:
                st.session_state[req_key] = [
                    t for t in st.session_state[req_key] if t in remaining_t
                ]
            required_t = st.multiselect(
                "Require Teachers (1st, 2nd, 3rd...)",
                options=remaining_t,
                key=req_key,
            )

            if len(required_t) > 1:
                rank_html = " &nbsp;←&nbsp; ".join(
                    f"<span style='color:#75d466; font-weight:bold;'>#{i}</span> {t}"
                    for i, t in enumerate(required_t, start=1)
                )
                st.markdown(
                    f"<div dir='rtl' style='font-size: 12px; color: #cccccc; text-align: right; padding-top: 2px; padding-bottom: 14px;'>{rank_html}</div>",
                    unsafe_allow_html=True,
                )

            subject_rules[subj] = {"ban": banned_t, "require": required_t}

# Apply bans strictly; keep all required teachers in the pool so #2/#3 work as alternates in the solver
for subj, rules in subject_rules.items():
    if rules["ban"]:
        valid_blocks_df = valid_blocks_df[
            ~(
                (valid_blocks_df["CODE"].astype(str) == subj)
                & (valid_blocks_df["TEACHER"].astype(str).isin(rules["ban"]))
            )
        ]
    if rules["require"]:
        valid_blocks_df = valid_blocks_df[
            ~(
                (valid_blocks_df["CODE"].astype(str) == subj)
                & (~valid_blocks_df["TEACHER"].astype(str).isin(rules["require"]))
            )
        ]


def _reset_all_filters_callback(subjects_list):
    for k in [
        "preset_all",
        "preset_morning",
        "preset_evening",
        "preset_except_mon",
        "preset_only_mon",
    ]:
        st.session_state[k] = False
    st.session_state["global_included"] = ""
    st.session_state["global_exceptions"] = ""
    for d in range(1, 6):
        st.session_state[f"chk_{d}"] = True
        st.session_state[f"slide_{d}"] = (8, 12)
    st.session_state["prev_slide_2"] = (8, 12)
    st.session_state["avail_opened"] = True
    st.session_state["avail_enrolled"] = True
    st.session_state["avail_closed"] = False
    for k in [
        "global_ban_halls",
        "global_req_halls",
        "global_ban_shubas",
        "global_req_shubas",
    ]:
        st.session_state[k] = []
    for subj in subjects_list:
        st.session_state[f"ban_{subj}"] = []
        st.session_state[f"req_{subj}"] = []


st.sidebar.button(
    "🔄 Reset All Filters",
    use_container_width=True,
    on_click=_reset_all_filters_callback,
    args=(all_subjects,),
)


def save_filters_persistently(subjects_list):
    keys_to_save = [
        "preset_all",
        "preset_morning",
        "preset_evening",
        "preset_except_mon",
        "preset_only_mon",
        "global_included",
        "global_exceptions",
        "prev_slide_2",
        "avail_opened",
        "avail_enrolled",
        "avail_closed",
        "global_ban_halls",
        "global_req_halls",
        "global_ban_shubas",
        "global_req_shubas",
    ]
    for d in range(1, 6):
        keys_to_save.append(f"chk_{d}")
        keys_to_save.append(f"slide_{d}")

    payload = {}
    for k in keys_to_save:
        val = st.session_state.get(k)
        if isinstance(val, tuple):
            val = list(val)
        payload[k] = val

    for subj in subjects_list:
        for prefix in ("ban_", "req_"):
            k = f"{prefix}{subj}"
            cur = st.session_state.get(k, [])
            if cur:
                payload[k] = list(cur)

    json_str = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True)
    sync_mgr = _get_filter_sync_manager()

    # Do not trigger a write/push right after restoring from disk/GitHub on page open
    if st.session_state.get("_filters_just_restored"):
        st.session_state["_filters_just_restored"] = False
        if sync_mgr["last_json"] is None:
            sync_mgr["last_json"] = json_str
        return

    if json_str == sync_mgr["last_json"]:
        return

    with sync_mgr["lock"]:
        sync_mgr["last_json"] = json_str
        try:
            with open(FILTERS_FILE, "w", encoding="utf-8") as f:
                f.write(json_str)
        except Exception:
            pass

    _schedule_github_filter_push(json_str)


save_filters_persistently(all_subjects)

# ==========================================
# 11B. SIDEBAR - COPY TEACHERS LIST
# ==========================================
with st.sidebar.expander("📋 Copy Teachers List", expanded=False):
    st.markdown(
        """
        <style>
            [data-testid="stSidebar"] [data-testid="stCode"] pre,
            [data-testid="stSidebar"] [data-testid="stCode"] code {
                direction: rtl !important;
                text-align: right !important;
                font-family: 'Tajawal', sans-serif !important;
                white-space: pre-wrap !important;
                font-size: 13px !important;
                line-height: 1.7 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    use_filtered_teachers = st.checkbox(
        "Apply current filters", value=False, key="copy_teachers_filtered"
    )
    source_df = valid_blocks_df if use_filtered_teachers else raw_df

    subject_name_map = {}
    for subj in all_subjects:
        row_match = raw_df[raw_df["CODE"].astype(str) == subj]
        subject_name_map[subj] = (
            row_match["NAME"].iloc[0] if not row_match.empty else subj
        )

    copy_scope = st.selectbox(
        "Subject",
        options=["All Subjects"] + all_subjects,
        format_func=lambda x: "All Subjects" if x == "All Subjects" else subject_name_map.get(x, x),
        key="copy_teachers_scope",
        label_visibility="collapsed",
    )

    selected_subjects = all_subjects if copy_scope == "All Subjects" else [copy_scope]
    blocks_text = []

    for subj in selected_subjects:
        subj_name = subject_name_map.get(subj, subj)
        subj_rows = source_df[source_df["CODE"].astype(str) == subj]

        teachers_set = set()
        has_tbd = False

        for raw_t in subj_rows["TEACHER"].fillna("").astype(str):
            t = raw_t.strip()
            if not t or t.upper() == "TBD" or "لم يحدد" in t:
                has_tbd = True
            else:
                teachers_set.add(t)

        teachers = sorted(teachers_set)
        lines = [f"الأساتذة المحددون لمادة {subj_name}:"]

        if teachers:
            for idx, teacher_name in enumerate(teachers, start=1):
                lines.append(f"{idx}- {teacher_name}")
            if has_tbd:
                lines.append("ودكاترة لم يتم تحديدهم من قبل الكلية")
        elif has_tbd:
            lines.append("لم يتم تحديد الأساتذة من قبل الكلية بعد")
        else:
            lines.append("لا توجد شعب مطابقة للفلاتر الحالية")

        blocks_text.append("\n".join(lines))

    final_teachers_text = "\n\n".join(blocks_text)
    st.code(final_teachers_text, language=None)


# ==========================================
# 12. DATA GROUPING & SOLVER
# ==========================================
sections_by_subject = {}
# Preserve the exact appearance order from raw_df
for code, group in valid_blocks_df.groupby("CODE", sort=False):
    code_str = str(code)
    req_order = subject_rules.get(code_str, {}).get("require", [])
    rank_map = {t: i for i, t in enumerate(req_order)}

    subj_sections = []
    for sec_id, sec_group in group.groupby("ID", sort=False):
        blocks = [
            {"day": r["day"], "start_time": r["start_time"]}
            for _, r in sec_group.iterrows()
        ]
        matching_row = raw_df[raw_df["ID"] == sec_id].iloc[0]
        teacher_name = str(matching_row["TEACHER"])
        teacher_rank = rank_map.get(teacher_name, 0) if req_order else 0

        subj_sections.append({
            "code": code_str,
            "name": matching_row["NAME"],
            "id": sec_id,
            "hall": matching_row["HALL"],
            "venue": matching_row["VENUE"],
            "teacher": matching_row["TEACHER"],
            "status": matching_row.get("STATUS", "N/A"),
            "blocks": blocks,
            "teacher_rank": teacher_rank,
        })

    # Order sections within each subject by priority (0 = #1, 1 = #2, 2 = #3...)
    if req_order:
        subj_sections.sort(key=lambda s: s["teacher_rank"])

    sections_by_subject[code_str] = subj_sections

target_subjects = list(sections_by_subject.keys())
total_required_subjects = len(all_subjects)

if len(target_subjects) < total_required_subjects:
    st.error("No Valid Schedule Found.")
    st.stop()


@st.cache_data
def generate_schedules(subjects_dict, targets):
    original_order = {code: idx for idx, code in enumerate(targets)}

    # Solve subjects with ranked alternates and fewer options first for faster pruning
    solver_targets = sorted(
        targets,
        key=lambda c: (
            0 if len({s.get("teacher_rank", 0) for s in subjects_dict[c]}) > 1 else 1,
            len(subjects_dict[c]),
        ),
    )

    min_ranks = [min(s.get("teacher_rank", 0) for s in subjects_dict[c]) for c in solver_targets]
    max_ranks = [max(s.get("teacher_rank", 0) for s in subjects_dict[c]) for c in solver_targets]

    # Minimum achievable rank sum from index i onward (used to prune impossible branches)
    min_suffix = [0] * (len(solver_targets) + 1)
    for i in range(len(solver_targets) - 1, -1, -1):
        min_suffix[i] = min_suffix[i + 1] + min_ranks[i]

    min_budget = min_suffix[0]
    max_budget = sum(max_ranks)

    # Strict fallback: try best possible teacher rank tier first; only relax if 0 schedules exist
    for budget in range(min_budget, max_budget + 1):
        valid_schedules = []

        def backtrack(idx, current_schedule, occupied_slots, current_rank_sum):
            if len(valid_schedules) >= 100:
                return
            if idx == len(solver_targets):
                ordered_sched = sorted(
                    current_schedule, key=lambda s: original_order[s["code"]]
                )
                valid_schedules.append(ordered_sched)
                return

            remaining_min = min_suffix[idx + 1]
            for section in subjects_dict[solver_targets[idx]]:
                new_rank_sum = current_rank_sum + section.get("teacher_rank", 0)
                if new_rank_sum + remaining_min > budget:
                    # Sections are sorted ascending by teacher_rank, so later ones also exceed budget
                    break

                overlap = False
                for b in section["blocks"]:
                    if (b["day"], b["start_time"]) in occupied_slots:
                        overlap = True
                        break
                if not overlap:
                    current_schedule.append(section)
                    for b in section["blocks"]:
                        occupied_slots.add((b["day"], b["start_time"]))
                    backtrack(idx + 1, current_schedule, occupied_slots, new_rank_sum)
                    current_schedule.pop()
                    for b in section["blocks"]:
                        occupied_slots.remove((b["day"], b["start_time"]))

        backtrack(0, [], set(), 0)
        if valid_schedules:
            return valid_schedules

    return []


schedules = (
    generate_schedules(sections_by_subject, target_subjects)
    if target_subjects
    else []
)


def calculate_schedule_score(schedule):
    day_slots = {}
    for sec in schedule:
        for b in sec["blocks"]:
            d, t = b["day"], b["start_time"]
            if d not in day_slots:
                day_slots[d] = []
            day_slots[d].append(t)

    total_gaps = 0
    for d, times in day_slots.items():
        times = sorted(list(set(times)))
        if len(times) > 1:
            span = (max(times) + 1) - min(times)
            gaps = span - len(times)
            total_gaps += gaps

    total_rank_penalty = sum(sec.get("teacher_rank", 0) for sec in schedule)
    max_rank_penalty = max((sec.get("teacher_rank", 0) for sec in schedule), default=0)
    return (total_rank_penalty, max_rank_penalty, total_gaps)


schedules = sorted(schedules, key=calculate_schedule_score)

# ==========================================
# 13. IMAGE GENERATOR & UI RENDERING
# ==========================================

def fix_arabic(text):
    if not text.strip():
        return ""
    return get_display(arabic_reshaper.reshape(str(text)))

def draw_schedule_image(schedule):
    import matplotlib.font_manager as fm
    
    # Setup figure with dark background
    fig, ax = plt.subplots(figsize=(12, 7), facecolor='#000000')
    ax.set_facecolor('#000000')
    ax.axis("tight")
    ax.axis("off")

    # Correct right-to-left column headers matching visual view
    cols = ["الوقت", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس"]
    cols_reshaped = [fix_arabic(c) for c in cols]

    # Dynamically find active hours just like the visual view
    active_hours = set()
    for section in schedule:
        for b in section["blocks"]:
            active_hours.add(b["start_time"])
    sorted_hours = sorted(list(active_hours))

    if not sorted_hours:
        sorted_hours = list(range(8, 13))

    num_rows = len(sorted_hours)
    cell_text = [["" for _ in range(6)] for _ in range(num_rows)]
    cell_details = [["" for _ in range(6)] for _ in range(num_rows)]
    
    # Map day numbers to column index (Sunday=1 -> col 1, Monday=2 -> col 2, etc.)
    col_map = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5}

    for row_idx, hour in enumerate(sorted_hours):
        cell_text[row_idx][0] = f"{hour}:00"

    for section in schedule:
        code_val = section['code']
        sec_id = section['id']
        raw_hall = str(section.get('hall', '')).replace("ش", "").replace("SHR", "").strip()
        hall_str = f" - قــ {raw_hall}" if raw_hall else ""
        
        main_label = fix_arabic(code_val)
        sub_label = fix_arabic(f"(شـ {sec_id}{hall_str})")

        for b in section["blocks"]:
            if b["start_time"] in sorted_hours:
                row_idx = sorted_hours.index(b["start_time"])
                col_idx = col_map.get(b["day"])
                if col_idx is not None:
                    cell_text[row_idx][col_idx] = main_label
                    cell_details[row_idx][col_idx] = sub_label

    # Build Matplotlib table
    table = ax.table(
        cellText=[["" for _ in range(6)] for _ in range(num_rows)],
        colLabels=cols_reshaped,
        loc="center",
        cellLoc="center",
    )
    table.scale(1, 2.5)

    # Check available system font safely
    available_fonts = fm.get_font_names()
    chosen_font = "Tajawal" if "Tajawal" in available_fonts else "Segoe UI"

    # Style cells to match the dark theme, borders, and colors precisely
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("#333333")
        cell.set_linewidth(1.0)
        
        if row == 0:
            # Header Row (Dark Gray)
            cell.set_facecolor("#212121")
            text_obj = cell.get_text()
            text_obj.set_text(cols_reshaped[col])
            text_obj.set_fontname(chosen_font)
            text_obj.set_fontsize(13)
            text_obj.set_color("white")
            text_obj.set_weight("bold")
        else:
            r_idx = row - 1
            hour_val = sorted_hours[r_idx]
            
            if col == 0:
                # Time Column (Dark Gray)
                cell.set_facecolor("#212121")
                text_obj = cell.get_text()
                text_obj.set_text(cell_text[r_idx][0])
                text_obj.set_fontname(chosen_font)
                text_obj.set_fontsize(12)
                text_obj.set_color("white")
                text_obj.set_weight("bold")
            else:
                day_num = 6 - col  # Maps back columns to days (Sunday=1 to Thursday=5)
                has_content = cell_text[r_idx][col] != ""
                
                if has_content:
                    # Active Class Cell (Solid Black)
                    cell.set_facecolor("#000000")
                    main_str = cell_text[r_idx][col]
                    sub_str = cell_details[r_idx][col]
                    text_obj = cell.get_text()
                    text_obj.set_text(f"{main_str}\n{sub_str}")
                    text_obj.set_fontname(chosen_font)
                    text_obj.set_fontsize(11)
                    text_obj.set_color("white")
                elif day_num == 2 and hour_val == 10:
                    # Special red slot for Monday 10:00 AM (#220306)
                    cell.set_facecolor("#220306")
                    cell.get_text().set_text("")
                else:
                    # Empty cell (Solid Black)
                    cell.set_facecolor("#000000")
                    cell.get_text().set_text("")

    buf = io.BytesIO()
    plt.savefig(buf, format="jpg", dpi=300, bbox_inches="tight", facecolor='#000000')
    buf.seek(0)
    plt.close(fig)
    return buf.getvalue()

if not schedules:
    st.warning("No Valid Schedule Found.")
else:
    if "sched_idx" not in st.session_state:
        st.session_state.sched_idx = 0

    if st.session_state.sched_idx >= len(schedules):
        st.session_state.sched_idx = 0

    st.markdown("""
        <style>
            .stSelectbox > div > div {
                min-height: 48px !important;
                max-height: 48px !important;
                height: 48px !important;
                display: flex !important;
                align-items: center !important;
                box-sizing: border-box !important;
                margin-bottom: 12px !important;
            }

            .stSelectbox div[data-baseweb="select"] > div {
                min-height: 48px !important;
                height: 48px !important;
                display: flex !important;
                align-items: center !important;
            }
        </style>
    """, unsafe_allow_html=True)

    total_count = len(schedules)
    options_list = [f"Schedule {i+1:03d} of {total_count}" for i in range(total_count)]
    
    selected_option = st.selectbox(
        "Select Schedule",
        options=options_list,
        index=st.session_state.sched_idx,
        label_visibility="collapsed",
        key="sched_selectbox"
    )
    
    new_idx = options_list.index(selected_option)
    if new_idx != st.session_state.sched_idx:
        st.session_state.sched_idx = new_idx
        st.rerun()

    active_sched = schedules[st.session_state.sched_idx]
# =============================================================================================================================
# =============================================================================================================================
# =============================================================================================================================

# --- 1. VISUAL VIEW SUBHEADING & TABLE ---
    st.subheader("A. Visual View")
    
    active_hours = set()
    for section in active_sched:
        for b in section["blocks"]:
            active_hours.add(b["start_time"])

    # Table background set to black, grid lines set to subtle dark gray (#333333)
    html_grid = "<table dir='rtl' style='width:100%; text-align:center; border-collapse: collapse; font-family: \"Tajawal\", sans-serif; background-color: #000000; color: #ffffff; border: 1px solid #333333;'>"
    
    # First row (Header) is dark gray (#212121) with white text and dark gray borders
    html_grid += "<tr style='background-color: #212121; color: #ffffff;'>"
    html_grid += "<th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الوقت</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الأحد</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الاثنين</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الثلاثاء</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الأربعاء</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الخميس</th></tr>"

    col_map_html = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5}

    sorted_active_hours = sorted(list(active_hours))

    for hour in sorted_active_hours:
        html_grid += "<tr style='background-color: #000000; border: 1px solid #333333;'>"
        
        # First column (Time column) is dark gray (#212121) with white text
        html_grid += f"<td style='background-color: #212121; color: #ffffff; border: 1px solid #333333; padding: 8px;'><b>{hour}:00</b></td>"

        row_cells = [""] * 5
        row_cell_meta = [{} for _ in range(5)]

        for section in active_sched:
            for b in section["blocks"]:
                if b["start_time"] == hour:
                    c_idx = col_map_html.get(b["day"])
                    if c_idx:
                        code_val = section.get('code', '')
                        sec_id = section.get('id', '')
                        raw_hall = str(section.get('hall', '')).replace("ش", "").replace("SHR", "").strip()
                        
                        details_display = f"<br><small style='color: #ffffff;'>(شـ {sec_id} - قــ {raw_hall})</small>" if raw_hall else f"<br><small style='color: #ffffff;'>(شـ {sec_id})</small>"
                        row_cells[c_idx - 1] = f"<b style='color: #ffffff;'>{code_val}</b>{details_display}"
                        row_cell_meta[c_idx - 1] = {"day": b["day"], "hour": hour}

        for idx, c in enumerate(row_cells):
            day_num = idx + 1 # 1: Sunday, 2: Monday, etc.
            
            # Special slot for Monday (2) at 10 AM (10) set to exact hex #220306
            if not c and day_num == 2 and hour == 10:
                cell_bg = "#220306"
                cell_style = f"border: 1px solid #333333; padding: 10px; background-color: {cell_bg}; color: #ffffff;"
                html_grid += f"<td style='{cell_style}'></td>"
            elif c:
                cell_bg = "#000000"
                html_grid += f"<td style='border: 1px solid #333333; padding: 10px; background-color: {cell_bg}; color: #ffffff;'>{c}</td>"
            else:
                # Empty cell with crossed lines pattern matching your dark color palette
                crossed_lines_bg = (
                    "background-color: #000000; "
                    "background-image: linear-gradient(45deg, #16261a 25%, transparent 25%), "
                    "linear-gradient(-45deg, #16261a 25%, transparent 25%), "
                    "linear-gradient(45deg, transparent 75%, #16261a 75%), "
                    "linear-gradient(-45deg, transparent 75%, #16261a 75%); "
                    "background-size: 16px 16px; "
                    "background-position: 0 0, 0 8px, 8px -8px, -8px 0px;"
                )
                html_grid += f"<td style='border: 1px solid #333333; padding: 10px; {crossed_lines_bg} color: #888888;'></td>"

        html_grid += "</tr>"

    html_grid += "</table>"
    st.markdown(html_grid, unsafe_allow_html=True)
    
    # --- 2. EXCEL VIEW SUBHEADING & TABLE ---
    st.subheader("B. Excel View")

    excel_rows_html = ""
    for s in active_sched:
        status_val = s.get('status', 'مفتوحة')
        teacher_val = s.get('teacher', '')
        venue_val = s.get('venue', '')
        hall_val = str(s.get('hall', '')).replace('ش', '').replace('SHR', '').strip()
        id_val = s.get('id', '')
        name_val = s.get('name', '')
        code_val = s.get('code', '')

        excel_rows_html += "<tr>"
        # Standard black background for columns 1 to 5
        excel_rows_html += f'<td style="background-color: #000000; color: #ffffff; border: 1px solid #333333;">{status_val}</td>'
        excel_rows_html += f'<td style="background-color: #000000; color: #ffffff; border: 1px solid #333333;">{teacher_val}</td>'
        excel_rows_html += f'<td style="background-color: #000000; color: #ffffff; border: 1px solid #333333;">{venue_val}</td>'
        excel_rows_html += f'<td style="background-color: #000000; color: #ffffff; border: 1px solid #333333;">{hall_val}</td>'
        excel_rows_html += f'<td style="background-color: #000000; color: #ffffff; border: 1px solid #333333;">{id_val}</td>'
        # Highlighted dark gray (#212121) for المقرر and رمز المقرر
        excel_rows_html += f'<td style="background-color: #212121; color: #ffffff; border: 1px solid #333333;">{name_val}</td>'
        excel_rows_html += f'<td style="background-color: #212121; color: #ffffff; border: 1px solid #333333;">{code_val}</td>'
        excel_rows_html += "</tr>"

    excel_table_html = f"""
    <style>
        .custom-excel-table {{
            width: 100% !important;
            border-collapse: collapse !important;
            font-family: 'Tajawal', sans-serif !important;
            font-size: 14px !important;
            background-color: #000000 !important;
            color: #ffffff !important;
            border: 1px solid #333333 !important;
        }}
        .custom-excel-table th, .custom-excel-table td {{
            border: 1px solid #333333 !important;
            padding: 12px 10px !important;
            text-align: center !important;
            vertical-align: middle !important;
            border-radius: 0px !important;
            color: #ffffff !important;
        }}
        .custom-excel-table th {{
            background-color: #212121 !important;
            color: #ffffff !important;
        }}
    </style>
    <div style="width: 100%; overflow-x: auto; margin-bottom: 20px;">
        <table dir="ltr" class="custom-excel-table">
            <thead>
                <tr>
                    <th>الحالة</th>
                    <th>المحاضر</th>
                    <th>الوقت</th>
                    <th>رقم القاعة</th>
                    <th>رقم الشعبة</th>
                    <th style="background-color: #212121; color: #ffffff; border: 1px solid #333333;">المقرر</th>
                    <th style="background-color: #212121; color: #ffffff; border: 1px solid #333333;">رمز المقرر</th>
                </tr>
            </thead>
            <tbody>
                {excel_rows_html}
            </tbody>
        </table>
    </div>
    """

    st.markdown(excel_table_html, unsafe_allow_html=True)

# =============================================================================================================================
# =============================================================================================================================    
# =============================================================================================================================    
# ==========================================
# 13. IMAGE GENERATOR & UI RENDERING
# ==========================================

def fix_arabic(text):
    if not text.strip():
        return ""
    return get_display(arabic_reshaper.reshape(str(text)))

def draw_schedule_image(schedule):
    import matplotlib.font_manager as fm
    
    # Setup figure with dark background
    fig, ax = plt.subplots(figsize=(12, 7), facecolor='#000000')
    ax.set_facecolor('#000000')
    ax.axis("tight")
    ax.axis("off")

    # Correct right-to-left column headers matching visual view
    cols = ["الوقت", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس"]
    cols_reshaped = [fix_arabic(c) for c in cols]

    # Dynamically find active hours just like the visual view
    active_hours = set()
    for section in schedule:
        for b in section["blocks"]:
            active_hours.add(b["start_time"])
    sorted_hours = sorted(list(active_hours))

    if not sorted_hours:
        sorted_hours = list(range(8, 13))

    num_rows = len(sorted_hours)
    cell_text = [["" for _ in range(6)] for _ in range(num_rows)]
    cell_details = [["" for _ in range(6)] for _ in range(num_rows)]
    
    # Map day numbers to column index (Sunday=1 -> col 1, Monday=2 -> col 2, etc.)
    col_map = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5}

    for row_idx, hour in enumerate(sorted_hours):
        cell_text[row_idx][0] = f"{hour}:00"

    for section in schedule:
        code_val = section['code']
        sec_id = section['id']
        raw_hall = str(section.get('hall', '')).replace("ش", "").replace("SHR", "").strip()
        hall_str = f" - قــ {raw_hall}" if raw_hall else ""
        
        main_label = fix_arabic(code_val)
        sub_label = fix_arabic(f"(شـ {sec_id}{hall_str})")

        for b in section["blocks"]:
            if b["start_time"] in sorted_hours:
                row_idx = sorted_hours.index(b["start_time"])
                col_idx = col_map.get(b["day"])
                if col_idx is not None:
                    cell_text[row_idx][col_idx] = main_label
                    cell_details[row_idx][col_idx] = sub_label

    # Build Matplotlib table
    table = ax.table(
        cellText=[["" for _ in range(6)] for _ in range(num_rows)],
        colLabels=cols_reshaped,
        loc="center",
        cellLoc="center",
    )
    table.scale(1, 2.5)

    # Check available system font safely
    available_fonts = fm.get_font_names()
    chosen_font = "Tajawal" if "Tajawal" in available_fonts else "Segoe UI"

    # Style cells to match the dark theme, borders, and colors precisely
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("#333333")
        cell.set_linewidth(1.0)
        
        if row == 0:
            # Header Row (Dark Gray)
            cell.set_facecolor("#212121")
            text_obj = cell.get_text()
            text_obj.set_text(cols_reshaped[col])
            text_obj.set_fontname(chosen_font)
            text_obj.set_fontsize(13)
            text_obj.set_color("white")
            text_obj.set_weight("bold")
        else:
            r_idx = row - 1
            hour_val = sorted_hours[r_idx]
            
            if col == 0:
                # Time Column (Dark Gray)
                cell.set_facecolor("#212121")
                text_obj = cell.get_text()
                text_obj.set_text(cell_text[r_idx][0])
                text_obj.set_fontname(chosen_font)
                text_obj.set_fontsize(12)
                text_obj.set_color("white")
                text_obj.set_weight("bold")
            else:
                day_num = 6 - col  # Maps back columns to days (Sunday=1 to Thursday=5)
                has_content = cell_text[r_idx][col] != ""
                
                if has_content:
                    # Active Class Cell (Solid Black)
                    cell.set_facecolor("#000000")
                    main_str = cell_text[r_idx][col]
                    sub_str = cell_details[r_idx][col]
                    text_obj = cell.get_text()
                    text_obj.set_text(f"{main_str}\n{sub_str}")
                    text_obj.set_fontname(chosen_font)
                    text_obj.set_fontsize(11)
                    text_obj.set_color("white")
                elif day_num == 2 and hour_val == 10:
                    # Special red slot for Monday 10:00 AM (#220306)
                    cell.set_facecolor("#220306")
                    cell.get_text().set_text("")
                else:
                    # Empty cell (Solid Black)
                    cell.set_facecolor("#000000")
                    cell.get_text().set_text("")

    buf = io.BytesIO()
    plt.savefig(buf, format="jpg", dpi=300, bbox_inches="tight", facecolor='#000000')
    buf.seek(0)
    plt.close(fig)
    return buf.getvalue()

if not schedules:
    st.warning("No Valid Schedule Found.")
else:
    if "sched_idx" not in st.session_state:
        st.session_state.sched_idx = 0

    if st.session_state.sched_idx >= len(schedules):
        st.session_state.sched_idx = 0

    st.markdown("""
        <style>
            .stSelectbox > div > div {
                min-height: 48px !important;
                max-height: 48px !important;
                height: 48px !important;
                display: flex !important;
                align-items: center !important;
                box-sizing: border-box !important;
                margin-bottom: 12px !important;
            }

            .stSelectbox div[data-baseweb="select"] > div {
                min-height: 48px !important;
                height: 48px !important;
                display: flex !important;
                align-items: center !important;
            }
        </style>
    """, unsafe_allow_html=True)

    total_count = len(schedules)
    options_list = [f"Schedule {i+1:03d} of {total_count}" for i in range(total_count)]
    
    selected_option = st.selectbox(
        "Select Schedule",
        options=options_list,
        index=st.session_state.sched_idx,
        label_visibility="collapsed",
        key="sched_selectbox"
    )
    
    new_idx = options_list.index(selected_option)
    if new_idx != st.session_state.sched_idx:
        st.session_state.sched_idx = new_idx
        st.rerun()

    active_sched = schedules[st.session_state.sched_idx]
# =============================================================================================================================
# =============================================================================================================================
# =============================================================================================================================

    # --- 1. VISUAL VIEW SUBHEADING & TABLE ---
    st.subheader("A. Visual View")
    
    active_hours = set()
    for section in active_sched:
        for b in section["blocks"]:
            active_hours.add(b["start_time"])

    # Table background set to black, grid lines set to subtle dark gray (#333333)
    html_grid = "<table dir='rtl' style='width:100%; text-align:center; border-collapse: collapse; font-family: \"Tajawal\", sans-serif; background-color: #000000; color: #ffffff; border: 1px solid #333333;'>"
    
    # First row (Header) is dark gray (#212121) with white text and dark gray borders
    html_grid += "<tr style='background-color: #212121; color: #ffffff;'>"
    html_grid += "<th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الوقت</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الأحد</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الاثنين</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الثلاثاء</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الأربعاء</th><th style='border: 1px solid #333333; padding: 8px; color: #ffffff;'>الخميس</th></tr>"

    col_map_html = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5}

    sorted_active_hours = sorted(list(active_hours))

    for hour in sorted_active_hours:
        html_grid += "<tr style='background-color: #000000; border: 1px solid #333333;'>"
        
        # First column (Time column) is dark gray (#212121) with white text
        html_grid += f"<td style='background-color: #212121; color: #ffffff; border: 1px solid #333333; padding: 8px;'><b>{hour}:00</b></td>"

        row_cells = [""] * 5
        row_cell_meta = [{} for _ in range(5)]

        for section in active_sched:
            for b in section["blocks"]:
                if b["start_time"] == hour:
                    c_idx = col_map_html.get(b["day"])
                    if c_idx:
                        code_val = section.get('code', '')
                        sec_id = section.get('id', '')
                        raw_hall = str(section.get('hall', '')).replace("ش", "").replace("SHR", "").strip()
                        
                        details_display = f"<br><small style='color: #ffffff;'>(شـ {sec_id} - قــ {raw_hall})</small>" if raw_hall else f"<br><small style='color: #ffffff;'>(شـ {sec_id})</small>"
                        row_cells[c_idx - 1] = f"<b style='color: #ffffff;'>{code_val}</b>{details_display}"
                        row_cell_meta[c_idx - 1] = {"day": b["day"], "hour": hour}

        for idx, c in enumerate(row_cells):
            day_num = idx + 1  # 1: Sunday, 2: Monday, etc.
            
            # Special slot for Monday (2) at 10 AM (10) set to exact hex #220306
            if not c and day_num == 2 and hour == 10:
                cell_bg = "#220306"
                cell_style = f"border: 1px solid #333333; padding: 10px; background-color: {cell_bg}; color: #ffffff;"
                html_grid += f"<td style='{cell_style}'></td>"
            elif c:
                cell_bg = "#000000"
                html_grid += f"<td style='border: 1px solid #333333; padding: 10px; background-color: {cell_bg}; color: #ffffff;'>{c}</td>"
            else:
                # Empty cell with crossed lines pattern matching your dark color palette
                crossed_lines_bg = (
                    "background-color: #000000; "
                    "background-image: linear-gradient(45deg, #16261a 25%, transparent 25%), "
                    "linear-gradient(-45deg, #16261a 25%, transparent 25%), "
                    "linear-gradient(45deg, transparent 75%, #16261a 75%), "
                    "linear-gradient(-45deg, transparent 75%, #16261a 75%); "
                    "background-size: 16px 16px; "
                    "background-position: 0 0, 0 8px, 8px -8px, -8px 0px;"
                )
                html_grid += f"<td style='border: 1px solid #333333; padding: 10px; {crossed_lines_bg} color: #888888;'></td>"

        html_grid += "</tr>"

    html_grid += "</table>"
    st.markdown(html_grid, unsafe_allow_html=True)
    
    # --- 2. EXCEL VIEW SUBHEADING & TABLE ---
    st.subheader("B. Excel View")

    excel_rows_html = ""
    for s in active_sched:
        status_val = str(s.get('status', 'مفتوحة')).strip()
        teacher_val = s.get('teacher', '')
        venue_val = s.get('venue', '')
        hall_val = str(s.get('hall', '')).replace('ش', '').replace('SHR', '').strip()
        id_val = s.get('id', '')
        name_val = s.get('name', '')
        code_val = s.get('code', '')

        is_enrolled_status = (status_val == "مسجلة")
        status_color = "#75d466" if is_enrolled_status else "#ffffff"
        status_weight = "bold" if is_enrolled_status else "normal"

        excel_rows_html += "<tr>"
        # Status cell highlights "مسجلة" in bold green
        excel_rows_html += (
            f'<td style="background-color: #000000; color: {status_color} !important; '
            f'font-weight: {status_weight} !important; border: 1px solid #333333;">{status_val}</td>'
        )
        # Standard black background for columns 2 to 5
        excel_rows_html += f'<td style="background-color: #000000; color: #ffffff; border: 1px solid #333333;">{teacher_val}</td>'
        excel_rows_html += f'<td style="background-color: #000000; color: #ffffff; border: 1px solid #333333;">{venue_val}</td>'
        excel_rows_html += f'<td style="background-color: #000000; color: #ffffff; border: 1px solid #333333;">{hall_val}</td>'
        excel_rows_html += f'<td style="background-color: #000000; color: #ffffff; border: 1px solid #333333;">{id_val}</td>'
        # Highlighted dark gray (#212121) for المقرر and رمز المقرر
        excel_rows_html += f'<td style="background-color: #212121; color: #ffffff; border: 1px solid #333333;">{name_val}</td>'
        excel_rows_html += f'<td style="background-color: #212121; color: #ffffff; border: 1px solid #333333;">{code_val}</td>'
        excel_rows_html += "</tr>"

    excel_table_html = f"""
    <style>
        .custom-excel-table {{
            width: 100% !important;
            border-collapse: collapse !important;
            font-family: 'Tajawal', sans-serif !important;
            font-size: 14px !important;
            background-color: #000000 !important;
            color: #ffffff !important;
            border: 1px solid #333333 !important;
        }}
        .custom-excel-table th, .custom-excel-table td {{
            border: 1px solid #333333 !important;
            padding: 12px 10px !important;
            text-align: center !important;
            vertical-align: middle !important;
            border-radius: 0px !important;
            color: #ffffff;
        }}
        .custom-excel-table th {{
            background-color: #212121 !important;
            color: #ffffff !important;
        }}
    </style>
    <div style="width: 100%; overflow-x: auto; margin-bottom: 20px;">
        <table dir="ltr" class="custom-excel-table">
            <thead>
                <tr>
                    <th>الحالة</th>
                    <th>المحاضر</th>
                    <th>الوقت</th>
                    <th>رقم القاعة</th>
                    <th>رقم الشعبة</th>
                    <th style="background-color: #212121; color: #ffffff; border: 1px solid #333333;">المقرر</th>
                    <th style="background-color: #212121; color: #ffffff; border: 1px solid #333333;">رمز المقرر</th>
                </tr>
            </thead>
            <tbody>
                {excel_rows_html}
            </tbody>
        </table>
    </div>
    """

    st.markdown(excel_table_html, unsafe_allow_html=True)

# =============================================================================================================================
# =============================================================================================================================
# =============================================================================================================================
