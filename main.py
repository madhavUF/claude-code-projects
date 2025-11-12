#!/usr/bin/env python3
"""
Main orchestrator for the Indian History YouTube Automation project.
Provides CLI interface for generating video scripts and managing topics.
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.utils.logger import setup_logger, get_logger
from src.utils.config import get_config
from src.content.topic_manager import TopicManager, Topic
from src.content.script_generator import ScriptGenerator
from src.media.voice_generator import VoiceGenerator
from src.media.image_generator import ImageGenerator
from src.media.video_assembler import VideoAssembler
from src.publishing.youtube_uploader import YouTubeUploader


def setup_environment():
    """Initialize configuration and logging."""
    config = get_config()

    # Setup logging
    log_level = config.get('logging.level', 'INFO')
    log_file = config.get('logging.file')

    setup_logger(
        log_level=log_level,
        log_file=log_file
    )

    return config


def generate_script_command(args):
    """Generate a script for a topic."""
    logger = get_logger(__name__)

    try:
        # Initialize managers
        topic_manager = TopicManager()
        script_generator = ScriptGenerator()

        # Get topic
        if args.topic_id:
            topic = topic_manager.get_topic_by_id(args.topic_id)
            if not topic:
                logger.error(f"Topic with ID {args.topic_id} not found")
                return 1
        else:
            # Get next queued topic
            topic = topic_manager.get_next_topic()
            if not topic:
                logger.error("No queued topics available")
                return 1

        logger.info(f"Generating script for: {topic.title}")
        print(f"\n{'='*80}")
        print(f"Topic: {topic.title}")
        print(f"Era: {topic.era} ({topic.estimated_date})")
        print(f"Description: {topic.description}")
        print(f"{'='*80}\n")

        # Update status to in_progress
        topic_manager.update_topic_status(topic.id, 'in_progress')

        # Generate script
        script_path = script_generator.generate_script(topic)

        if script_path:
            # Update topic with script path and status
            topic_manager.update_topic_status(
                topic.id,
                'script_generated',
                script_path=script_path
            )

            print(f"\n{'='*80}")
            print(f"SUCCESS! Script generated and saved to:")
            print(f"{script_path}")
            print(f"{'='*80}\n")
            print(f"Next steps:")
            print(f"1. Review the script for historical accuracy")
            print(f"2. Make any necessary edits")
            print(f"3. Once approved, mark topic as completed")
            print(f"\nTo view the script: cat \"{script_path}\"")

            return 0
        else:
            logger.error("Failed to generate script")
            topic_manager.update_topic_status(topic.id, 'queued')
            return 1

    except Exception as e:
        logger.error(f"Error in generate_script_command: {e}")
        return 1


def list_topics_command(args):
    """List all topics."""
    logger = get_logger(__name__)

    try:
        topic_manager = TopicManager()
        topics = topic_manager.get_all_topics()

        if not topics:
            print("No topics found.")
            return 0

        # Filter by status if specified
        if args.status:
            topics = [t for t in topics if t.status == args.status]

        print(f"\n{'='*80}")
        print(f"TOPICS ({len(topics)} total)")
        print(f"{'='*80}\n")

        for topic in sorted(topics, key=lambda t: t.priority):
            status_icon = {
                'queued': '⏳',
                'in_progress': '🔄',
                'script_generated': '📝',
                'completed': '✅'
            }.get(topic.status, '❓')

            print(f"{status_icon} [{topic.id}] {topic.title}")
            print(f"   Status: {topic.status} | Priority: {topic.priority} | Era: {topic.era}")
            if topic.script_path:
                print(f"   Script: {topic.script_path}")
            print()

        # Show stats
        stats = topic_manager.get_stats()
        print(f"{'='*80}")
        print(f"Stats: {stats['queued']} queued | {stats['in_progress']} in progress | "
              f"{stats['script_generated']} scripts generated | {stats['completed']} completed")
        print(f"{'='*80}\n")

        return 0

    except Exception as e:
        logger.error(f"Error in list_topics_command: {e}")
        return 1


def research_topic_command(args):
    """Research a topic before generating script."""
    logger = get_logger(__name__)

    try:
        topic_manager = TopicManager()
        script_generator = ScriptGenerator()

        topic = topic_manager.get_topic_by_id(args.topic_id)
        if not topic:
            logger.error(f"Topic with ID {args.topic_id} not found")
            return 1

        print(f"\n{'='*80}")
        print(f"Researching: {topic.title}")
        print(f"{'='*80}\n")

        research = script_generator.research_topic(topic)

        if research:
            print(research)
            print(f"\n{'='*80}\n")
            return 0
        else:
            logger.error("Failed to research topic")
            return 1

    except Exception as e:
        logger.error(f"Error in research_topic_command: {e}")
        return 1


def stats_command(args):
    """Show statistics."""
    logger = get_logger(__name__)

    try:
        topic_manager = TopicManager()
        stats = topic_manager.get_stats()

        print(f"\n{'='*80}")
        print(f"INDIAN HISTORY YOUTUBE AUTOMATION - STATISTICS")
        print(f"{'='*80}\n")
        print(f"Total Topics: {stats['total']}")
        print(f"Queued: {stats['queued']}")
        print(f"In Progress: {stats['in_progress']}")
        print(f"Scripts Generated: {stats['script_generated']}")
        print(f"Completed: {stats['completed']}")
        print(f"\n{'='*80}\n")

        return 0

    except Exception as e:
        logger.error(f"Error in stats_command: {e}")
        return 1


def generate_audio_command(args):
    """Generate audio from a script."""
    logger = get_logger(__name__)

    try:
        # Initialize voice generator
        voice = args.voice if hasattr(args, 'voice') and args.voice else 'onyx'
        model = 'hd' if (hasattr(args, 'hd') and args.hd) else 'standard'

        voice_generator = VoiceGenerator(voice=voice, model=model)

        # Get script path
        if args.script_path:
            script_path = args.script_path
            if not Path(script_path).exists():
                logger.error(f"Script file not found: {script_path}")
                return 1
        else:
            # Get most recent script from a topic
            topic_manager = TopicManager()

            if args.topic_id:
                topic = topic_manager.get_topic_by_id(args.topic_id)
                if not topic or not topic.script_path:
                    logger.error(f"No script found for topic ID {args.topic_id}")
                    return 1
                script_path = topic.script_path
            else:
                # Find most recent script
                topics = topic_manager.get_all_topics()
                topics_with_scripts = [t for t in topics if t.script_path]

                if not topics_with_scripts:
                    logger.error("No scripts found. Generate a script first using 'python main.py generate'")
                    return 1

                # Get most recent
                latest_topic = max(topics_with_scripts, key=lambda t: t.id)
                script_path = latest_topic.script_path

        print(f"\n{'='*80}")
        print(f"Generating Audio")
        print(f"{'='*80}")
        print(f"Script: {script_path}")
        print(f"Voice: {voice}")
        print(f"Model: {model}")
        print(f"{'='*80}\n")

        # Generate audio
        audio_path = voice_generator.generate_audio(script_path)

        if audio_path:
            print(f"\n{'='*80}")
            print(f"SUCCESS! Audio generated and saved to:")
            print(f"{audio_path}")
            print(f"{'='*80}\n")
            print(f"To play the audio:")
            print(f"  afplay \"{audio_path}\"")
            print(f"\nAvailable voices: {', '.join(voice_generator.list_voices())}")
            print(f"To use a different voice: python main.py generate-audio --voice <voice_name>")

            return 0
        else:
            logger.error("Failed to generate audio")
            return 1

    except Exception as e:
        logger.error(f"Error in generate_audio_command: {e}")
        return 1


def list_voices_command(args):
    """List available TTS voices."""
    logger = get_logger(__name__)

    try:
        voice_generator = VoiceGenerator()

        print(f"\n{'='*80}")
        print(f"AVAILABLE TEXT-TO-SPEECH VOICES")
        print(f"{'='*80}\n")

        voices = voice_generator.list_voices()
        for voice in voices:
            print(f"  • {voice}")

        print(f"\n{'='*80}")
        print(f"Usage: python main.py generate-audio --voice <voice_name>")
        print(f"Example: python main.py generate-audio --voice nova")
        print(f"{'='*80}\n")

        return 0

    except Exception as e:
        logger.error(f"Error in list_voices_command: {e}")
        return 1


def generate_video_command(args):
    """Generate complete video from script."""
    logger = get_logger(__name__)

    try:
        topic_manager = TopicManager()

        # Get script and audio paths
        if args.script_path:
            script_path = args.script_path
            if not Path(script_path).exists():
                logger.error(f"Script file not found: {script_path}")
                return 1

            # Try to find corresponding audio
            script_stem = Path(script_path).stem
            audio_dir = Path("data/audio")
            audio_path = audio_dir / f"{script_stem}.mp3"

            if not audio_path.exists():
                print(f"\nNo audio found for this script. Generating audio first...")
                voice_generator = VoiceGenerator()
                audio_path = voice_generator.generate_audio(script_path)
                if not audio_path:
                    logger.error("Failed to generate audio")
                    return 1
        else:
            # Get most recent script with audio
            if args.topic_id:
                topic = topic_manager.get_topic_by_id(args.topic_id)
                if not topic or not topic.script_path:
                    logger.error(f"No script found for topic ID {args.topic_id}")
                    return 1
                script_path = topic.script_path
            else:
                topics = topic_manager.get_all_topics()
                topics_with_scripts = [t for t in topics if t.script_path]

                if not topics_with_scripts:
                    logger.error("No scripts found. Generate a script first.")
                    return 1

                latest_topic = max(topics_with_scripts, key=lambda t: t.id)
                script_path = latest_topic.script_path

            # Find audio file
            script_stem = Path(script_path).stem
            audio_dir = Path("data/audio")
            audio_path = audio_dir / f"{script_stem}.mp3"

            if not audio_path.exists():
                print(f"\nNo audio found. Generating audio first...")
                voice_generator = VoiceGenerator()
                audio_path = voice_generator.generate_audio(script_path)
                if not audio_path:
                    logger.error("Failed to generate audio")
                    return 1

        print(f"\n{'='*80}")
        print(f"GENERATING VIDEO")
        print(f"{'='*80}")
        print(f"Script: {script_path}")
        print(f"Audio: {audio_path}")
        print(f"{'='*80}\n")

        # Generate images
        num_images = args.num_images if hasattr(args, 'num_images') and args.num_images else 10
        print(f"Step 1/2: Generating {num_images} images with DALL-E...")
        print(f"(This will cost approximately ${num_images * 0.04:.2f})")

        image_generator = ImageGenerator()
        images = image_generator.generate_images_from_script(script_path, num_images)

        if not images:
            logger.error("Failed to generate images")
            return 1

        print(f"✓ Generated {len(images)} images")

        # Assemble video
        print(f"\nStep 2/2: Assembling video...")
        print(f"(This may take several minutes...)")

        video_assembler = VideoAssembler()
        video_path = video_assembler.create_video(images, str(audio_path))

        if video_path:
            print(f"\n{'='*80}")
            print(f"SUCCESS! Video created:")
            print(f"{video_path}")
            print(f"{'='*80}\n")
            print(f"Video is ready for upload to YouTube!")
            print(f"\nTo play: open \"{video_path}\"")

            return 0
        else:
            logger.error("Failed to create video")
            return 1

    except Exception as e:
        logger.error(f"Error in generate_video_command: {e}")
        return 1


def authenticate_youtube_command(args):
    """Authenticate with YouTube API."""
    logger = get_logger(__name__)

    try:
        print(f"\n{'='*80}")
        print(f"YOUTUBE API AUTHENTICATION")
        print(f"{'='*80}\n")

        # Check if client_secrets.json exists
        client_secrets = Path("client_secrets.json")
        if not client_secrets.exists():
            print("❌ Error: client_secrets.json not found!")
            print("\nTo set up YouTube API access:")
            print("1. See YOUTUBE_SETUP.md for detailed instructions")
            print("2. Download client_secrets.json from Google Cloud Console")
            print("3. Place it in the project root directory")
            print(f"   {Path.cwd()}/client_secrets.json")
            return 1

        print("Initializing YouTube authentication...")
        print("A browser window will open for you to authorize access.\n")

        uploader = YouTubeUploader()

        if uploader.authenticate():
            print(f"\n{'='*80}")
            print("✅ Authentication successful!")
            print(f"{'='*80}\n")
            print("You can now upload videos using:")
            print("  python main.py upload-video")
            return 0
        else:
            print(f"\n{'='*80}")
            print("❌ Authentication failed")
            print(f"{'='*80}\n")
            print("Please check:")
            print("1. client_secrets.json is valid")
            print("2. YouTube Data API v3 is enabled")
            print("3. OAuth consent screen is configured")
            print("\nSee YOUTUBE_SETUP.md for troubleshooting")
            return 1

    except Exception as e:
        logger.error(f"Error in authenticate_youtube_command: {e}")
        return 1


def upload_video_command(args):
    """Upload video to YouTube."""
    logger = get_logger(__name__)

    try:
        topic_manager = TopicManager()
        uploader = YouTubeUploader()

        # Authenticate first
        if not uploader.authenticate():
            logger.error("YouTube authentication failed")
            return 1

        # Get video path
        if args.video_path:
            video_path = args.video_path
            if not Path(video_path).exists():
                logger.error(f"Video file not found: {video_path}")
                return 1

            # Try to find corresponding script
            video_stem = Path(video_path).stem
            # Try to extract topic ID from video filename if it has the pattern
            script_path = None
        else:
            # Get most recent video
            videos_dir = Path("data/videos")
            if not videos_dir.exists() or not list(videos_dir.glob("*.mp4")):
                logger.error("No videos found. Generate a video first using 'python main.py generate-video'")
                return 1

            # Get most recent video
            video_files = sorted(videos_dir.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
            video_path = str(video_files[0])

            # Try to find corresponding script (most recent with script)
            topics = topic_manager.get_all_topics()
            topics_with_scripts = [t for t in topics if t.script_path]
            if topics_with_scripts:
                latest_topic = max(topics_with_scripts, key=lambda t: t.id)
                script_path = latest_topic.script_path
            else:
                script_path = None

        print(f"\n{'='*80}")
        print(f"UPLOADING TO YOUTUBE")
        print(f"{'='*80}")
        print(f"Video: {video_path}")
        print(f"{'='*80}\n")

        # Generate metadata from script if available
        if script_path and Path(script_path).exists():
            print(f"Generating metadata from script...")
            title = uploader.generate_title_from_script(script_path)
            description = uploader.generate_description_from_script(script_path)
            tags = uploader.generate_tags_from_script(script_path)
        else:
            print("No script found, using default metadata...")
            title = args.title if hasattr(args, 'title') and args.title else "Indian History Video"
            description = args.description if hasattr(args, 'description') and args.description else "Explore the fascinating history of ancient India."
            tags = ['Indian History', 'History', 'Documentary', 'Education']

        # Get privacy status
        privacy = args.privacy if hasattr(args, 'privacy') and args.privacy else 'private'

        print(f"\nTitle: {title}")
        print(f"Privacy: {privacy}")
        print(f"Tags: {', '.join(tags[:5])}...")
        print(f"\nUploading... This may take several minutes depending on file size")

        # Upload video
        video_id = uploader.upload_video(
            video_path=video_path,
            title=title,
            description=description,
            tags=tags,
            category='education',
            privacy_status=privacy,
            made_for_kids=False
        )

        if video_id:
            video_url = f"https://www.youtube.com/watch?v={video_id}"

            print(f"\n{'='*80}")
            print(f"SUCCESS! Video uploaded to YouTube")
            print(f"{'='*80}\n")
            print(f"Video ID: {video_id}")
            print(f"URL: {video_url}")
            print(f"Privacy: {privacy}")
            print(f"\n{'='*80}\n")

            if privacy == 'private':
                print("Note: Video is set to PRIVATE. To make it public:")
                print(f"1. Go to YouTube Studio: https://studio.youtube.com")
                print(f"2. Find your video and change visibility to Public")

            return 0
        else:
            logger.error("Failed to upload video")
            return 1

    except Exception as e:
        logger.error(f"Error in upload_video_command: {e}")
        return 1


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Indian History YouTube Automation - Script Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Generate command
    generate_parser = subparsers.add_parser('generate', help='Generate a video script')
    generate_parser.add_argument(
        '--topic-id',
        type=int,
        help='Topic ID to generate script for (if not specified, uses next queued topic)'
    )
    generate_parser.set_defaults(func=generate_script_command)

    # List command
    list_parser = subparsers.add_parser('list', help='List all topics')
    list_parser.add_argument(
        '--status',
        choices=['queued', 'in_progress', 'script_generated', 'completed'],
        help='Filter by status'
    )
    list_parser.set_defaults(func=list_topics_command)

    # Research command
    research_parser = subparsers.add_parser('research', help='Research a topic')
    research_parser.add_argument('topic_id', type=int, help='Topic ID to research')
    research_parser.set_defaults(func=research_topic_command)

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show statistics')
    stats_parser.set_defaults(func=stats_command)

    # Generate audio command
    audio_parser = subparsers.add_parser('generate-audio', help='Generate audio from a script')
    audio_parser.add_argument(
        '--topic-id',
        type=int,
        help='Topic ID to generate audio for'
    )
    audio_parser.add_argument(
        '--script-path',
        type=str,
        help='Direct path to script file'
    )
    audio_parser.add_argument(
        '--voice',
        type=str,
        choices=['alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer'],
        default='onyx',
        help='Voice to use for narration (default: onyx)'
    )
    audio_parser.add_argument(
        '--hd',
        action='store_true',
        help='Use HD quality model (slower but higher quality)'
    )
    audio_parser.set_defaults(func=generate_audio_command)

    # List voices command
    voices_parser = subparsers.add_parser('list-voices', help='List available TTS voices')
    voices_parser.set_defaults(func=list_voices_command)

    # Generate video command
    video_parser = subparsers.add_parser('generate-video', help='Generate complete video with images and audio')
    video_parser.add_argument(
        '--topic-id',
        type=int,
        help='Topic ID to generate video for'
    )
    video_parser.add_argument(
        '--script-path',
        type=str,
        help='Direct path to script file'
    )
    video_parser.add_argument(
        '--num-images',
        type=int,
        default=10,
        help='Number of images to generate (default: 10)'
    )
    video_parser.set_defaults(func=generate_video_command)

    # Authenticate YouTube command
    auth_parser = subparsers.add_parser('authenticate-youtube', help='Authenticate with YouTube API')
    auth_parser.set_defaults(func=authenticate_youtube_command)

    # Upload video command
    upload_parser = subparsers.add_parser('upload-video', help='Upload video to YouTube')
    upload_parser.add_argument(
        '--video-path',
        type=str,
        help='Path to video file (default: most recent video)'
    )
    upload_parser.add_argument(
        '--title',
        type=str,
        help='Video title (default: generated from script)'
    )
    upload_parser.add_argument(
        '--description',
        type=str,
        help='Video description (default: generated from script)'
    )
    upload_parser.add_argument(
        '--privacy',
        type=str,
        choices=['public', 'private', 'unlisted'],
        default='private',
        help='Video privacy status (default: private)'
    )
    upload_parser.set_defaults(func=upload_video_command)

    # Parse arguments
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # Setup environment
    try:
        setup_environment()
    except Exception as e:
        print(f"Error setting up environment: {e}")
        print("Make sure you have created a .env file with your API keys.")
        print("See .env.example for reference.")
        return 1

    # Execute command
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())
