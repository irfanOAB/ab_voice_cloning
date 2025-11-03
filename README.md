# Ananya Birla Voice Cloning Project

This project creates a voice cloning model of Ananya Birla using open-source AI technologies. It includes audio scraping, preprocessing, and voice synthesis capabilities optimized for Google Colab.

## 🎯 Features

- **Audio Scraping**: Automatically scrapes Ananya Birla's audio content from YouTube and other sources
- **Voice Cloning**: Uses Coqui TTS (XTTS v2) for high-quality voice synthesis
- **Google Colab Ready**: Fully compatible with Google Colab environment
- **Audio Processing**: Advanced preprocessing including noise reduction and normalization
- **Quality Evaluation**: Basic voice similarity scoring

## 🚀 Quick Start (Google Colab)

### Method 1: Direct Upload
1. Open Google Colab
2. Upload all project files to Colab
3. Run the setup and pipeline

### Method 2: GitHub Clone
```python
# In Google Colab
!git clone <your-repo-url>
%cd ab_voice_cloning
```

### Step-by-Step Colab Usage

```python
# Cell 1: Install dependencies
!pip install yt-dlp beautifulsoup4 requests pandas librosa soundfile TTS torch torchaudio

# Cell 2: Import and setup
exec(open('colab_notebook.py').read())
setup_colab()

# Cell 3: Run complete pipeline
scraper, cloner, results = run_complete_pipeline()

# Cell 4: Generate custom speech
custom_text = "Hello, this is a test of voice cloning technology."
audio_path = clone_custom_text(custom_text, cloner)

# Cell 5: Play generated audio
import IPython.display as ipd
ipd.Audio(audio_path)
```

## 📁 Project Structure

```
ab_voice_cloning/
├── audio_scraper.py          # Audio scraping functionality
├── voice_cloner.py           # Voice cloning implementation
├── colab_notebook.py         # Google Colab integration
├── requirements.txt          # Python dependencies
├── README.md                # This file
└── ananya_birla_audio/      # Generated during scraping
    ├── raw_audio/           # Original scraped audio
    ├── processed_audio/     # Cleaned and processed audio
    ├── cloned_speech/       # Generated voice clones
    └── metadata/            # Audio metadata and logs
```

## 🔧 Components

### Audio Scraper (`audio_scraper.py`)
- Searches YouTube for Ananya Birla content
- Downloads audio in optimal quality
- Checks official websites for audio content
- Handles rate limiting and error recovery
- Saves comprehensive metadata

### Voice Cloner (`voice_cloner.py`)
- Uses Coqui TTS XTTS v2 model
- Preprocesses audio for optimal quality
- Supports batch voice generation
- Includes basic quality evaluation
- Handles multiple audio formats

### Colab Integration (`colab_notebook.py`)
- Simplified functions for Colab usage
- Complete pipeline automation
- Interactive voice generation
- Audio playback integration

## 🎛️ Configuration

### Voice Clone Config
```python
config = VoiceCloneConfig(
    sample_rate=22050,          # Audio sample rate
    max_audio_length=30,        # Max clip length (seconds)
    min_audio_length=3,         # Min clip length (seconds)
    target_db=-20.0,           # Target loudness
    model_name="tts_models/multilingual/multi-dataset/xtts_v2",
    language="en",              # Target language
    output_format="wav"         # Output audio format
)
```

### Scraper Settings
```python
scraper = AnanyaBirlaAudioScraper(output_dir="ananya_birla_audio")
results = scraper.run_full_scrape(max_youtube_results=20)
```

## 🎵 Usage Examples

### Basic Voice Cloning
```python
from voice_cloner import AnanyaBirlaVoiceCloner

cloner = AnanyaBirlaVoiceCloner()
cloner.setup_environment()
cloner.load_tts_model()

# Prepare reference audio
cloner.prepare_reference_audio("raw_audio/", "processed_audio/")

# Clone voice
cloner.clone_voice("Hello world!", "output.wav")
```

### Batch Processing
```python
texts = [
    "Welcome to my music world.",
    "I hope you enjoy these songs.",
    "Thank you for your support."
]

output_paths = cloner.batch_clone_voice(texts, "output_dir/")
```

### Quality Evaluation
```python
evaluation = cloner.evaluate_voice_quality(
    "generated_speech.wav", 
    "reference_audio.wav"
)
print(f"Similarity score: {evaluation['similarity_score']:.3f}")
```

## 🛠️ Local Installation

```bash
# Clone repository
git clone <repo-url>
cd ab_voice_cloning

# Install dependencies
pip install -r requirements.txt

# Run scraper
python audio_scraper.py

# Run voice cloning
python voice_cloner.py
```

## ⚠️ Important Notes

### Legal Considerations
- This project is for educational and research purposes
- Ensure you have proper permissions for voice cloning
- Respect copyright and privacy laws
- Use responsibly and ethically

### Technical Requirements
- **GPU Recommended**: Voice cloning works much faster with GPU
- **Storage**: Allow ~1-2GB for audio data and models
- **Internet**: Required for downloading models and scraping audio
- **RAM**: Minimum 4GB, 8GB+ recommended

### Limitations
- Quality depends on reference audio quantity and quality
- Works best with clear, high-quality speech samples
- May require fine-tuning for optimal results
- Processing time varies based on hardware

## 🔍 Troubleshooting

### Common Issues

**Model Loading Errors**
```python
# Try clearing cache and reinstalling
!pip uninstall TTS -y
!pip install TTS --no-cache-dir
```

**Audio Quality Issues**
- Ensure reference audio is clear and noise-free
- Use multiple reference samples for better results
- Adjust preprocessing parameters

**Memory Errors**
- Reduce batch size
- Use shorter audio clips
- Clear GPU memory between runs

### Debug Mode
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📊 Performance Tips

1. **Use GPU**: Enable GPU in Colab (Runtime → Change runtime type → GPU)
2. **Quality Audio**: Use high-quality reference audio (22kHz+)
3. **Multiple Samples**: Provide diverse reference audio samples
4. **Preprocessing**: Let the system preprocess audio automatically
5. **Batch Processing**: Process multiple texts together for efficiency

## 🤝 Contributing

Feel free to contribute improvements:
- Better audio preprocessing
- Additional scraping sources
- Quality evaluation metrics
- UI improvements
- Documentation updates

## 📄 License

This project is for educational purposes. Please respect all applicable laws and platform terms of service.

---

**Happy Voice Cloning! 🎤✨**
