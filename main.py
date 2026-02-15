import streamlit as st
import cv2
import numpy as np
from PIL import Image
# import google.generativeai as genai # Configure if using actual API
import pandas as pd
import plotly.express as px
import re

# --- Configuration ---
st.set_page_config(layout="wide", page_title="Advanced Expense Tracker")

# --- Helper Functions ---
def preprocess_image(image):
    """Applies preprocessing techniques to improve OCR accuracy."""
    img = np.array(image)
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    
    # Apply Otsu's thresholding to get a clean black and white image
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    return thresh

def perform_ocr(image):
    """
    Simulates OCR logic tailored to the new receipt structure.                
    """
    # This text mimics the structure of the new image
    return """
    Coffee-Shop
    Lorem ipsum 258
    City Index - 02025
    Tel.: +456-468-987-02
    
    Store: 25896   02-05-2023  11:20 AM
    Server: NY 58/8
    Survey code: 0000-2555-2588-4545-69
    
    Name                      Qty    Price
    Lorem ipsum                1     $21.00
    Lorem ipsum dolor sit      1     $19.00
    Lorem ipsum                1     $15.00
    
    Price                            $55.00
    CASH                             $100.00
    CHANGE                           $45.00
    THANK YOU!
    """

def parse_data(ocr_text):
    """Parses OCR text into a pandas DataFrame using updated Regex for new layout."""
    data = []
    # Updated Regex to find item names and prices in the new layout
    # Looks for text followed by '1' and then a '$' amount
    pattern = r'([a-zA-Z\s]+?)\s+1\s+\$(\d+\.\d{2})'
    
    matches = re.findall(pattern, ocr_text)
    
    for match in matches:
        item = match[0].strip()
        price = float(match[1])
        data.append({'Item': item, 'Price': price})
            
    df = pd.DataFrame(data)
    return df

def get_llm_insights(df):
    """Sends structured data to LLM for advice."""
    total_spend = df['Price'].sum()
    return f"You spent a total of ${total_spend:.2f}. Based on the items, consider reviewing your spending on luxury coffee items."

# --- UI Implementation ---
st.title("☕ Advanced Receipt Analyzer")

with st.sidebar:
    st.header("Upload Receipt")
    uploaded_file = st.file_uploader("Choose a receipt image...", type=["jpg", "jpeg", "png"])
    process_button = st.button("Process Receipt")

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    
    # --- UI LAYOUT ---
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Original Receipt")
        st.image(image, caption='Uploaded Receipt', width=300)

    if process_button:
        with st.spinner("Processing image and analyzing data..."):
            
            # 1. Image Processing
            processed_img = preprocess_image(image)
            
            with col2:
                st.subheader("Preprocessed Image")
                st.image(processed_img, caption="Cleaned Image for OCR", width=300)

            # 2. OCR (Simulated)
            raw_text = perform_ocr(processed_img)
            
            # 3. Data Parsing & Structuring
            df = parse_data(raw_text)
            st.subheader("Structured Line Items")
            st.dataframe(df, use_container_width=True)

            # 4. Expense Categorization & Visualization
            st.subheader("Spending Breakdown")
            if not df.empty:
                fig = px.pie(df, values='Price', names='Item', title='Purchases')
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("No items found. Check image clarity.")

            # 5. LLM Integration
            st.subheader("AI Financial Insights")
            insights = get_llm_insights(df)
            st.info(insights)

else:
    st.info("Please upload a receipt image in the sidebar to begin.")
    