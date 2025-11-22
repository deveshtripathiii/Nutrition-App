from dotenv import load_dotenv
import streamlit as st
import os
import google.generativeai as genai
from PIL import Image
import streamlit.components.v1 as components
import time
import random  # Imported for random facts

# 1. Load Environment Variables
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

# 2. Page Configuration
st.set_page_config(page_title="Neon Nutrition AI", layout="wide", page_icon="🍌")

# ==========================================
# --- 3. INTRO ANIMATION & CURSOR LOGIC ---
# ==========================================

if 'intro_played' not in st.session_state:
    st.session_state['intro_played'] = False

def play_css_intro():
    intro_placeholder = st.empty()
    intro_html = """
    <style>
        #intro-overlay {
            position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
            background: #1a052e; z-index: 999999;
            display: flex; flex-direction: column; justify-content: center; align-items: center;
        }
        .apple-container { position: relative; width: 200px; height: 200px; }
        .slice { position: absolute; font-size: 100px; transition: all 1.5s ease-in-out; }
        .s1 { top: -150px; left: -150px; opacity: 0; animation: comeIn 1.5s forwards 0.5s; }
        .s2 { top: -150px; right: -150px; opacity: 0; animation: comeIn 1.5s forwards 0.5s; }
        .s3 { bottom: -150px; left: -150px; opacity: 0; animation: comeIn 1.5s forwards 0.5s; }
        .s4 { bottom: -150px; right: -150px; opacity: 0; animation: comeIn 1.5s forwards 0.5s; }
        .center-apple {
            position: absolute; top: 50%; left: 50%;
            transform: translate(-50%, -50%) scale(0); font-size: 180px;
            filter: drop-shadow(0 0 30px #FF005C);
            animation: popApple 0.8s cubic-bezier(0.17, 0.67, 0.83, 0.67) forwards 2s;
        }
        @keyframes comeIn { to { top: 50px; left: 50px; right: auto; bottom: auto; opacity: 1; transform: rotate(360deg); } }
        @keyframes popApple {
            0% { transform: translate(-50%, -50%) scale(0); opacity: 0; }
            60% { transform: translate(-50%, -50%) scale(1.2); opacity: 1; }
            100% { transform: translate(-50%, -50%) scale(1); opacity: 1; }
        }
        .loading-text { margin-top: 50px; color: white; font-family: sans-serif; letter-spacing: 4px; animation: fadeIn 2s ease-in; }
    </style>
    <div id="intro-overlay">
        <div class="apple-container">
            <div class="slice s1">🍎</div><div class="slice s2">🍎</div>
            <div class="slice s3">🍎</div><div class="slice s4">🍎</div>
            <div class="center-apple">🍎</div>
        </div>
        <h2 class="loading-text">ASSEMBLING CORE...</h2>
    </div>
    """
    intro_placeholder.markdown(intro_html, unsafe_allow_html=True)
    time.sleep(3.5) 
    intro_placeholder.empty() 
    st.session_state['intro_played'] = True

if not st.session_state['intro_played']:
    play_css_intro()
    st.rerun()

# ==========================================
# --- 4. FUNCTIONS ---
# ==========================================

def get_gemini_response(input_text, image, prompt, goals, diet):
    model = genai.GenerativeModel('gemini-2.5-flash')
    full_prompt = f"{prompt}\n\nUser Context - Goal: {goals}, Diet Preference: {diet}."
    response = model.generate_content([{"text": input_text}, image[0], {"text": full_prompt}])
    return response.text

def get_general_chat_response(query):
    model = genai.GenerativeModel('gemini-2.5-flash')
    persona = "You are Neon Nutrition AI. Provide a short, fun, and helpful answer."
    response = model.generate_content(f"{persona}\n\nQuestion: {query}")
    return response.text

def input_image_setup(uploaded_file):
    if uploaded_file is not None:
        bytes_data = uploaded_file.getvalue()
        image_parts = [{"mime_type": uploaded_file.type, "data": bytes_data}]
        return image_parts
    else:
        raise FileNotFoundError("No file uploaded")

# --- STYLING ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;500;800&display=swap');
    .stApp {
        background: linear-gradient(-45deg, #2A0845, #64147D, #FF005C, #FF8C00);
        background-size: 400% 400%; animation: gradientBG 20s ease infinite;
        font-family: 'Poppins', sans-serif; color: white !important;
    }
    @keyframes gradientBG { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
    
    /* Banana Cursor */
    * { cursor: url('data:image/svg+xml;charset=utf-8,%3Csvg xmlns="http://www.w3.org/2000/svg" width="32" height="32"%3E%3Ctext y="28" font-size="28"%3E🍌%3C/text%3E%3C/svg%3E') 16 16, auto !important; }
    button, a, input { cursor: url('data:image/svg+xml;charset=utf-8,%3Csvg xmlns="http://www.w3.org/2000/svg" width="32" height="32"%3E%3Ctext y="28" font-size="28"%3E🍌%3C/text%3E%3C/svg%3E') 16 16, pointer !important; }

    .glass-card {
        background: rgba(255, 255, 255, 0.15); box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(12px); border-radius: 25px; border: 1px solid rgba(255, 255, 255, 0.2); padding: 25px; margin-bottom: 20px;
    }
    h1, h2, h3, .neon-text { color: #fff; text-shadow: 0 0 10px #FF005C, 0 0 20px #FF005C, 0 0 40px #FF005C; }
    .stTextInput label, .stFileUploader label, .stSelectbox label, .stRadio label { color: white !important; font-weight: 500; }
    
    .stTabs [data-baseweb="tab-list"] { background-color: rgba(255,255,255,0.1); border-radius: 20px; padding: 5px; }
    .stTabs [data-baseweb="tab"] { color: white; border-radius: 15px; }
    .stTabs [aria-selected="true"] { background-color: rgba(255,0,92,0.6) !important; }

    div.stButton > button {
        width: 100%; background: linear-gradient(90deg, #FF005C, #FF8C00); border: none; color: white;
        padding: 15px 32px; font-size: 20px; font-weight: 800; border-radius: 50px;
        box-shadow: 0 0 20px #FF005C; transition: all 0.3s ease-in-out; text-transform: uppercase; letter-spacing: 2px;
    }
    div.stButton > button:hover { transform: scale(1.05); box-shadow: 0 0 50px #FF8C00; }
    
    /* Footer Styling */
    .knowledge-footer {
        margin-top: 50px;
        padding: 20px;
        background: rgba(0, 0, 0, 0.4);
        border-top: 2px solid #FF8C00;
        text-align: center;
        border-radius: 20px 20px 0 0;
    }
</style>
""", unsafe_allow_html=True)

# --- FALLING FRUITS JS ---
js_falling_fruits = """
<script>
    const fruits = ['🍌', '🍌', '🍎', '🍌', '🥥', '🍌'];
    window.parent.document.addEventListener('click', function(e) {
        let count = Math.floor(Math.random() * 5) + 3; 
        for (let i = 0; i < count; i++) {
            const fruit = document.createElement('div');
            fruit.innerText = fruits[Math.floor(Math.random() * fruits.length)];
            fruit.style.position = 'fixed';
            fruit.style.left = (e.clientX + (Math.random() * 100 - 50)) + 'px'; 
            fruit.style.top = (e.clientY - 50) + 'px';
            fruit.style.fontSize = (Math.random() * 30 + 20) + 'px';
            fruit.style.zIndex = '99990'; fruit.style.pointerEvents = 'none'; 
            fruit.style.transition = 'top 2s ease-in, opacity 2s ease-in, transform 2s linear';
            document.body.appendChild(fruit);
            requestAnimationFrame(() => {
                 fruit.style.top = (window.innerHeight + 100) + 'px'; fruit.style.opacity = '0';
                 fruit.style.transform = 'rotate(' + (Math.random() * 360) + 'deg)'; 
            });
            setTimeout(() => { document.body.removeChild(fruit); }, 2000);
        }
    });
</script>
"""
components.html(js_falling_fruits, height=0, width=0)

# --- MAIN UI ---
with st.sidebar:
    st.markdown("<h2 class='neon-text'>⚙️ User Profile</h2>", unsafe_allow_html=True)
    with st.container(border=True):
        user_goal = st.selectbox("Current Goal:", ["General Health", "Weight Loss", "Muscle Gain", "Endurance Boost"])
        diet_pref = st.radio("Dietary Preference:", ["None / Omnivore", "Vegetarian", "Vegan", "Keto", "Paleo"])
    st.divider()
    st.info("💡 **Tip:** Click anywhere for a Banana Shower!")

st.markdown("<h1 style='text-align: center; font-size: 72px; margin-bottom: 0;'>⚡ NEON NUTRITION ⚡</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 22px; letter-spacing: 3px; opacity: 0.9;'>AI-Powered Food Analysis</p>", unsafe_allow_html=True)
st.divider()

col1, col2 = st.columns(2)
with col1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 📸 UPLOAD YOUR FUEL")
    uploaded_file = st.file_uploader("Drop food image here...", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.markdown('<div style="border: 4px solid #FF005C; border-radius: 15px; overflow: hidden; box-shadow: 0 0 20px #FF005C;">', unsafe_allow_html=True)
        st.image(image, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 💬 CONTEXT & COMMAND")
    input_text = st.text_area("Add notes (e.g., 'I only ate half'):", height=100)
    st.write("")
    submit = st.button("🚀 INITIATE ANALYSIS")
    st.markdown("</div>", unsafe_allow_html=True)

# --- IMAGE ANALYSIS LOGIC ---
if submit:
    if not api_key:
        st.error("⚠️ GOOGLE_API_KEY not found.")
    elif uploaded_file is not None:
        with st.spinner("🧠 PROCESSING..."):
            time.sleep(1.5) 
            
            input_prompt = """
            You are an advanced Nutrition AI. Analyze the image provided.
            Structure your response into FOUR clear sections marked by headers:
            SECTION 1: 📊 The Breakdown (List items, calories, total sum)
            SECTION 2: 🥑 Macro Details (Protein, Carbs, Fat estimates)
            SECTION 3: 🏋️ Workout & Health Tips (Goal-specific advice)
            SECTION 4: ⚠️ Risks & Better Alternatives (Suggest healthier swaps)
            """
            
            try:
                image_data = input_image_setup(uploaded_file)
                response_text = get_gemini_response(input_text, image_data, input_prompt, user_goal, diet_pref)
                
                st.balloons()
                st.markdown("<h2 style='text-align: center; margin-top: 30px;'>💠 ANALYSIS RESULTS 💠</h2>", unsafe_allow_html=True)
                
                tab1, tab2, tab3, tab4 = st.tabs(["📊 The Breakdown", "🥑 Macro Details", "🏋️ Health Tips", "⚠️ Risks & Swaps"])
                
                c1, c2, c3, c4 = response_text, "See details.", "See details.", "No risks."
                parts = response_text.split('SECTION')
                for part in parts:
                    if "1:" in part: c1 = part.replace("1:", "").strip()
                    if "2:" in part: c2 = part.replace("2:", "").strip()
                    if "3:" in part: c3 = part.replace("3:", "").strip()
                    if "4:" in part: c4 = part.replace("4:", "").strip()

                with tab1: st.info(c1)
                with tab2: st.info(c2)
                with tab3: st.info(c3)
                with tab4: 
                    st.markdown('<div class="glass-card" style="border: 1px solid #FF005C;">', unsafe_allow_html=True)
                    st.warning(c4)
                    st.markdown('</div>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.warning("⚠️ Please upload an image first.")

# ==========================================
# --- 5. NEON BRAIN (CHAT) ---
# ==========================================
st.markdown("---")
st.markdown("<h2 style='text-align: center; text-shadow: 0 0 20px #FF8C00;'>🧠 NEON BRAIN (ASK ANYTHING)</h2>", unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    user_query = st.text_input("Ask about diet, workout, or food...", placeholder="e.g., Is banana good for pre-workout?")
    if st.button("⚡ ASK AI"):
        if user_query and api_key:
            with st.spinner("🤖 Thinking..."):
                try:
                    chat_res = get_general_chat_response(user_query)
                    st.success(chat_res)
                except Exception as e: st.error(f"Error: {e}")
    st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# --- 6. 🦶 KNOWLEDGE FOOTER (NEW!) ---
# ==========================================

# List of Nutrition/Health Facts
knowledge_nuggets = [
    "🥦 **Broccoli Power:** Broccoli contains more protein per calorie than steak!",
    "💧 **Water Brain:** Your brain is about 75% water. Dehydration can cause headaches and lack of focus.",
    "🍎 **Apple Energy:** Apples are more effective at waking you up in the morning than coffee due to natural sugars.",
    "🍌 **Radioactive Bananas:** Bananas are slightly radioactive because of Potassium-40, but you'd need to eat 10 million at once to die!",
    "🍯 **Eternal Honey:** Honey is the only food that never spoils. Edible honey has been found in ancient Egyptian tombs.",
    "🌶️ **Spicy Metabolism:** Chili peppers contain capsaicin, which can boost your metabolism and burn more calories.",
    "🥕 **Carrot Myth:** Carrots don't give you night vision, but their Vitamin A is crucial for eye health.",
    "🍫 **Dark Chocolate:** Eating small amounts of dark chocolate can lower blood pressure and improve heart health.",
    "🍋 **Lemon Vitamin:** Lemons contain more sugar than strawberries, but the citric acid masks the taste.",
    "🥚 **Egg Protein:** Eggs are considered the 'standard' for protein quality; all other proteins are measured against them.",
    "🥑 **Avocado Berry:** Botanically speaking, an avocado is actually a large berry containing a single seed.",
    "🥛 **Calcium Absorption:** Vitamin D is essential for absorbing calcium. Milk without Vitamin D is less effective for bones.",
    "🏃 **Muscle Memory:** Once you build muscle, it's easier to rebuild it later due to 'myonuclei' that remain in the cells.",
    "😴 **Sleep & Weight:** Lack of sleep increases the hunger hormone 'ghrelin', making you crave junk food.",
    "🍵 **Green Tea:** Green tea contains EGCG, an antioxidant that helps mobilize fat from fat cells.",
    "🍅 **Cooked Tomatoes:** Cooking tomatoes releases more 'lycopene', a powerful antioxidant, than eating them raw.",
    "🍄 **Mushroom DNA:** Mushrooms are more closely related to humans than to plants!",
    "🥜 **Peanut Legume:** Peanuts aren't nuts; they are legumes (like beans and lentils).",
    "🍍 **Pineapple Enzyme:** Pineapples contain bromelain, an enzyme that breaks down proteins (which is why it stings your tongue).",
    "🧂 **Salt Craving:** Craving salt might indicate a mineral deficiency or adrenal fatigue, not just a taste preference."
]

# Select a random fact
random_fact = random.choice(knowledge_nuggets)

st.markdown("---")
st.markdown(f"""
<div class="knowledge-footer">
    <h3 style="color: #FF005C; letter-spacing: 2px;">🧬 NEON KNOWLEDGE BIT</h3>
    <p style="font-size: 18px; color: #fff; font-weight: 300;">{random_fact}</p>
    <p style="font-size: 12px; opacity: 0.6; margin-top: 10px;">Refresh the page for more knowledge!</p>
</div>
""", unsafe_allow_html=True)