import os
from dotenv import load_dotenv
from google import genai
import PyPDF2
import pandas as pd

# Load environment variables securely
load_dotenv()

# Initialize the client (Make sure your .env has GEMINI_API_KEY)
client = genai.Client()

def extract_text(uploaded_file):
    """Universal file reader for the 3 most common interview file types."""
    file_type = uploaded_file.name.split('.')[-1].lower()
    
    if file_type == 'txt':
        return uploaded_file.getvalue().decode("utf-8")
    
    elif file_type == 'csv':
        df = pd.read_csv(uploaded_file)
        return df.to_string() # Dump the dataframe to a string for the LLM
    
    elif file_type == 'pdf':
        reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
        
    else:
        return "Unsupported file type."

def ask_llm(prompt, system_instruction="You are a helpful data extraction assistant."):
    """A clean wrapper to call the LLM and return text."""
    try:
        response = client.models.generate_content(
            model='gemini-3.1-flash-lite',
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.2 # Keep it low for deterministic, factual outputs
            )
        )
        return response.text
    except Exception as e:
        return f"API Error: {str(e)}"