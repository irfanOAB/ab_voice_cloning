"""
Ananya Birla Voice Data Scraper
This script scrapes audio content from various sources for voice cloning purposes.
Designed for Google Colab compatibility.
"""

import os
import requests
import yt_dlp
import pandas as pd
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import urljoin, urlparse
import json
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AnanyaBirlaAudioScraper:
    def __init__(self, output_dir="ananya_birla_audio"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        (self.output_dir / "raw_audio").mkdir(exist_ok=True)
        (self.output_dir / "processed_audio").mkdir(exist_ok=True)
        (self.output_dir / "metadata").mkdir(exist_ok=True)
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        self.audio_metadata = []
        
    def search_youtube_videos(self, max_results=50):
        """Search for Ananya Birla videos on YouTube"""
        logger.info("Searching YouTube for Ananya Birla content...")
        
        search_queries = [
            "Ananya Birla songs",
            "Ananya Birla interview",
            "Ananya Birla live performance",
            "Ananya Birla acoustic",
            "Ananya Birla unplugged"
        ]
        
        video_urls = []
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            for query in search_queries:
                try:
                    search_results = ydl.extract_info(
                        f"ytsearch{max_results//len(search_queries)}:{query}",
                        download=False
                    )
                    
                    for entry in search_results.get('entries', []):
                        if entry:
                            video_urls.append({
                                'url': f"https://www.youtube.com/watch?v={entry['id']}",
                                'title': entry.get('title', 'Unknown'),
                                'duration': entry.get('duration', 0),
                                'uploader': entry.get('uploader', 'Unknown')
                            })
                            
                except Exception as e:
                    logger.error(f"Error searching for '{query}': {e}")
                    
                time.sleep(random.uniform(1, 3))  # Rate limiting
        
        logger.info(f"Found {len(video_urls)} YouTube videos")
        return video_urls
    
    def download_youtube_audio(self, video_info, max_duration=600):
        """Download audio from YouTube video"""
        try:
            # Skip very long videos (likely not suitable for voice cloning)
            if video_info.get('duration', 0) > max_duration:
                logger.info(f"Skipping long video: {video_info['title']}")
                return None
            
            # Sanitize filename
            safe_title = "".join(c for c in video_info['title'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
            filename = f"{safe_title[:50]}.wav"
            output_path = self.output_dir / "raw_audio" / filename
            
            if output_path.exists():
                logger.info(f"Audio already exists: {filename}")
                return str(output_path)
            
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': str(output_path.with_suffix('')),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'wav',
                    'preferredquality': '192',
                }],
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([video_info['url']])
            
            if output_path.exists():
                # Store metadata
                metadata = {
                    'filename': filename,
                    'source_url': video_info['url'],
                    'title': video_info['title'],
                    'duration': video_info.get('duration', 0),
                    'uploader': video_info.get('uploader', 'Unknown'),
                    'file_path': str(output_path)
                }
                self.audio_metadata.append(metadata)
                
                logger.info(f"Downloaded: {filename}")
                return str(output_path)
            
        except Exception as e:
            logger.error(f"Error downloading {video_info['url']}: {e}")
            return None
    
    def search_spotify_podcasts(self):
        """Search for Ananya Birla podcast appearances (metadata only)"""
        logger.info("Searching for podcast appearances...")
        
        # This would require Spotify API credentials
        # For now, we'll return known podcast appearances
        known_podcasts = [
            {
                'title': 'Ananya Birla on entrepreneurship podcast',
                'description': 'Interview about her business ventures',
                'platform': 'Spotify',
                'note': 'Requires manual download due to platform restrictions'
            }
        ]
        
        return known_podcasts
    
    def scrape_official_website(self):
        """Scrape official website for audio content"""
        logger.info("Checking official website for audio content...")
        
        try:
            # Check Ananya Birla's official website
            response = self.session.get("https://www.ananyabirla.com", timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            audio_links = []
            
            # Look for audio elements
            for audio_tag in soup.find_all(['audio', 'source']):
                src = audio_tag.get('src')
                if src:
                    audio_links.append(urljoin(response.url, src))
            
            # Look for links to audio files
            for link in soup.find_all('a', href=True):
                href = link['href']
                if any(ext in href.lower() for ext in ['.mp3', '.wav', '.m4a', '.ogg']):
                    audio_links.append(urljoin(response.url, href))
            
            logger.info(f"Found {len(audio_links)} audio links on official website")
            return audio_links
            
        except Exception as e:
            logger.error(f"Error scraping official website: {e}")
            return []
    
    def download_direct_audio(self, url, filename=None):
        """Download audio file directly from URL"""
        try:
            if not filename:
                filename = os.path.basename(urlparse(url).path)
                if not filename or '.' not in filename:
                    filename = f"audio_{int(time.time())}.mp3"
            
            output_path = self.output_dir / "raw_audio" / filename
            
            if output_path.exists():
                logger.info(f"Audio already exists: {filename}")
                return str(output_path)
            
            response = self.session.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"Downloaded direct audio: {filename}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error downloading {url}: {e}")
            return None
    
    def save_metadata(self):
        """Save collected metadata to JSON file"""
        metadata_file = self.output_dir / "metadata" / "audio_metadata.json"
        
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.audio_metadata, f, indent=2, ensure_ascii=False)
        
        # Also save as CSV for easy viewing
        if self.audio_metadata:
            df = pd.DataFrame(self.audio_metadata)
            csv_file = self.output_dir / "metadata" / "audio_metadata.csv"
            df.to_csv(csv_file, index=False)
        
        logger.info(f"Metadata saved to {metadata_file}")
    
    def run_full_scrape(self, max_youtube_results=30):
        """Run the complete scraping process"""
        logger.info("Starting full audio scraping process...")
        
        # 1. Search and download YouTube content
        youtube_videos = self.search_youtube_videos(max_youtube_results)
        
        downloaded_count = 0
        for video in youtube_videos[:max_youtube_results]:  # Limit downloads
            if self.download_youtube_audio(video):
                downloaded_count += 1
            
            # Rate limiting
            time.sleep(random.uniform(2, 5))
        
        logger.info(f"Downloaded {downloaded_count} YouTube audio files")
        
        # 2. Check official website
        website_audio = self.scrape_official_website()
        for audio_url in website_audio:
            self.download_direct_audio(audio_url)
            time.sleep(random.uniform(1, 3))
        
        # 3. Save metadata
        self.save_metadata()
        
        logger.info("Scraping process completed!")
        return {
            'youtube_downloads': downloaded_count,
            'website_audio': len(website_audio),
            'total_files': len(self.audio_metadata),
            'output_directory': str(self.output_dir)
        }

# Google Colab specific functions
def setup_colab_environment():
    """Setup the environment for Google Colab"""
    import subprocess
    import sys
    
    # Install required packages
    packages = [
        'yt-dlp',
        'beautifulsoup4',
        'requests',
        'pandas',
        'librosa',
        'soundfile'
    ]
    
    for package in packages:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    
    print("Environment setup complete!")

def run_scraper_in_colab(max_results=20):
    """Main function to run in Google Colab"""
    # Setup environment
    setup_colab_environment()
    
    # Create scraper instance
    scraper = AnanyaBirlaAudioScraper()
    
    # Run scraping
    results = scraper.run_full_scrape(max_results)
    
    print("\n" + "="*50)
    print("SCRAPING RESULTS")
    print("="*50)
    print(f"YouTube downloads: {results['youtube_downloads']}")
    print(f"Website audio files: {results['website_audio']}")
    print(f"Total files collected: {results['total_files']}")
    print(f"Output directory: {results['output_directory']}")
    
    return scraper, results

# Example usage for Google Colab
if __name__ == "__main__":
    # For local testing
    scraper = AnanyaBirlaAudioScraper()
    results = scraper.run_full_scrape(max_results=10)
    print("Scraping completed:", results)
