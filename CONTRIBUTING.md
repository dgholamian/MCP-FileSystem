# Contributing to MCP Filesystem Server

Thank you for considering contributing to this project! This is a learning-friendly repository.

## How to Contribute

### Reporting Bugs

Open an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your environment (Python version, OS, Claude Desktop version)

### Suggesting Features

Open an issue with:
- Use case description
- Proposed solution
- Why it would be useful

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow existing code style
   - Add comments for complex logic
   - Test your changes with `examples/demo.py`

4. **Commit with clear messages**
   ```bash
   git commit -m "Add: description of feature"
   ```

5. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR-USERNAME/mcp-filesystem-server-python.git
cd mcp-filesystem-server-python

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Test
python examples/demo.py
```

## Code Style

- Follow PEP 8 guidelines
- Use type hints where possible
- Add docstrings to functions
- Keep functions focused and readable

## Testing

Before submitting:
1. Run `python examples/demo.py` - should execute without errors
2. Test with Claude Desktop if possible
3. Verify all new tools work as expected

## Ideas for Contributions

- [ ] Add file copy tool
- [ ] Add archive/zip operations
- [ ] Add regex search support
- [ ] Improve error messages
- [ ] Add file watching capability
- [ ] Better binary file handling
- [ ] Performance optimizations
- [ ] Additional examples
- [ ] Documentation improvements

## Questions?

Open an issue for discussion!

---

**Thank you for contributing!** 🎉
