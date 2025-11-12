# Contributing to Indian History YouTube Automation

Thank you for your interest in contributing to this project!

## Development Setup

1. Fork the repository
2. Clone your fork
3. Run `./setup.sh` to set up the development environment
4. Create a feature branch: `git checkout -b feature/your-feature-name`

## Code Style

- Follow PEP 8 guidelines
- Use type hints where applicable
- Add docstrings to all functions and classes
- Keep functions focused and single-purpose

### Formatting

```bash
# Format code
black src/

# Check types
mypy src/

# Lint code
flake8 src/
```

## Testing

```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=src tests/
```

## Project Structure Guidelines

- `src/content/`: Content generation (scripts, research)
- `src/media/`: Media creation (audio, video)
- `src/publishing/`: Publishing (YouTube, social media)
- `src/storage/`: Data persistence (database, files)
- `src/utils/`: Shared utilities (config, logging)

## Adding New Features

### Adding a New AI Provider

1. Create a new client in `src/utils/api_clients.py`
2. Update `ScriptGenerator` to support the new provider
3. Add configuration in `config/config.yaml`
4. Update documentation

### Adding New Media Formats

1. Create a new module in `src/media/`
2. Follow the existing interface pattern
3. Add configuration options
4. Write tests

## Historical Accuracy

When working on content generation:

- Always prioritize historical accuracy
- Include proper citations and sources
- Be culturally sensitive
- Avoid presentism (judging historical events by modern standards)
- Verify dates, names, and events
- Include multiple perspectives when appropriate

## Commit Messages

Follow conventional commits format:

```
feat: add voice generation support
fix: correct date formatting in scripts
docs: update README with new features
refactor: simplify topic manager code
test: add tests for script generator
```

## Pull Request Process

1. Update the README.md with details of changes if applicable
2. Update the requirements.txt if you add dependencies
3. Ensure all tests pass
4. Ensure code is formatted and linted
5. Update documentation
6. Create a pull request with a clear description

## Areas for Contribution

### High Priority

- [ ] Voice generation integration (ElevenLabs, Azure)
- [ ] Video assembly automation
- [ ] YouTube upload automation
- [ ] Database integration (SQLite/PostgreSQL)
- [ ] Cost tracking and optimization

### Medium Priority

- [ ] Fact-checking integration
- [ ] Multiple language support (Hindi, regional languages)
- [ ] Thumbnail generation
- [ ] Analytics dashboard
- [ ] Batch processing

### Nice to Have

- [ ] Web UI for management
- [ ] Mobile app for review
- [ ] Community topic suggestions
- [ ] A/B testing for titles/thumbnails
- [ ] SEO optimization

## Questions or Issues?

- Check existing issues first
- Create a new issue with detailed description
- Include error messages and logs
- Describe expected vs actual behavior

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Respect historical and cultural sensitivity
- Help others learn and grow

Thank you for contributing to making Indian history more accessible!
