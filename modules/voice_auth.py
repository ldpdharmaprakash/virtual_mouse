"""
Voice Authentication Module
Handles voice recognition and speaker authentication.
"""

import numpy as np
import sounddevice as sd
import soundfile as sf
from pathlib import Path
from typing import Tuple, Optional
import pickle
from scipy.spatial.distance import cosine

try:
    import librosa
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False
    print("Warning: librosa not installed. Voice authentication features limited.")

from .utils import Logger, ensure_directory


class VoiceAuthenticator:
    """Handles voice recognition and speaker authentication."""
    
    def __init__(self, data_dir: str = "data/voice_samples", 
                 sample_rate: int = 16000, threshold: float = 0.7):
        """
        Initialize voice authenticator.
        
        Args:
            data_dir: Directory containing voice samples
            sample_rate: Audio sample rate
            threshold: Similarity threshold for authentication
        """
        self.data_dir = ensure_directory(data_dir)
        self.sample_rate = sample_rate
        self.threshold = threshold
        self.logger = Logger("voice_auth")
        
        # Store voice embeddings
        self.voice_embeddings = self._load_voice_embeddings()
        
        self.logger.info("Voice Authenticator initialized")
    
    def _load_voice_embeddings(self) -> dict:
        """Load voice embeddings from data directory."""
        embeddings = {}
        embeddings_file = self.data_dir / "embeddings.pkl"
        
        if embeddings_file.exists():
            with open(embeddings_file, 'rb') as f:
                embeddings = pickle.load(f)
            self.logger.info(f"Loaded {len(embeddings)} voice embeddings")
        
        return embeddings
    
    def _save_voice_embeddings(self):
        """Save voice embeddings to file."""
        embeddings_file = self.data_dir / "embeddings.pkl"
        with open(embeddings_file, 'wb') as f:
            pickle.dump(self.voice_embeddings, f)
        self.logger.info("Voice embeddings saved")
    
    def extract_features(self, audio_data: np.ndarray) -> np.ndarray:
        """
        Extract voice features from audio data.
        
        Args:
            audio_data: Audio data array
            
        Returns:
            Feature vector
        """
        if not LIBROSA_AVAILABLE:
            # Simple fallback: use basic statistics
            features = np.array([
                np.mean(audio_data),
                np.std(audio_data),
                np.max(audio_data),
                np.min(audio_data)
            ])
            return features
        
        try:
            # Extract MFCC features
            mfccs = librosa.feature.mfcc(y=audio_data, sr=self.sample_rate, n_mfcc=13)
            mfccs_mean = np.mean(mfccs, axis=1)
            mfccs_std = np.std(mfccs, axis=1)
            
            # Extract spectral features
            spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=audio_data, sr=self.sample_rate))
            spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(y=audio_data, sr=self.sample_rate))
            zero_crossing_rate = np.mean(librosa.feature.zero_crossing_rate(audio_data))
            
            # Combine features
            features = np.concatenate([
                mfccs_mean,
                mfccs_std,
                [spectral_centroid, spectral_rolloff, zero_crossing_rate]
            ])
            
            return features
        
        except Exception as e:
            self.logger.error(f"Feature extraction error: {str(e)}")
            return np.zeros(29)  # Default feature size
    
    def record_audio(self, duration: int = 3) -> np.ndarray:
        """
        Record audio from microphone.
        
        Args:
            duration: Recording duration in seconds
            
        Returns:
            Audio data array
        """
        self.logger.info(f"Recording audio for {duration} seconds...")
        print(f"Recording... Speak now for {duration} seconds!")
        
        try:
            audio_data = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype='float32'
            )
            sd.wait()
            
            self.logger.info("Recording completed")
            return audio_data.flatten()
        
        except Exception as e:
            self.logger.error(f"Recording error: {str(e)}")
            return np.array([])
    
    def register_user(self, username: str, num_samples: int = 3) -> bool:
        """
        Register a new user for voice authentication.
        
        Args:
            username: Username to register
            num_samples: Number of voice samples to collect
            
        Returns:
            True if registration successful, False otherwise
        """
        try:
            self.logger.info(f"Registering voice for user: {username}")
            print(f"\nVoice Registration for {username}")
            print("=" * 50)
            
            user_dir = self.data_dir / username
            user_dir.mkdir(exist_ok=True)
            
            embeddings = []
            
            for i in range(num_samples):
                print(f"\nSample {i+1}/{num_samples}")
                print("Please say: 'My voice is my password'")
                input("Press Enter when ready...")
                
                audio_data = self.record_audio(duration=3)
                
                if len(audio_data) == 0:
                    self.logger.error("Failed to record audio")
                    continue
                
                # Save audio sample
                sample_path = user_dir / f"sample_{i+1}.wav"
                sf.write(str(sample_path), audio_data, self.sample_rate)
                
                # Extract features
                features = self.extract_features(audio_data)
                embeddings.append(features)
                
                print(f"Sample {i+1} recorded successfully!")
            
            if len(embeddings) > 0:
                # Average embeddings
                avg_embedding = np.mean(embeddings, axis=0)
                self.voice_embeddings[username] = avg_embedding
                self._save_voice_embeddings()
                
                self.logger.info(f"Voice registration completed for {username}")
                print(f"\n✓ Voice registration successful for {username}!")
                return True
            else:
                self.logger.error("No valid samples recorded")
                return False
        
        except Exception as e:
            self.logger.error(f"Registration error: {str(e)}")
            return False
    
    def authenticate(self, audio_data: np.ndarray = None, 
                    duration: int = 3) -> Tuple[bool, Optional[str], float]:
        """
        Authenticate user from voice.
        
        Args:
            audio_data: Audio data (if None, will record from microphone)
            duration: Recording duration if audio_data is None
            
        Returns:
            Tuple of (authenticated, username, confidence)
        """
        try:
            if audio_data is None:
                print("Please say: 'My voice is my password'")
                audio_data = self.record_audio(duration)
            
            if len(audio_data) == 0:
                return False, None, 0.0
            
            # Extract features
            features = self.extract_features(audio_data)
            
            # Compare with registered users
            best_match = None
            best_similarity = 0.0
            
            for username, embedding in self.voice_embeddings.items():
                # Calculate cosine similarity
                similarity = 1 - cosine(features, embedding)
                
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = username
            
            if best_match and best_similarity >= self.threshold:
                self.logger.info(f"Voice authenticated: {best_match} (confidence: {best_similarity:.2f})")
                return True, best_match, best_similarity
            else:
                self.logger.warning(f"Voice authentication failed (best: {best_similarity:.2f})")
                return False, None, best_similarity
        
        except Exception as e:
            self.logger.error(f"Authentication error: {str(e)}")
            return False, None, 0.0
    
    def verify_user(self, username: str, audio_data: np.ndarray = None) -> Tuple[bool, float]:
        """
        Verify if audio matches specific user.
        
        Args:
            username: Username to verify
            audio_data: Audio data (if None, will record)
            
        Returns:
            Tuple of (verified, confidence)
        """
        authenticated, matched_user, confidence = self.authenticate(audio_data)
        
        if authenticated and matched_user == username:
            return True, confidence
        else:
            return False, confidence
