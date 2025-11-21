import streamlit as st
from dotenv import load_dotenv
import os
import google.generativeai as genai
from youtube_transcript_api import YouTubeTranscriptApi

# Load environment variables
load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Prompt for Gemini
PROMPT = """You are a YouTube video summarizer.
Take the transcript text and summarize the entire video clearly,
providing the important points in 200–250 words as bullet points.
Here is the transcript text:
"""

# Function to extract transcript
def extract_transcript_details(youtube_video_url):
    try:
        # Extract video ID (works for most YouTube links)
        if "v=" in youtube_video_url:
            video_id = youtube_video_url.split("v=")[1].split("&")[0]
        elif "youtu.be/" in youtube_video_url:
            video_id = youtube_video_url.split("youtu.be/")[1].split("?")[0]
        else:
            raise ValueError("Invalid YouTube link format")

        # Fetch transcript
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)

        # Combine transcript text
        transcript_text = " ".join([t["text"] for t in transcript_list])

        return transcript_text

    except Exception as e:
        raise Exception(f"Error extracting transcript: {e}")

# Function to generate summary using Gemini
def generate_gemini_summary(transcript_text, prompt):
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt + transcript_text)
    return response.text

# Streamlit UI
st.title("🎥 YouTube Transcript → Detailed Notes Converter")

youtube_link = st.text_input("Enter YouTube Video Link:")

if youtube_link:
    # Extract video thumbnail
    if "v=" in youtube_link:
        video_id = youtube_link.split("v=")[1].split("&")[0]
    elif "youtu.be/" in youtube_link:
        video_id = youtube_link.split("youtu.be/")[1].split("?")[0]
    else:
        video_id = None

    if video_id:
        st.image(f"http://img.youtube.com/vi/{video_id}/0.jpg", use_column_width=True)

if st.button("Get Detailed Notes"):
    try:
        transcript_text = extract_transcript_details(youtube_link)
        if transcript_text:
            summary = generate_gemini_summary(transcript_text, PROMPT)
            st.subheader("📝 Detailed Notes Summary:")
            st.write(summary)
    except Exception as e:
        st.error(str(e))
