"""
YouTube uploader for the Indian History YouTube Automation project.
Handles video uploads to YouTube with metadata.
"""

import os
import pickle
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
import re

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from ..utils.logger import get_logger
from ..utils.config import get_config

logger = get_logger(__name__)

# YouTube API scopes
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']


class YouTubeUploader:
    """
    Uploads videos to YouTube with metadata.
    """

    # YouTube video categories
    CATEGORIES = {
        'education': '27',
        'documentary': '27',
        'history': '27',
        'science_tech': '28',
        'entertainment': '24'
    }

    def __init__(self):
        """
        Initialize YouTube uploader.
        """
        self.config = get_config()
        self.youtube = None
        self.credentials = None

        logger.info("YouTubeUploader initialized")

    def authenticate(self) -> bool:
        """
        Authenticate with YouTube API using OAuth2.

        Returns:
            True if authentication successful, False otherwise
        """
        try:
            project_root = self.config.project_root
            token_file = project_root / 'token.pickle'
            client_secrets_file = project_root / 'client_secrets.json'

            # Check if client secrets file exists
            if not client_secrets_file.exists():
                logger.error("Client secrets file not found!")
                logger.error(f"Please place client_secrets.json in: {project_root}")
                logger.error("See YOUTUBE_SETUP.md for instructions")
                return False

            # Load existing credentials
            if token_file.exists():
                with open(token_file, 'rb') as token:
                    self.credentials = pickle.load(token)

            # Refresh or get new credentials
            if not self.credentials or not self.credentials.valid:
                if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    logger.info("Refreshing expired credentials...")
                    self.credentials.refresh(Request())
                else:
                    logger.info("Starting OAuth2 authentication flow...")
                    logger.info("A browser window will open for authentication")

                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(client_secrets_file),
                        SCOPES
                    )
                    self.credentials = flow.run_local_server(port=0)

                # Save credentials for future use
                with open(token_file, 'wb') as token:
                    pickle.dump(self.credentials, token)

                logger.info("Credentials saved successfully")

            # Build YouTube API service
            self.youtube = build('youtube', 'v3', credentials=self.credentials)
            logger.info("YouTube API authentication successful")

            return True

        except Exception as e:
            logger.error(f"Error authenticating with YouTube: {e}")
            return False

    def upload_video(
        self,
        video_path: str,
        title: str,
        description: str,
        tags: list = None,
        category: str = 'education',
        privacy_status: str = 'private',
        made_for_kids: bool = False
    ) -> Optional[str]:
        """
        Upload video to YouTube.

        Args:
            video_path: Path to video file
            title: Video title (max 100 characters)
            description: Video description (max 5000 characters)
            tags: List of tags (max 500 characters total)
            category: Video category (default: 'education')
            privacy_status: 'public', 'private', or 'unlisted'
            made_for_kids: Whether video is made for kids (COPPA requirement)

        Returns:
            Video ID if successful, None otherwise
        """
        try:
            # Check if authenticated
            if not self.youtube:
                if not self.authenticate():
                    return None

            # Validate video file
            if not os.path.exists(video_path):
                logger.error(f"Video file not found: {video_path}")
                return None

            # Validate and truncate title
            if len(title) > 100:
                logger.warning(f"Title too long ({len(title)} chars), truncating to 100")
                title = title[:97] + "..."

            # Validate and truncate description
            if len(description) > 5000:
                logger.warning(f"Description too long ({len(description)} chars), truncating to 5000")
                description = description[:4997] + "..."

            # Validate tags
            if tags:
                tags_str = ','.join(tags)
                if len(tags_str) > 500:
                    logger.warning(f"Tags too long ({len(tags_str)} chars), trimming")
                    # Keep only tags that fit
                    trimmed_tags = []
                    current_length = 0
                    for tag in tags:
                        if current_length + len(tag) + 1 <= 500:
                            trimmed_tags.append(tag)
                            current_length += len(tag) + 1
                        else:
                            break
                    tags = trimmed_tags

            # Get category ID
            category_id = self.CATEGORIES.get(category, self.CATEGORIES['education'])

            # Prepare video metadata
            body = {
                'snippet': {
                    'title': title,
                    'description': description,
                    'tags': tags or [],
                    'categoryId': category_id
                },
                'status': {
                    'privacyStatus': privacy_status,
                    'selfDeclaredMadeForKids': made_for_kids
                }
            }

            logger.info(f"Uploading video: {video_path}")
            logger.info(f"Title: {title}")
            logger.info(f"Privacy: {privacy_status}")

            # Create media upload
            media = MediaFileUpload(
                video_path,
                chunksize=-1,  # Upload in a single request
                resumable=True
            )

            # Execute upload request
            request = self.youtube.videos().insert(
                part='snippet,status',
                body=body,
                media_body=media
            )

            # Upload with progress tracking
            response = None
            logger.info("Uploading... This may take several minutes")

            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    logger.info(f"Upload progress: {progress}%")

            video_id = response['id']
            video_url = f"https://www.youtube.com/watch?v={video_id}"

            logger.info(f"Upload successful!")
            logger.info(f"Video ID: {video_id}")
            logger.info(f"URL: {video_url}")

            return video_id

        except Exception as e:
            logger.error(f"Error uploading video: {e}")
            return None

    def generate_title_from_script(self, script_path: str) -> str:
        """
        Generate YouTube title from script.

        Args:
            script_path: Path to script file

        Returns:
            Video title
        """
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract title from YAML front matter or first heading
            yaml_title_match = re.search(r'^Title:\s*(.+)$', content, re.MULTILINE)
            if yaml_title_match:
                return yaml_title_match.group(1).strip()

            # Try to find first # heading
            heading_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            if heading_match:
                return heading_match.group(1).strip()

            return "Indian History Video"

        except Exception as e:
            logger.error(f"Error generating title: {e}")
            return "Indian History Video"

    def generate_description_from_script(self, script_path: str) -> str:
        """
        Generate YouTube description from script.

        Args:
            script_path: Path to script file

        Returns:
            Video description
        """
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract description from YAML front matter
            yaml_desc_match = re.search(r'^Description:\s*(.+)$', content, re.MULTILINE)
            if yaml_desc_match:
                description = yaml_desc_match.group(1).strip()
            else:
                # Use first paragraph after intro
                intro_match = re.search(r'\[INTRO\]\n+(.*?)(?=\n\[|$)', content, re.DOTALL)
                if intro_match:
                    description = intro_match.group(1).strip()[:500]
                else:
                    description = "Explore the fascinating history of ancient India."

            # Add standard footer
            footer = (
                "\n\n"
                "---\n"
                "🔔 Subscribe for more Indian history content!\n"
                "👍 Like this video if you learned something new\n"
                "💬 Share your thoughts in the comments below\n"
                "\n"
                "🎬 Generated with AI-powered historical research\n"
                "#IndianHistory #History #Documentary #Education"
            )

            return description + footer

        except Exception as e:
            logger.error(f"Error generating description: {e}")
            return "Explore the fascinating history of ancient India."

    def generate_tags_from_script(self, script_path: str) -> list:
        """
        Generate YouTube tags from script.

        Args:
            script_path: Path to script file

        Returns:
            List of tags
        """
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract keywords from YAML front matter
            keywords_match = re.search(r'^Keywords:\s*(.+)$', content, re.MULTILINE)
            if keywords_match:
                keywords = [k.strip() for k in keywords_match.group(1).split(',')]
            else:
                keywords = []

            # Standard tags
            standard_tags = [
                'Indian History',
                'History',
                'Documentary',
                'Education',
                'Ancient India',
                'Historical',
                'Educational Video'
            ]

            # Combine and deduplicate
            all_tags = keywords + standard_tags
            unique_tags = []
            for tag in all_tags:
                if tag not in unique_tags:
                    unique_tags.append(tag)

            return unique_tags[:15]  # YouTube recommends max 15 tags

        except Exception as e:
            logger.error(f"Error generating tags: {e}")
            return ['Indian History', 'History', 'Documentary', 'Education']

    def __repr__(self) -> str:
        """String representation."""
        return f"YouTubeUploader(authenticated={self.youtube is not None})"
