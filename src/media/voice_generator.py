"""
Voice generation for the Indian History YouTube Automation project.
Converts scripts to audio using OpenAI Text-to-Speech API.
"""

import os
import re
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

from openai import OpenAI

from ..utils.logger import get_logger
from ..utils.config import get_config

logger = get_logger(__name__)


class VoiceGenerator:
    """
    Generates audio narration from scripts using OpenAI TTS.
    """

    # Available OpenAI TTS voices
    AVAILABLE_VOICES = ['alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer']

    # Available models
    MODELS = {
        'standard': 'tts-1',      # Faster, cheaper
        'hd': 'tts-1-hd'          # Higher quality
    }

    def __init__(self, voice: str = 'onyx', model: str = 'standard'):
        """
        Initialize voice generator.

        Args:
            voice: Voice to use (alloy, echo, fable, onyx, nova, shimmer)
            model: Model quality ('standard' or 'hd')
        """
        self.config = get_config()

        # Get OpenAI API key
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key or self.api_key == 'your_openai_api_key_here':
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        # Set voice and model
        if voice not in self.AVAILABLE_VOICES:
            logger.warning(f"Invalid voice '{voice}', using 'onyx'")
            voice = 'onyx'

        self.voice = voice
        self.model = self.MODELS.get(model, self.MODELS['standard'])

        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.api_key)

        logger.info(f"VoiceGenerator initialized with voice: {self.voice}, model: {self.model}")

    def generate_audio(self, script_path: str, output_dir: Optional[str] = None) -> Optional[str]:
        """
        Generate audio from a script file.

        Args:
            script_path: Path to the script markdown file
            output_dir: Directory to save audio (default: data/audio)

        Returns:
            Path to generated audio file or None if failed
        """
        try:
            logger.info(f"Generating audio from script: {script_path}")

            # Read and parse script
            script_text = self._parse_script(script_path)

            if not script_text:
                logger.error("Failed to parse script or script is empty")
                return None

            # Generate audio using OpenAI TTS
            audio_path = self._generate_tts(script_text, script_path, output_dir)

            if audio_path:
                logger.info(f"Audio generated successfully: {audio_path}")

            return audio_path

        except Exception as e:
            logger.error(f"Error generating audio: {e}")
            return None

    def _parse_script(self, script_path: str) -> Optional[str]:
        """
        Parse script file and extract narration text.

        Removes:
        - YAML front matter
        - Section headers like [HOOK], [INTRO], etc.
        - Source citations
        - Visual suggestions
        - Markdown formatting

        Args:
            script_path: Path to script file

        Returns:
            Clean narration text or None if failed
        """
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Remove YAML front matter (between --- markers)
            content = re.sub(r'^---\n.*?\n---\n', '', content, flags=re.DOTALL)

            # Remove sources section and everything after
            content = re.split(r'\n\[SOURCES\]', content)[0]

            # Remove visual suggestions section and everything after
            content = re.split(r'\n\[VISUAL SUGGESTIONS\]', content)[0]

            # Remove section markers like [HOOK], [INTRO], [SECTION 1], [CTA], etc.
            content = re.sub(r'\[.*?\]\n*', '', content)

            # Remove markdown headers (# ## ###)
            content = re.sub(r'^#+\s+', '', content, flags=re.MULTILINE)

            # Remove markdown bold/italic (**text**, *text*)
            content = re.sub(r'\*\*([^\*]+)\*\*', r'\1', content)
            content = re.sub(r'\*([^\*]+)\*', r'\1', content)

            # Remove extra whitespace and empty lines
            lines = [line.strip() for line in content.split('\n') if line.strip()]
            content = '\n\n'.join(lines)

            # Log word count
            word_count = len(content.split())
            logger.info(f"Parsed script: {word_count} words")

            return content.strip()

        except Exception as e:
            logger.error(f"Error parsing script: {e}")
            return None

    def _generate_tts(self, text: str, script_path: str, output_dir: Optional[str] = None) -> Optional[str]:
        """
        Generate audio using OpenAI TTS API.
        Handles long texts by splitting into chunks and combining.

        Args:
            text: Text to convert to speech
            script_path: Original script path (for naming)
            output_dir: Directory to save audio

        Returns:
            Path to generated audio file or None if failed
        """
        try:
            # Determine output directory
            if output_dir:
                save_dir = Path(output_dir)
            else:
                save_dir = self.config.get_data_dir('audio')

            save_dir.mkdir(parents=True, exist_ok=True)

            # OpenAI TTS has a 4096 character limit per request
            MAX_CHARS = 4000  # Leave some buffer

            # Split text into chunks if needed
            chunks = self._split_text_into_chunks(text, MAX_CHARS)

            logger.info(f"Text length: {len(text)} characters")
            logger.info(f"Splitting into {len(chunks)} chunk(s)")

            # Create filename based on script name
            script_filename = Path(script_path).stem

            if len(chunks) == 1:
                # Single chunk - direct generation
                audio_filename = f"{script_filename}.mp3"
                audio_path = save_dir / audio_filename

                logger.info(f"Generating audio (voice: {self.voice}, model: {self.model})...")

                response = self.client.audio.speech.create(
                    model=self.model,
                    voice=self.voice,
                    input=chunks[0]
                )

                response.write_to_file(audio_path)

            else:
                # Multiple chunks - generate separately and combine
                chunk_files = []

                for i, chunk in enumerate(chunks, 1):
                    logger.info(f"Generating audio chunk {i}/{len(chunks)}...")

                    chunk_filename = f"{script_filename}_chunk_{i}.mp3"
                    chunk_path = save_dir / chunk_filename

                    response = self.client.audio.speech.create(
                        model=self.model,
                        voice=self.voice,
                        input=chunk
                    )

                    response.write_to_file(chunk_path)
                    chunk_files.append(chunk_path)

                # Combine chunks using ffmpeg
                audio_filename = f"{script_filename}.mp3"
                audio_path = save_dir / audio_filename

                logger.info(f"Combining {len(chunk_files)} audio chunks...")
                self._combine_audio_files(chunk_files, audio_path)

                # Clean up chunk files
                for chunk_file in chunk_files:
                    chunk_file.unlink()
                    logger.debug(f"Deleted chunk file: {chunk_file}")

            # Log file size
            file_size_mb = audio_path.stat().st_size / (1024 * 1024)
            logger.info(f"Audio saved: {audio_path} ({file_size_mb:.2f} MB)")

            return str(audio_path)

        except Exception as e:
            logger.error(f"Error generating TTS: {e}")
            return None

    def _split_text_into_chunks(self, text: str, max_chars: int) -> list:
        """
        Split text into chunks at natural paragraph boundaries.

        Args:
            text: Text to split
            max_chars: Maximum characters per chunk

        Returns:
            List of text chunks
        """
        if len(text) <= max_chars:
            return [text]

        chunks = []
        paragraphs = text.split('\n\n')
        current_chunk = []
        current_length = 0

        for para in paragraphs:
            para_length = len(para) + 2  # +2 for \n\n

            # If single paragraph exceeds max, split by sentences
            if para_length > max_chars:
                # Save current chunk if exists
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                    current_chunk = []
                    current_length = 0

                # Split long paragraph by sentences
                sentences = para.replace('. ', '.|').replace('! ', '!|').replace('? ', '?|').split('|')
                for sentence in sentences:
                    sentence = sentence.strip()
                    if not sentence:
                        continue

                    if current_length + len(sentence) + 2 > max_chars:
                        if current_chunk:
                            chunks.append('\n\n'.join(current_chunk))
                        current_chunk = [sentence]
                        current_length = len(sentence)
                    else:
                        current_chunk.append(sentence)
                        current_length += len(sentence) + 2

            # Normal paragraph
            elif current_length + para_length > max_chars:
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]
                current_length = para_length
            else:
                current_chunk.append(para)
                current_length += para_length

        # Add remaining chunk
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))

        return chunks

    def _combine_audio_files(self, audio_files: list, output_path: Path) -> None:
        """
        Combine multiple audio files into one.
        Uses simple binary concatenation for MP3 files.

        Args:
            audio_files: List of audio file paths to combine
            output_path: Path for combined output file
        """
        try:
            # For MP3 files, we can use simple binary concatenation
            # This works because MP3 is a stream format
            with open(output_path, 'wb') as outfile:
                for audio_file in audio_files:
                    with open(audio_file, 'rb') as infile:
                        outfile.write(infile.read())

            logger.debug(f"Combined {len(audio_files)} audio files successfully")

        except Exception as e:
            logger.error(f"Error combining audio files: {e}")
            raise

    def list_voices(self) -> list:
        """
        Get list of available voices.

        Returns:
            List of available voice names
        """
        return self.AVAILABLE_VOICES.copy()

    def test_voice(self, voice: str, test_text: str = "Hello! This is a test of the voice.") -> Optional[str]:
        """
        Test a voice by generating a short audio sample.

        Args:
            voice: Voice name to test
            test_text: Text to use for testing

        Returns:
            Path to test audio file or None if failed
        """
        if voice not in self.AVAILABLE_VOICES:
            logger.error(f"Invalid voice: {voice}")
            return None

        try:
            # Temporarily change voice
            original_voice = self.voice
            self.voice = voice

            # Generate test audio
            test_dir = self.config.project_root / "test_voices"
            test_dir.mkdir(exist_ok=True)

            test_file = test_dir / f"test_{voice}.mp3"

            response = self.client.audio.speech.create(
                model=self.model,
                voice=voice,
                input=test_text
            )

            response.write_to_file(test_file)

            # Restore original voice
            self.voice = original_voice

            logger.info(f"Test voice generated: {test_file}")
            return str(test_file)

        except Exception as e:
            logger.error(f"Error testing voice: {e}")
            self.voice = original_voice
            return None

    def __repr__(self) -> str:
        """String representation."""
        return f"VoiceGenerator(voice={self.voice}, model={self.model})"
