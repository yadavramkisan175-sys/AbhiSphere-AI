import streamlit as st
import base64
import requests
import io
from PIL import Image, ImageOps
from openai import OpenAI
from streamlit_confetti import confetti # Sahi jawab par celebration ke liye

# 1. Page Configuration aur Styling
st.set_page_config(page_title="AbhiSphere AI", page_icon="📚", layout="wide")

# 2. Session State Initialize (Chat History aur Quiz data save rakhne ke liye)
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [] 

if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = 0

if "quiz_step" not in st.session_state:
    st.session_state.quiz_step = 1 

# 3. Simple OpenAI API Key Setup (No Error Variable!)
api_key = st.sidebar.text_input("Enter OpenAI API Key", type="password")
client = OpenAI(api_key=api_key) if api_key else None

# 4. Sidebar me Developer Profile Card
st.sidebar.markdown("### 👨‍💻 Developer Profile")
st.sidebar.info("**Created by:** Abhiraj\n\n**Age:** 14 Years\n\n**Tech Stack:** Python, Streamlit, VS Code & OpenAI")

# Main Title
st.title("📚 AbhiSphere AI Hub")
st.write("Welcome to Abhiraj's AI Workspace! Study, Play Quizzes, or Edit Photos like ChatGPT.")

st.divider()

# =========================================================================
# FEATURE 1: Smart Chatbot (With Identity Check & Chat History)
# =========================================================================
st.header("💬 AI Assistant & Chat History")

# Purane messages ko screen par dikhana
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# User Input Box
user_question = st.text_input("AI se kuch bhi pucho (Try asking: 'Who made you?'):", key="chat_input")

if st.button("Send Message", key="chat_btn"):
    if user_question:
        st.session_state.chat_history.append({"role": "user", "content": user_question})
        with st.chat_message("user"):
            st.write(user_question)
            
        clean_question = user_question.lower().strip()
        ai_response = ""
        
        # Identity Check (Instant & Free)
        if "who made you" in clean_question or "who created you" in clean_question or "who is your creator" in clean_question or "tumhe kisne banaya" in clean_question:
            ai_response = "I was created by **Abhiraj**, an awesome 14-year-old developer! I am built using Python and Streamlit, and my brain is powered by OpenAI."
        elif "who are you" in clean_question or "tum kaun ho" in clean_question:
            ai_response = "I am AbhiSphere AI, your personal assistant for learning, quizzes, and ChatGPT-style photo editing!"
        else:
            if not client:
                ai_response = "Error: Please sidebar me valid OpenAI API Key dale."
            else:
                with st.spinner("AI soch raha hai..."):
                    try:
                        chat_response = client.chat.completions.create(
                            model="gpt-4o",
                            messages=st.session_state.chat_history
                        )
                        ai_response = chat_response.choices.message.content
                    except Exception as e:
                        ai_response = f"Error: {e}"
        
        st.session_state.chat_history.append({"role": "assistant", "content": ai_response})
        with st.chat_message("assistant"):
            st.write(ai_response)
        st.rerun()
    else:
        st.warning("Pehle koi question type karo!")

if st.button("Clear Chat History"):
    st.session_state.chat_history = []
    st.rerun()

st.divider()

# =========================================================================
# FEATURE 2: Quiz Learning Game (With Confetti Celebration)
# =========================================================================
st.header("🎮 Quiz Learning Game")

if st.session_state.quiz_step == 1:
    st.subheader("Question 1: Python me external library install karne ke liye kaunsi command use hoti hai?")
    ans1 = st.radio("Option chuno:", ["python install", "pip install", "get library", "run install"])
    
    if st.button("Submit Answer 1"):
        if ans1 == "pip install":
            st.success("Correct Answer! 🎉")
            confetti() 
            st.session_state.quiz_score += 10
        else:
            st.error("Wrong Answer! Sahi javab 'pip install' hai.")
        st.session_state.quiz_step = 2
        st.rerun()

elif st.session_state.quiz_step == 2:
    st.subheader("Question 2: Streamlit app ko local machine par run karne ki sahi command kya hai?")
    ans2 = st.radio("Option chuno:", ["python app.py", "streamlit run app.py", "run streamlit", "start app"])
    
    if st.button("Submit Answer 2"):
        if ans2 == "streamlit run app.py":
            st.success("Correct Answer! 🎉")
            confetti() 
            st.session_state.quiz_score += 10
        else:
            st.error("Wrong Answer! Sahi javab 'streamlit run app.py' hai.")
        st.session_state.quiz_step = 3
        st.rerun()

else:
    st.subheader("🏆 Quiz Finished!")
    st.write(f"Aapka Total Score: **{st.session_state.quiz_score} Points**")
    if st.session_state.quiz_score == 20:
        st.success("Wow! Aapne saare sahi javab diye! You are a Pro Coder! 🚀")
        confetti() 
        
    if st.button("Play Again"):
        st.session_state.quiz_score = 0
        st.session_state.quiz_step = 1
        st.rerun()

st.divider()

# =========================================================================
# FEATURE 3: Anti-Crash ChatGPT-Style AI Photo Editor
# =========================================================================
st.header("📸 ChatGPT-Style AI Photo Editor")
st.write("Apni koi bhi photo upload karo aur AI se use transform karwao.")

# Image ko Base64 me badalne ka function (GPT-4o Vision ke liye)
def get_base64_of_image(image_file):
    buffered = io.BytesIO()
    image_file.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

uploaded_file = st.file_uploader("Upload your photo", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Pillow ka use karke photo ko auto-crop aur square banana taaki OpenAI crash na ho
    original_image = Image.open(uploaded_file)
    square_image = ImageOps.fit(original_image, (512, 512), Image.Resampling.LANCZOS)
    
    # Screen par user ko square photo dikhana
    st.image(square_image, caption="Your Formatted Square Photo", width=250)
    
    user_instruction = st.text_input(
        "AI ko batao photo me kya badalna hai:", 
        placeholder="e.g., 'Add a defender car with my photo and change my body to muscular'"
    )
    
    if st.button("✨ Apply AI Transformation"):
        if not client:
            st.error("Please sidebar me valid OpenAI API Key dale.")
        elif not user_instruction:
            st.warning("Pehle instruction type karo!")
        else:
            with st.spinner("Aapki photo analyze ho rahi hai aur scene create ho raha hai..."):
                try:
                    # Square image ko base64 me badalna
                    base64_image = get_base64_of_image(square_image)
                    
                    # Phase 1: GPT-4o Vision analysis
                    vision_response = client.chat.completions.create(
                        model="gpt-4o",
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "text", 
                                        "text": f"Analyze this image in detail. Then, create a highly detailed, descriptive image generation prompt that modifies this image according to this instruction: '{user_instruction}'. Maintain the original person's core facial features, hairstyle, and ethnicity so they look like the same person, but completely transform the setting, body, and style as requested. Only output the final DALL-E prompt."
                                    },
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": f"data:image/jpeg;base64,{base64_image}"
                                        }
                                    }
                                ]
                            }
                        ],
                        max_tokens=300
                    )
                    
                    optimized_prompt = vision_response.choices.message.content
                    
                    # Phase 2: DALL-E 3 Image Generation
                    dalle_response = client.images.generate(
                        model="dall-e-3",
                        prompt=optimized_prompt,
                        n=1,
                        size="1024x1024"
                    )
                    
                    final_image_url = dalle_response.data.url
                    
                    # Screen par result dikhana
                    st.subheader("🖼️ ChatGPT Generated Result:")
                    st.image(final_image_url, use_container_width=True)
                    
                    # Download button setup
                    img_data = requests.get(final_image_url).content
                    st.download_button(
                        label="📥 Download Result Image",
                        data=img_data,
                        file_name="ai_transformed_image.png",
                        mime="image/png"
                    )
                    
                except Exception as e:
                    st.error(f"Kuch gadbad hui: {e}")
                    # ==========================================
# 📷 PHOTO EDITING SECTION (ADDED BY ABHIRAJ)
# ==========================================
import streamlit as st
from PIL import Image, ImageOps, ImageEnhance

st.write("") # Khali jagah ke liye
st.markdown("---") # Ek sundar si line khinchne ke liye
st.header("📷 Smart Photo Editor")
st.caption("Welcome to Abhiraj's Photo Editing Zone!")

# 1. Photo upload karne ka option
uploaded_file = st.file_uploader("Apni photo yahan upload karein", type=["jpg", "jpeg", "png"], key="photo_editor_upload")

if uploaded_file is not None:
    # Photo ko open karna
    img = Image.open(uploaded_file)
    st.image(img, caption='Aapki Original Photo', use_container_width=True)
    
    # 2. Editing ke options dikhana
    edit_option = st.selectbox(
        'Aapko photo mein kya badlav karna hai?',
        ['Kuch nahi', 'Black & White (B&W)', 'Photo ko Ulta karein (Flip)', 'Ujala badhayein (Brightness)'],
        key="photo_editor_select"
    )
    
    # 3. Har option ke hisab se photo edit karna
    if edit_option == 'Black & White (B&W)':
        edited_img = ImageOps.grayscale(img)
        st.image(edited_img, caption='Edited Photo', use_container_width=True)
        
    elif edit_option == 'Photo ko Ulta karein (Flip)':
        edited_img = img.transpose(Image.FLIP_LEFT_RIGHT)
        st.image(edited_img, caption='Edited Photo', use_container_width=True)
        
    elif edit_option == 'Ujala badhayein (Brightness)':
        enhancer = ImageEnhance.Brightness(img)
        edited_img = enhancer.enhance(1.5) # 50% zyada brightness
        st.image(edited_img, caption='Edited Photo', use_container_width=True)