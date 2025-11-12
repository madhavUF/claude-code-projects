# Indian History YouTube Automation

An AI-powered system for generating engaging, historically accurate video scripts about Indian history for YouTube content creation.

## Project Overview

This project automates the content creation pipeline for educational YouTube videos focused on Indian history. It uses AI (Claude or GPT) to generate well-researched, engaging scripts that make Indian history accessible to a general audience.

### Current Features (Sprint 1 - Week 1)

- **Script Generation**: AI-powered generation of video scripts with historical accuracy
- **Topic Management**: Organize and track topics through different stages
- **Flexible Configuration**: YAML-based configuration and prompt templates
- **Multi-Provider Support**: Works with both Anthropic (Claude) and OpenAI (GPT)
- **Structured Output**: Scripts saved with metadata and ready for human review

### Coming Soon

- Voice generation (text-to-speech)
- Video assembly (images + audio)
- YouTube upload automation
- Analytics and optimization

## Project Structure

```
indian-history-youtube-automation/
├── config/
│   ├── config.yaml              # Main configuration
│   └── prompts/
│       └── script_prompts.yaml  # AI prompt templates
├── data/
│   ├── topics.json              # Queue of topics
│   ├── scripts/                 # Generated scripts
│   ├── audio/                   # Generated audio (future)
│   ├── images/                  # Images/visuals (future)
│   └── videos/                  # Final videos (future)
├── src/
│   ├── content/
│   │   ├── script_generator.py  # AI script generation
│   │   └── topic_manager.py     # Topic management
│   ├── utils/
│   │   ├── config.py            # Configuration loader
│   │   └── logger.py            # Logging utilities
│   ├── media/                   # Media creation (future)
│   ├── publishing/              # YouTube operations (future)
│   └── storage/                 # Data persistence (future)
├── main.py                      # CLI orchestrator
├── requirements.txt             # Python dependencies
└── .env                         # API keys (you create this)
```

## Setup Instructions

### Prerequisites

- Python 3.9 or higher
- API key from Anthropic (Claude) or OpenAI (GPT)
- pip (Python package manager)

### Step 1: Clone or Navigate to Project

```bash
cd indian-history-youtube-automation
```

### Step 2: Create Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure API Keys

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your API key:

```env
# For Claude (recommended)
ANTHROPIC_API_KEY=your_api_key_here
AI_PROVIDER=anthropic

# OR for OpenAI
# OPENAI_API_KEY=your_api_key_here
# AI_PROVIDER=openai
```

#### Getting API Keys

**Anthropic Claude:**
1. Visit https://console.anthropic.com/
2. Sign up or log in
3. Go to API Keys section
4. Create a new API key

**OpenAI:**
1. Visit https://platform.openai.com/
2. Sign up or log in
3. Go to API Keys
4. Create a new API key

### Step 5: Verify Setup

```bash
python main.py stats
```

You should see statistics about your topics.

## Usage

### List All Topics

```bash
python main.py list
```

Filter by status:
```bash
python main.py list --status queued
```

### Research a Topic (Optional)

Get background research before generating script:

```bash
python main.py research 1
```

### Generate a Script

Generate script for next queued topic:
```bash
python main.py generate
```

Generate script for specific topic:
```bash
python main.py generate --topic-id 1
```

### View Generated Script

Scripts are saved in `data/scripts/` with metadata:

```bash
cat data/scripts/1_20250107_123456_the_indus_valley_civilization.md
```

### Review and Edit Scripts

1. Generated scripts are saved as Markdown files
2. Review for historical accuracy
3. Make any necessary edits
4. Scripts are ready for the next phase (voice generation)

### Show Statistics

```bash
python main.py stats
```

## Configuration

### Main Configuration (`config/config.yaml`)

Key settings you can customize:

```yaml
content:
  ai_provider: "anthropic"  # or "openai"
  model: "claude-sonnet-4-5-20250929"  # or "gpt-4"
  temperature: 0.7

  script:
    target_duration_seconds: 600  # 10 minutes
    words_per_minute: 150
    target_word_count: 1500
    min_sources: 3

topics_per_week: 3
```

### Prompt Templates (`config/prompts/script_prompts.yaml`)

Customize how scripts are generated:
- System prompts for AI behavior
- Script generation templates
- Research prompts
- Fact-checking prompts

## Adding New Topics

Edit `data/topics.json` to add new topics:

```json
{
  "id": 6,
  "title": "Your Topic Title",
  "description": "Brief description",
  "priority": 6,
  "status": "queued",
  "era": "Ancient India",
  "estimated_date": "500 BCE",
  "keywords": ["keyword1", "keyword2"],
  "research_sources": []
}
```

## Development Workflow

### Week 1 Sprint Goals (Current)

- [x] Set up project structure
- [x] Build script generator with AI
- [x] Create topic management system
- [x] Add manual review workflow
- [x] Basic logging and error handling

### Next Steps (Week 2+)

- [ ] Add voice generation (ElevenLabs/Google TTS)
- [ ] Implement video assembly
- [ ] YouTube upload automation
- [ ] Database for better tracking
- [ ] Cost monitoring and optimization

## Example Output

When you run `python main.py generate`, you'll get:

```
================================================================================
Topic: The Indus Valley Civilization: Secrets of Ancient Urban Planning
Era: Ancient India (3300-1300 BCE)
Description: Explore the sophisticated urban planning, drainage systems...
================================================================================

[Generation process...]

================================================================================
SUCCESS! Script generated and saved to:
/path/to/data/scripts/1_20250107_123456_the_indus_valley_civilization.md
================================================================================

Next steps:
1. Review the script for historical accuracy
2. Make any necessary edits
3. Once approved, mark topic as completed
```

## Troubleshooting

### "API key not found" error

Make sure you:
1. Created a `.env` file (not `.env.example`)
2. Added your API key to the `.env` file
3. Set the correct `AI_PROVIDER` variable

### Import errors

Make sure you installed dependencies:
```bash
pip install -r requirements.txt
```

### "No topics found"

The `data/topics.json` file should exist with sample topics. If not, create it or copy from the project template.

## Cost Considerations

- **Claude Sonnet 4.5**: ~$3 per million input tokens, ~$15 per million output tokens
- **GPT-4**: ~$30 per million input tokens, ~$60 per million output tokens

A typical 1500-word script generation costs:
- Claude: ~$0.05-0.10 per script
- GPT-4: ~$0.15-0.25 per script

Set cost limits in `config/config.yaml`:
```yaml
cost_management:
  max_daily_cost_usd: 10.00
  alert_threshold_usd: 8.00
```

## Code Quality

### Run Tests (Coming Soon)

```bash
pytest tests/
```

### Code Formatting

```bash
black src/
```

### Type Checking

```bash
mypy src/
```

## Contributing

This is a personal project, but suggestions are welcome! Areas for improvement:

- Historical accuracy verification
- Better prompt engineering
- Additional AI providers
- Video editing automation
- Analytics integration

## License

This project is for educational purposes. Please respect historical accuracy and cultural sensitivity when creating content about Indian history.

## Resources

- [Anthropic Claude Documentation](https://docs.anthropic.com/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- Indian History Resources:
  - Ancient India (Romila Thapar)
  - NCERT History Textbooks
  - Archaeological Survey of India
  - Indian Council of Historical Research

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review configuration files
3. Check logs in `logs/app.log`

---

**Built with:** Python, Claude AI, and a passion for making Indian history accessible to everyone.
