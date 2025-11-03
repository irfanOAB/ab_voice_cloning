"""
Demo script for Ananya Birla Voice Cloning
Quick test to verify everything works
"""

def run_demo():
    print("🎵 Ananya Birla Voice Cloning Demo")
    print("=" * 40)
    
    try:
        # Test imports
        print("📦 Testing imports...")
        from audio_scraper import AnanyaBirlaAudioScraper
        from voice_cloner import AnanyaBirlaVoiceCloner, VoiceCloneConfig
        print("✅ All imports successful!")
        
        # Test scraper initialization
        print("\n🔍 Testing scraper...")
        scraper = AnanyaBirlaAudioScraper("demo_audio")
        print("✅ Scraper initialized!")
        
        # Test voice cloner initialization
        print("\n🤖 Testing voice cloner...")
        config = VoiceCloneConfig()
        cloner = AnanyaBirlaVoiceCloner(config)
        print("✅ Voice cloner initialized!")
        
        print("\n🎉 Demo completed successfully!")
        print("\nNext steps:")
        print("1. Run scraper to collect audio: scraper.run_full_scrape()")
        print("2. Load TTS model: cloner.load_tts_model()")
        print("3. Prepare reference audio: cloner.prepare_reference_audio()")
        print("4. Clone voice: cloner.clone_voice('Your text here', 'output.wav')")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please install required packages: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    run_demo()
