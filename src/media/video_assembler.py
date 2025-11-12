"""
Video assembly for the Indian History YouTube Automation project.
Combines images and audio into final video using MoviePy.
"""

import os
from pathlib import Path
from typing import Optional, List
from datetime import datetime

from moviepy import (
    ImageClip,
    AudioFileClip,
    CompositeVideoClip,
    concatenate_videoclips,
    TextClip
)

from ..utils.logger import get_logger
from ..utils.config import get_config

logger = get_logger(__name__)


class VideoAssembler:
    """
    Assembles final video from images and audio.
    """

    def __init__(
        self,
        resolution: tuple = (1920, 1080),
        fps: int = 24,
        transition_duration: float = 0.5
    ):
        """
        Initialize video assembler.

        Args:
            resolution: Video resolution (width, height)
            fps: Frames per second
            transition_duration: Duration of transitions between images
        """
        self.config = get_config()
        self.resolution = resolution
        self.fps = fps
        self.transition_duration = transition_duration

        logger.info(f"VideoAssembler initialized: {resolution[0]}x{resolution[1]} @ {fps}fps")

    def create_video(
        self,
        images: List[str],
        audio_path: str,
        output_path: Optional[str] = None,
        title: Optional[str] = None
    ) -> Optional[str]:
        """
        Create video from images and audio.

        Args:
            images: List of image file paths
            audio_path: Path to audio file
            output_path: Path for output video (default: data/videos/)
            title: Video title for title card

        Returns:
            Path to generated video or None if failed
        """
        try:
            logger.info("Creating video...")
            logger.info(f"Images: {len(images)} files")
            logger.info(f"Audio: {audio_path}")

            if not images:
                logger.error("No images provided")
                return None

            if not os.path.exists(audio_path):
                logger.error(f"Audio file not found: {audio_path}")
                return None

            # Load audio
            audio = AudioFileClip(audio_path)
            total_duration = audio.duration
            logger.info(f"Audio duration: {total_duration:.2f} seconds")

            # Calculate duration per image
            duration_per_image = total_duration / len(images)
            logger.info(f"Duration per image: {duration_per_image:.2f} seconds")

            # Create video clips from images
            clips = []

            for i, image_path in enumerate(images):
                try:
                    logger.debug(f"Processing image {i+1}/{len(images)}: {image_path}")

                    # Create image clip
                    clip = ImageClip(image_path)
                    clip = clip.with_duration(duration_per_image)
                    clip = clip.with_fps(self.fps)

                    # Resize to fit resolution while maintaining aspect ratio
                    clip = clip.resized(height=self.resolution[1])

                    # Center crop to target resolution if needed
                    if clip.w > self.resolution[0]:
                        x_center = clip.w / 2
                        clip = clip.cropped(
                            x_center=x_center,
                            width=self.resolution[0]
                        )

                    clips.append(clip)

                except Exception as e:
                    logger.warning(f"Failed to process image {image_path}: {e}")
                    continue

            if not clips:
                logger.error("No valid image clips created")
                return None

            # Concatenate all clips
            logger.info("Concatenating video clips...")
            video = concatenate_videoclips(clips, method="compose")

            # Add audio
            logger.info("Adding audio to video...")
            video = video.with_audio(audio)

            # Ensure video matches audio duration
            if video.duration > audio.duration:
                video = video.subclipped(0, audio.duration)
            elif video.duration < audio.duration:
                logger.warning(f"Video duration ({video.duration}s) shorter than audio ({audio.duration}s)")

            # Determine output path
            if not output_path:
                save_dir = self.config.get_data_dir('videos')
                save_dir.mkdir(parents=True, exist_ok=True)

                # Generate filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"video_{timestamp}.mp4"
                output_path = str(save_dir / filename)

            # Write video file
            logger.info(f"Writing video to: {output_path}")
            logger.info("This may take several minutes...")

            video.write_videofile(
                output_path,
                fps=self.fps,
                codec='libx264',
                audio_codec='aac',
                preset='medium',  # Balanced encoding speed/quality
                threads=4,
                logger=None  # Suppress moviepy's verbose logging
            )

            # Clean up
            video.close()
            audio.close()
            for clip in clips:
                clip.close()

            # Log file size
            file_size_mb = Path(output_path).stat().st_size / (1024 * 1024)
            logger.info(f"Video created successfully: {output_path} ({file_size_mb:.2f} MB)")

            return output_path

        except Exception as e:
            logger.error(f"Error creating video: {e}")
            return None

    def create_title_card(
        self,
        title: str,
        duration: float = 5.0,
        bg_color: tuple = (20, 20, 40)
    ) -> ImageClip:
        """
        Create a title card clip.

        Args:
            title: Title text
            duration: Duration in seconds
            bg_color: Background color RGB

        Returns:
            Title card clip
        """
        try:
            # Create text clip
            txt_clip = TextClip(
                text=title,
                font_size=80,
                color='white',
                font='Arial-Bold',
                size=self.resolution,
                method='caption'
            )

            txt_clip = txt_clip.with_duration(duration)
            txt_clip = txt_clip.with_fps(self.fps)

            # Create colored background
            bg_clip = ImageClip(
                size=self.resolution,
                color=bg_color,
                duration=duration
            )

            # Composite text over background
            final_clip = CompositeVideoClip([bg_clip, txt_clip.with_position('center')])

            return final_clip

        except Exception as e:
            logger.error(f"Error creating title card: {e}")
            return None

    def __repr__(self) -> str:
        """String representation."""
        return f"VideoAssembler(resolution={self.resolution}, fps={self.fps})"
