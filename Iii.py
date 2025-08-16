import streamlit as st
import pyttsx3
from pydub import AudioSegment
import io
import tempfile
import os

def text_to_speech(text, voice_id, rate, volume):
    engine = pyttsx3.init()
    engine.setProperty('voice', voice_id)
    engine.setProperty('rate', rate)  # Lower rate for slow pace
    engine.setProperty('volume', volume)
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
        temp_filename = temp_file.name
    
    try:
        engine.save_to_file(text, temp_filename)
        engine.runAndWait()
        
        with open(temp_filename, 'rb') as f:
            audio_data = f.read()
        
        return io.BytesIO(audio_data)
    finally:
        os.unlink(temp_filename)

def process_audio(audio_file):
    # Convert to AudioSegment
    audio = AudioSegment.from_mp3(audio_file)
    
    # Add subtle effects for warm tone
    audio = audio.set_frame_rate(44100)  # Standard audio quality
    audio = audio.set_channels(1)  # Mono for consistent delivery
    
    # Export as WAV
    processed_file = io.BytesIO()
    audio.export(processed_file, format="wav", parameters=["-ar", "44100"])
    processed_file.seek(0)
    return processed_file

# Streamlit UI
st.set_page_config(page_title="Professional Voiceover Studio")
st.title("🎤 Professional Voice Character Generator")

# Sidebar settings
st.sidebar.header("Voice Character Settings")

# Text input
text = st.text_area("Enter your script:", height=150, 
                    help="Paste your content here for voiceover")

# Voice selection
engine = pyttsx3.init()
voices = engine.getProperty('voices')

# Filter for English male voices (try to find suitable voices)
english_voices = [v for v in voices if 'english' in v.id.lower() or 'EN' in v.id.upper()]
male_voices = [v for v in english_voices if 'male' in v.name.lower()]

# Default to first available male voice
voice_options = [v.id for v in male_voices]
voice_names = [v.name for v in male_voices]

if voice_options:
    selected_voice = st.sidebar.selectbox(
        "Voice Character",
        range(len(voice_options)),
        format_func=lambda x: voice_names[x],
        help="Choose a calm storyteller voice"
    )
else:
    st.error("No suitable voices found on your system. Please install additional voices.")
    st.stop()

# Rate and volume controls
rate = st.sidebar.slider("Speech Speed", 100, 200, 140, 
                        help="Lower for slow, rhythmic pace")
volume = st.sidebar.slider("Voice Volume", 0.5, 1.0, 0.8,
                          help="Adjust for warm tone")

# Main content
if st.button("Generate Voiceover", type="primary"):
    if text.strip():
        with st.spinner('Creating your calming voiceover...'):
            # Generate initial TTS
            audio_file = text_to_speech(text, voice_options[selected_voice], rate, volume)
            
            # Process audio
            processed_file = process_audio(audio_file)
            
            # Display audio player
            st.audio(processed_file, format='audio/wav')
            
            # Download button
            st.download_button(
                label="Download Voiceover (WAV)",
                data=processed_file,
                file_name="calming_voiceover.wav",
                mime="audio/wav"
            )
            
            st.success("✅ Voiceover generated successfully!")
    else:
        st.warning("Please enter some text first")

# Instructions
st.sidebar.markdown("""
### Voice Character Tips:
1. **Calm Storyteller**: Best for narratives and stories
2. **Adjust Rate**: Keep it around 120-140 BPM for relaxing pace
3. **Warm Tone**: Use medium-high volume for clarity
""")
