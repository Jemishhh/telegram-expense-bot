import os
import tempfile
import base64
import asyncio
import google.generativeai as genai
from pydub import AudioSegment
from config import Config

class VoiceHandler:
    def __init__(self):
        # Initialize Google Gemini for speech recognition
        print("🔄 Initializing Google Gemini speech recognition...")
        try:
            if not Config.GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY not found in environment variables")
            
            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            print("✅ Google Gemini speech recognition initialized successfully")
        except Exception as e:
            print(f"⚠️ Error initializing Gemini speech recognition: {e}")
            print("💡 Make sure GEMINI_API_KEY is set in your .env file")
            raise
    
    def transcribe_voice(self, voice_file_path):
        """Transcribe voice message to text using Google Speech Recognition (fallback to free API)"""
        try:
            print("🔄 Converting audio for speech recognition...")
            
            # Since Gemini 0.3.2 doesn't support audio files, fall back to speech_recognition
            import speech_recognition as sr
            
            # Initialize recognizer if not already done
            if not hasattr(self, 'recognizer'):
                self.recognizer = sr.Recognizer()
                self.recognizer.energy_threshold = 300
                self.recognizer.dynamic_energy_threshold = True
                self.recognizer.pause_threshold = 0.8
                self.recognizer.phrase_threshold = 0.3
            
            wav_path = None
            
            try:
                # Convert audio to WAV format for speech_recognition
                audio = AudioSegment.from_file(voice_file_path)
                
                # Normalize audio for better recognition
                audio = audio.normalize()
                
                # Convert to mono if stereo
                if audio.channels > 1:
                    audio = audio.set_channels(1)
                
                # Set sample rate to 16kHz (optimal for speech recognition)
                audio = audio.set_frame_rate(16000)
                
                # Export as WAV
                wav_path = voice_file_path.rsplit('.', 1)[0] + '.wav'
                audio.export(wav_path, format="wav")
                print("✅ Audio conversion successful")
                
            except Exception as e:
                print(f"⚠️ Audio conversion failed: {e}")
                # Try using original file directly
                wav_path = voice_file_path
            
            # Transcribe using Google Speech Recognition
            try:
                print("🎤 Transcribing audio with Google Speech API...")
                
                with sr.AudioFile(wav_path) as source:
                    # Adjust for ambient noise
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    
                    # Record the audio data
                    audio_data = self.recognizer.record(source)
                
                # Multiple recognition attempts with different languages
                recognition_attempts = [
                    {'language': 'en-US', 'show_all': False},
                    {'language': 'en-IN', 'show_all': False},  # Indian English
                    {'language': 'hi-IN', 'show_all': False},  # Hindi
                ]
                
                for attempt in recognition_attempts:
                    try:
                        print(f"🔍 Trying recognition with language: {attempt['language']}")
                        
                        # Get transcription
                        text = self.recognizer.recognize_google(
                            audio_data, 
                            language=attempt['language']
                        )
                        
                        if text and len(text.strip()) > 0:
                            print(f"✅ Speech recognition successful: '{text}'")
                            
                            # Use Gemini to improve and clean up the transcription
                            try:
                                print("🧠 Enhancing transcription with Gemini...")
                                enhancement_prompt = f"""
                                The following text was transcribed from a voice message about expenses or payments. 
                                Please clean it up, fix any obvious errors, and make it more readable while keeping the original meaning:
                                
                                Original transcription: "{text}"
                                
                                Please return only the cleaned up text, no additional commentary.
                                Focus on expense-related terms like amounts, people names, and expense descriptions.
                                """
                                
                                response = self.model.generate_content(enhancement_prompt)
                                
                                if response and response.text:
                                    enhanced_text = response.text.strip()
                                    print(f"✅ Gemini enhancement successful: '{enhanced_text}'")
                                    text = enhanced_text
                                
                            except Exception as enhance_error:
                                print(f"⚠️ Gemini enhancement failed, using original: {enhance_error}")
                                # Continue with original text
                            
                            # Clean up WAV file if we created one
                            if wav_path != voice_file_path and os.path.exists(wav_path):
                                os.unlink(wav_path)
                            
                            return text.strip()
                            
                    except sr.UnknownValueError:
                        print(f"❌ Could not understand audio with {attempt['language']}")
                        continue
                    except sr.RequestError as e:
                        print(f"❌ Request error with {attempt['language']}: {e}")
                        continue
                
                # If all attempts failed
                print("❌ All recognition attempts failed")
                
            except Exception as e:
                print(f"❌ Error during speech recognition: {e}")
                import traceback
                traceback.print_exc()
            
            # Clean up WAV file if we created one
            if wav_path and wav_path != voice_file_path and os.path.exists(wav_path):
                try:
                    os.unlink(wav_path)
                except:
                    pass
            
            return "UNCLEAR_AUDIO"
            
        except ImportError:
            print("❌ SpeechRecognition library not available")
            print("💡 Install with: pip install SpeechRecognition")
            return "LIBRARY_ERROR"
        except Exception as e:
            print(f"❌ Error transcribing voice: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    async def process_telegram_voice(self, bot, voice_message):
        """Process voice message from Telegram with retry logic"""
        temp_path = None
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                print(f"📥 Processing voice message (file_id: {voice_message.file_id}) - Attempt {attempt + 1}/{max_retries}")
                
                # Get voice file info with timeout
                try:
                    voice_file = await bot.get_file(voice_message.file_id)
                    print(f"📁 Voice file info: {voice_file.file_path}")
                except Exception as e:
                    print(f"❌ Failed to get file info (attempt {attempt + 1}): {e}")
                    if attempt == max_retries - 1:
                        return "NETWORK_ERROR"
                    await asyncio.sleep(2)  # Wait before retry
                    continue
                
                # Create temporary file
                with tempfile.NamedTemporaryFile(suffix='.ogg', delete=False) as temp_file:
                    temp_path = temp_file.name
                
                print(f"⬇️ Downloading voice file to: {temp_path}")
                
                # Download with timeout and retry logic
                try:
                    # Use a shorter timeout for download
                    import asyncio
                    await asyncio.wait_for(
                        voice_file.download_to_drive(temp_path),
                        timeout=30.0  # 30 second timeout
                    )
                    print("✅ Voice file downloaded successfully")
                    
                except asyncio.TimeoutError:
                    print(f"⏰ Download timeout (attempt {attempt + 1})")
                    if temp_path and os.path.exists(temp_path):
                        os.unlink(temp_path)
                    if attempt == max_retries - 1:
                        return "NETWORK_ERROR"
                    await asyncio.sleep(2)
                    continue
                    
                except Exception as e:
                    print(f"❌ Download failed (attempt {attempt + 1}): {e}")
                    if temp_path and os.path.exists(temp_path):
                        os.unlink(temp_path)
                    if attempt == max_retries - 1:
                        return "NETWORK_ERROR"
                    await asyncio.sleep(2)
                    continue
                
                # Check file size
                if not os.path.exists(temp_path):
                    print("❌ Downloaded file doesn't exist")
                    if attempt == max_retries - 1:
                        return "NETWORK_ERROR"
                    continue
                
                file_size = os.path.getsize(temp_path)
                print(f"📊 Downloaded file size: {file_size} bytes")
                
                if file_size == 0:
                    print("❌ Downloaded file is empty")
                    os.unlink(temp_path)
                    if attempt == max_retries - 1:
                        return "NETWORK_ERROR"
                    await asyncio.sleep(2)
                    continue
                
                # File downloaded successfully, now transcribe
                print("🎤 Starting transcription...")
                text = self.transcribe_voice(temp_path)
                
                # Clean up temporary file
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                    print("🗑️ Cleaned up temporary file")
                
                return text
                
            except Exception as e:
                print(f"❌ Error processing Telegram voice (attempt {attempt + 1}): {e}")
                if temp_path and os.path.exists(temp_path):
                    try:
                        os.unlink(temp_path)
                    except:
                        pass
                
                if attempt == max_retries - 1:
                    print("❌ All retry attempts failed")
                    import traceback
                    traceback.print_exc()
                    return "NETWORK_ERROR"
                
                await asyncio.sleep(2)  # Wait before retry
        
        return "NETWORK_ERROR"
    
    def is_expense_related(self, text):
        """Check if transcribed text is expense-related"""
        if not text:
            return False
        
        text_lower = text.lower()
        
        # Negative indicators (if these are present, it's likely NOT an expense)
        negative_indicators = [
            'not an expense', 'not expense', 'no expense', 'not spending',
            'not paid', 'not cost', 'not money', 'hello', 'how are you',
            'good morning', 'good evening', 'weather', 'what\'s up'
        ]
        
        # Check for negative indicators first
        if any(indicator in text_lower for indicator in negative_indicators):
            return False
        
        # Positive expense keywords
        expense_keywords = [
            'paid', 'spent', 'cost', 'bill', 'money',
            'rupees', 'dollars', 'split', 'share', 'owe', 'owes',
            'dinner', 'lunch', 'cab', 'taxi', 'grocery', 'shopping',
            'restaurant', 'food', 'transport', 'fuel', 'petrol'
        ]
        
        return any(keyword in text_lower for keyword in expense_keywords)