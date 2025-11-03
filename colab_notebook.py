# Ananya Birla Voice Cloning - Google Colab Script
# Run this in Google Colab for complete voice cloning pipeline

# Cell 1: Setup and Installation
def setup_colab():
    import subprocess
    import sys
    
    packages = [
        'yt-dlp', 'beautifulsoup4', 'requests', 'pandas', 
        'librosa', 'soundfile', 'TTS', 'torch', 'torchaudio'
    ]
    
    for package in packages:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    
    print("✅ All packages installed!")

# Cell 2: Import Required Libraries
import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.append('/content')

# Cell 3: Audio Scraping
def run_audio_scraping():
    from audio_scraper import run_scraper_in_colab
    scraper, results = run_scraper_in_colab(max_results=15)
    return scraper, results

# Cell 4: Voice Cloning Setup
def setup_voice_cloning():
    from voice_cloner import setup_voice_cloning_colab
    cloner = setup_voice_cloning_colab()
    return cloner

# Cell 5: Run Complete Pipeline
def run_complete_pipeline():
    print("🎵 Starting Ananya Birla Voice Cloning Pipeline...")
    
    # Step 1: Scrape audio
    print("\n📥 Step 1: Scraping audio data...")
    scraper, scrape_results = run_audio_scraping()
    
    # Step 2: Setup voice cloning
    print("\n🤖 Step 2: Setting up voice cloning...")
    cloner = setup_voice_cloning()
    
    if not cloner:
        print("❌ Failed to setup voice cloning")
        return
    
    # Step 3: Process audio and clone voice
    print("\n🎙️ Step 3: Processing audio and cloning voice...")
    from voice_cloner import demo_voice_cloning
    cloned_paths = demo_voice_cloning(cloner)
    
    print("\n✅ Voice cloning pipeline completed!")
    return scraper, cloner, cloned_paths

# Cell 6: Custom Voice Cloning
def clone_custom_text(text, cloner=None):
    if not cloner:
        cloner = setup_voice_cloning()
    
    output_path = "/content/custom_speech.wav"
    success = cloner.clone_voice(text, output_path)
    
    if success:
        print(f"✅ Generated speech: {output_path}")
        return output_path
    else:
        print("❌ Failed to generate speech")
        return None

# Instructions for Google Colab:
"""
GOOGLE COLAB USAGE INSTRUCTIONS:

1. Create a new Google Colab notebook
2. Copy the audio_scraper.py and voice_cloner.py files to Colab
3. Run the following cells in order:

# Cell 1
setup_colab()

# Cell 2  
exec(open('colab_notebook.py').read())

# Cell 3
scraper, cloner, results = run_complete_pipeline()

# Cell 4 (Optional - Custom text)
custom_audio = clone_custom_text("Your custom text here", cloner)

# Cell 5 (Play generated audio)
import IPython.display as ipd
ipd.Audio("/content/ananya_birla_audio/cloned_speech/cloned_speech_000.wav")
"""
