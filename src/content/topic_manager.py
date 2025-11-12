"""
Topic management for the Indian History YouTube Automation project.
Handles loading, saving, and managing video topics.
"""

import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

from ..utils.logger import get_logger
from ..utils.config import get_config

logger = get_logger(__name__)


@dataclass
class Topic:
    """Represents a video topic."""
    id: int
    title: str
    description: str
    priority: int
    status: str  # queued, in_progress, script_generated, completed
    era: str
    estimated_date: str
    keywords: List[str]
    research_sources: List[str]
    script_path: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert topic to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Topic':
        """Create topic from dictionary."""
        return cls(**data)


class TopicManager:
    """
    Manages video topics including loading, saving, and querying.
    """

    def __init__(self, topics_file: Optional[str] = None):
        """
        Initialize topic manager.

        Args:
            topics_file: Path to topics JSON file
        """
        self.config = get_config()

        if topics_file:
            self.topics_file = Path(topics_file)
        else:
            self.topics_file = self.config.get_data_dir() / "topics.json"

        self.topics: List[Topic] = []
        self._load_topics()

    def _load_topics(self) -> None:
        """Load topics from JSON file."""
        try:
            if not self.topics_file.exists():
                logger.warning(f"Topics file not found at {self.topics_file}")
                self._initialize_empty_topics()
                return

            with open(self.topics_file, 'r') as f:
                data = json.load(f)

            self.topics = [Topic.from_dict(t) for t in data.get('topics', [])]
            logger.info(f"Loaded {len(self.topics)} topics from {self.topics_file}")

        except Exception as e:
            logger.error(f"Error loading topics: {e}")
            self.topics = []

    def _initialize_empty_topics(self) -> None:
        """Initialize an empty topics file."""
        self.topics = []
        self._save_topics()
        logger.info(f"Initialized empty topics file at {self.topics_file}")

    def _save_topics(self) -> None:
        """Save topics to JSON file."""
        try:
            data = {
                'topics': [t.to_dict() for t in self.topics],
                'last_updated': datetime.now().isoformat()
            }

            # Ensure directory exists
            self.topics_file.parent.mkdir(parents=True, exist_ok=True)

            with open(self.topics_file, 'w') as f:
                json.dump(data, f, indent=2)

            logger.debug(f"Saved {len(self.topics)} topics to {self.topics_file}")

        except Exception as e:
            logger.error(f"Error saving topics: {e}")

    def get_all_topics(self) -> List[Topic]:
        """Get all topics."""
        return self.topics

    def get_topic_by_id(self, topic_id: int) -> Optional[Topic]:
        """
        Get a topic by ID.

        Args:
            topic_id: Topic ID

        Returns:
            Topic or None if not found
        """
        for topic in self.topics:
            if topic.id == topic_id:
                return topic
        return None

    def get_topics_by_status(self, status: str) -> List[Topic]:
        """
        Get topics by status.

        Args:
            status: Status to filter by (queued, in_progress, completed, etc.)

        Returns:
            List of topics with the specified status
        """
        return [t for t in self.topics if t.status == status]

    def get_next_topic(self) -> Optional[Topic]:
        """
        Get the next topic to work on (highest priority queued topic).

        Returns:
            Next topic or None if no queued topics
        """
        queued_topics = self.get_topics_by_status('queued')

        if not queued_topics:
            logger.info("No queued topics available")
            return None

        # Sort by priority (lower number = higher priority)
        queued_topics.sort(key=lambda t: t.priority)
        return queued_topics[0]

    def update_topic_status(self, topic_id: int, status: str, script_path: Optional[str] = None) -> bool:
        """
        Update topic status.

        Args:
            topic_id: Topic ID
            status: New status
            script_path: Optional path to generated script

        Returns:
            True if successful, False otherwise
        """
        topic = self.get_topic_by_id(topic_id)

        if not topic:
            logger.error(f"Topic with ID {topic_id} not found")
            return False

        topic.status = status
        topic.updated_at = datetime.now().isoformat()

        if script_path:
            topic.script_path = script_path

        self._save_topics()
        logger.info(f"Updated topic {topic_id} status to '{status}'")
        return True

    def add_topic(self, topic: Topic) -> bool:
        """
        Add a new topic.

        Args:
            topic: Topic to add

        Returns:
            True if successful, False otherwise
        """
        try:
            # Generate new ID if not set
            if topic.id == 0:
                topic.id = max([t.id for t in self.topics], default=0) + 1

            topic.created_at = datetime.now().isoformat()
            topic.updated_at = datetime.now().isoformat()

            self.topics.append(topic)
            self._save_topics()

            logger.info(f"Added new topic: {topic.title}")
            return True

        except Exception as e:
            logger.error(f"Error adding topic: {e}")
            return False

    def add_research_source(self, topic_id: int, source: str) -> bool:
        """
        Add a research source to a topic.

        Args:
            topic_id: Topic ID
            source: Research source URL or reference

        Returns:
            True if successful, False otherwise
        """
        topic = self.get_topic_by_id(topic_id)

        if not topic:
            logger.error(f"Topic with ID {topic_id} not found")
            return False

        if source not in topic.research_sources:
            topic.research_sources.append(source)
            topic.updated_at = datetime.now().isoformat()
            self._save_topics()
            logger.info(f"Added research source to topic {topic_id}")
            return True

        return False

    def get_stats(self) -> Dict[str, int]:
        """
        Get statistics about topics.

        Returns:
            Dictionary with topic statistics
        """
        stats = {
            'total': len(self.topics),
            'queued': len(self.get_topics_by_status('queued')),
            'in_progress': len(self.get_topics_by_status('in_progress')),
            'script_generated': len(self.get_topics_by_status('script_generated')),
            'completed': len(self.get_topics_by_status('completed'))
        }
        return stats

    def __repr__(self) -> str:
        """String representation."""
        stats = self.get_stats()
        return f"TopicManager(total={stats['total']}, queued={stats['queued']}, completed={stats['completed']})"
