"""
Ananya Birla Voice Cloning Implementation
Uses Coqui TTS for high-quality voice cloning
Designed for Google Colab compatibility
"""

import os
import torch
import torchaudio
import librosa
import soundfile as sf
import numpy as np
from pathlib import Path
import json
import logging
from typing import List, Dict, Optional
import subprocess
import sys
from dataclasses import dataclass

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class VoiceCloneConfig:
    """Configuration for voice cloning"""
    sample_rate: int = 22050
    max_audio_length: int = 30  # seconds
    min_audio_length: int = 3   # seconds
    target_db: float = -20.0    # Target loudness in dB
    model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"
    language: str = "en"
    output_format: str = "wav"

class AudioPreprocessor:
    """Handles audio preprocessing for voice cloning"""
    
    def __init__(self, config: VoiceCloneConfig):
        self.config = config
    
    def load_audio(self, file_path: str) -> tuple:
        """Load audio file and return waveform and sample rate"""
        try:
            # Use librosa for robust audio loading
            waveform, sr = librosa.load(file_path, sr=self.config.sample_rate)
            return waveform, sr
        except Exception as e:
            logger.error(f"Error loading audio {file_path}: {e}")
            return None, None
    
    def normalize_audio(self, waveform: np.ndarray) -> np.ndarray:
        """Normalize audio to target dB level"""
        # Calculate RMS and target RMS
        rms = np.sqrt(np.mean(waveform**2))
        if rms == 0:
            return waveform
        
        target_rms = 10**(self.config.target_db / 20)
        scaling_factor = target_rms / rms
        
        # Apply scaling with clipping protection
        normalized = waveform * scaling_factor
        return np.clip(normalized, -1.0, 1.0)
    
    def remove_silence(self, waveform: np.ndarray, sr: int) -> np.ndarray:
        """Remove silence from beginning and end of audio"""
        # Use librosa to detect non-silent intervals
        intervals = librosa.effects.split(waveform, top_db=20)
        
        if len(intervals) == 0:
            return waveform
        
        # Concatenate non-silent intervals
        trimmed_parts = []
        for start, end in intervals:
            trimmed_parts.append(waveform[start:end])
        
        return np.concatenate(trimmed_parts) if trimmed_parts else waveform
    
    def split_long_audio(self, waveform: np.ndarray, sr: int) -> List[np.ndarray]:
        """Split long audio into smaller chunks"""
        duration = len(waveform) / sr
        
        if duration <= self.config.max_audio_length:
            return [waveform]
        
        # Split into overlapping chunks
        chunk_samples = int(self.config.max_audio_length * sr)
        overlap_samples = int(2 * sr)  # 2 second overlap
        
        chunks = []
        start = 0
        
        while start < len(waveform):
            end = min(start + chunk_samples, len(waveform))
            chunk = waveform[start:end]
            
            # Only keep chunks that are long enough
            if len(chunk) / sr >= self.config.min_audio_length:
                chunks.append(chunk)
            
            start += chunk_samples - overlap_samples
            
            if end == len(waveform):
                break
        
        return chunks
    
    def process_audio_file(self, input_path: str, output_dir: str) -> List[str]:
        """Process a single audio file and return paths to processed chunks"""
        logger.info(f"Processing audio file: {input_path}")
        
        # Load audio
        waveform, sr = self.load_audio(input_path)
        if waveform is None:
            return []
        
        # Remove silence
        waveform = self.remove_silence(waveform, sr)
        
        # Normalize
        waveform = self.normalize_audio(waveform)
        
        # Split if too long
        chunks = self.split_long_audio(waveform, sr)
        
        # Save processed chunks
        output_paths = []
        base_name = Path(input_path).stem
        
        for i, chunk in enumerate(chunks):
            if len(chunk) / sr >= self.config.min_audio_length:
                output_filename = f"{base_name}_chunk_{i:03d}.wav"
                output_path = Path(output_dir) / output_filename
                
                sf.write(output_path, chunk, sr)
                output_paths.append(str(output_path))
                logger.info(f"Saved processed chunk: {output_filename}")
        
        return output_paths

class AnanyaBirlaVoiceCloner:
    """Main voice cloning class using Coqui TTS"""
    
    def __init__(self, config: VoiceCloneConfig = None):
        self.config = config or VoiceCloneConfig()
        self.preprocessor = AudioPreprocessor(self.config)
        self.tts_model = None
        self.reference_audio_paths = []
        
    def setup_environment(self):
        """Install and setup required packages for Colab"""
        logger.info("Setting up voice cloning environment...")
        
        packages = [
            'TTS',
            'librosa',
            'soundfile',
            'torch',
            'torchaudio',
            'numpy',
            'scipy'
        ]
        
        for package in packages:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                logger.info(f"Installed {package}")
            except Exception as e:
                logger.error(f"Failed to install {package}: {e}")
    
    def load_tts_model(self):
        """Load the Coqui TTS model"""
        try:
            from TTS.api import TTS
            
            logger.info(f"Loading TTS model: {self.config.model_name}")
            
            # Initialize TTS with the specified model
            self.tts_model = TTS(
                model_name=self.config.model_name,
                progress_bar=True
            )
            
            logger.info("TTS model loaded successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Error loading TTS model: {e}")
            return False
    
    def prepare_reference_audio(self, raw_audio_dir: str, processed_audio_dir: str):
        """Prepare reference audio files for voice cloning"""
        logger.info("Preparing reference audio files...")
        
        raw_dir = Path(raw_audio_dir)
        processed_dir = Path(processed_audio_dir)
        processed_dir.mkdir(exist_ok=True)
        
        # Process all audio files in the raw directory
        all_processed_paths = []
        
        for audio_file in raw_dir.glob("*.wav"):
            processed_paths = self.preprocessor.process_audio_file(
                str(audio_file), 
                str(processed_dir)
            )
            all_processed_paths.extend(processed_paths)
        
        # Also process mp3 files
        for audio_file in raw_dir.glob("*.mp3"):
            processed_paths = self.preprocessor.process_audio_file(
                str(audio_file), 
                str(processed_dir)
            )
            all_processed_paths.extend(processed_paths)
        
        self.reference_audio_paths = all_processed_paths
        logger.info(f"Prepared {len(self.reference_audio_paths)} reference audio chunks")
        
        return self.reference_audio_paths
    
    def clone_voice(self, text: str, output_path: str, speaker_wav: str = None) -> bool:
        """Clone voice with given text"""
        try:
            if not self.tts_model:
                logger.error("TTS model not loaded. Call load_tts_model() first.")
                return False
            
            # Use provided speaker wav or select best reference audio
            if speaker_wav is None:
                if not self.reference_audio_paths:
                    logger.error("No reference audio available")
                    return False
                speaker_wav = self.reference_audio_paths[0]  # Use first reference
            
            logger.info(f"Generating speech for: '{text[:50]}...'")
            
            # Generate speech
            self.tts_model.tts_to_file(
                text=text,
                speaker_wav=speaker_wav,
                language=self.config.language,
                file_path=output_path
            )
            
            logger.info(f"Voice cloning completed: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error during voice cloning: {e}")
            return False
    
    def batch_clone_voice(self, texts: List[str], output_dir: str) -> List[str]:
        """Clone voice for multiple texts"""
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        output_paths = []
        
        for i, text in enumerate(texts):
            output_filename = f"cloned_speech_{i:03d}.wav"
            output_path = output_dir / output_filename
            
            if self.clone_voice(text, str(output_path)):
                output_paths.append(str(output_path))
        
        return output_paths
    
    def evaluate_voice_quality(self, generated_audio_path: str, reference_audio_path: str) -> Dict:
        """Basic voice quality evaluation"""
        try:
            # Load both audio files
            gen_wav, gen_sr = librosa.load(generated_audio_path, sr=self.config.sample_rate)
            ref_wav, ref_sr = librosa.load(reference_audio_path, sr=self.config.sample_rate)
            
            # Extract basic features for comparison
            gen_mfcc = librosa.feature.mfcc(y=gen_wav, sr=gen_sr, n_mfcc=13)
            ref_mfcc = librosa.feature.mfcc(y=ref_wav, sr=ref_sr, n_mfcc=13)
            
            # Calculate similarity (simplified)
            gen_mean = np.mean(gen_mfcc, axis=1)
            ref_mean = np.mean(ref_mfcc, axis=1)
            
            similarity = np.corrcoef(gen_mean, ref_mean)[0, 1]
            
            evaluation = {
                'similarity_score': float(similarity) if not np.isnan(similarity) else 0.0,
                'generated_duration': len(gen_wav) / gen_sr,
                'reference_duration': len(ref_wav) / ref_sr,
                'generated_file': generated_audio_path,
                'reference_file': reference_audio_path
            }
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Error evaluating voice quality: {e}")
            return {'error': str(e)}

# Google Colab specific functions
def setup_voice_cloning_colab():
    """Complete setup for voice cloning in Google Colab"""
    cloner = AnanyaBirlaVoiceCloner()
    cloner.setup_environment()
    
    if cloner.load_tts_model():
        print("✅ Voice cloning environment ready!")
        return cloner
    else:
        print("❌ Failed to setup voice cloning environment")
        return None

def demo_voice_cloning(cloner, audio_dir="ananya_birla_audio"):
    """Demo function for voice cloning"""
    # Prepare reference audio
    raw_audio_dir = f"{audio_dir}/raw_audio"
    processed_audio_dir = f"{audio_dir}/processed_audio"
    
    reference_paths = cloner.prepare_reference_audio(raw_audio_dir, processed_audio_dir)
    
    if not reference_paths:
        print("❌ No reference audio found. Run the scraper first!")
        return
    
    # Demo texts to clone
    demo_texts = [
        "Hello, this is Ananya Birla speaking.",
        "I'm excited to share my music with you.",
        "Thank you for listening to my songs.",
        "Music is my passion and I love creating new melodies."
    ]
    
    # Generate cloned speech
    output_dir = f"{audio_dir}/cloned_speech"
    cloned_paths = cloner.batch_clone_voice(demo_texts, output_dir)
    
    print(f"✅ Generated {len(cloned_paths)} cloned speech samples!")
    
    # Evaluate quality
    if cloned_paths and reference_paths:
        evaluation = cloner.evaluate_voice_quality(cloned_paths[0], reference_paths[0])
        print(f"Voice similarity score: {evaluation.get('similarity_score', 'N/A'):.3f}")
    
    return cloned_paths

# Example usage
if __name__ == "__main__":
    # For local testing
    config = VoiceCloneConfig()
    cloner = AnanyaBirlaVoiceCloner(config)
    
    # This would be run after scraping audio
    print("Voice cloning module ready. Run scraper first to collect audio data.")
