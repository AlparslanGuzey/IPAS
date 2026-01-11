# IPAS Quick Start Guide

Get up and running with the IPAS multi-agent system in minutes.

## Prerequisites

- Python 3.11+
- (Optional) MATLAB R2020b+ for MATLAB integration
- (Optional) Conda for environment management

## Installation

### Option 1: Using Conda (Recommended)

```bash
# Clone the repository
cd /path/to/IPAS

# Create environment
conda env create -f environment.yml

# Activate environment
conda activate ipas

# Verify installation
python -c "import src; print(f'IPAS v{src.__version__}')"
```

### Option 2: Using pip + venv

```bash
# Create virtual environment
python3.11 -m venv venv

# Activate environment
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows

# Install dependencies
pip install -U pip
pip install -r requirements.txt
```

## Configuration

### 1. Create Environment File

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
nano .env  # or use your preferred editor
```

### 2. Set API Keys (Optional)

If you plan to use LLM features, add your API keys to `.env`:

```bash
ANTHROPIC_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
```

## Quick Test

### Test 1: Weather Agent

Parse a sample METAR weather report:

```bash
python -m src.cli test-weather "KJFK 121853Z 31008KT 10SM FEW250 M04/M17 A3034"
```

Expected output:
```
✓ Successfully parsed METAR

Weather Data:
┌─────────────┬─────────────┐
│ Parameter   │ Value       │
├─────────────┼─────────────┤
│ Station     │ KJFK        │
│ Temperature │ -4°C        │
│ Wind        │ 310° at 8kt │
│ Visibility  │ 16093m      │
└─────────────┴─────────────┘
```

### Test 2: Run All Tests

```bash
# Run test suite
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_agents.py::TestWeatherAgent
```

### Test 3: Run Multi-Agent System

Start the full system:

```bash
# Run for 30 seconds
python -m src.cli run --duration 30

# Run until interrupted (Ctrl+C to stop)
python -m src.cli run
```

Expected output:
```
IPAS Multi-Agent System
Intelligent Pilot Advisory System

Initializing agents...
✓ All agents registered

Starting message bus...
✓ System running

Active Agents:
┌────────────────────┬─────────────┬─────────┐
│ Agent Name         │ Type        │ Status  │
├────────────────────┼─────────────┼─────────┤
│ coordinator_agent  │ coordinator │ Running │
│ weather_agent      │ weather     │ Running │
│ rag_agent          │ rag         │ Running │
│ database_agent     │ database    │ Running │
└────────────────────┴─────────────┴─────────┘
```

## MATLAB Integration (Optional)

### Verify MATLAB Installation

```python
from src.matlab_interface.matlab_bridge import MATLABBridge

# Test connection
bridge = MATLABBridge()
if bridge.connect():
    print("✓ MATLAB connected")
    result = bridge.eval("sqrt(16)")
    print(f"  sqrt(16) = {result}")
    bridge.disconnect()
else:
    print("✗ MATLAB not available")
```

See [MATLAB_INTEGRATION.md](MATLAB_INTEGRATION.md) for detailed setup.

## Project Structure

```
IPAS/
├── src/
│   ├── agents/          # Weather, RAG, DB, Coordinator agents
│   ├── core/            # Base agent, message bus
│   ├── matlab_interface/# MATLAB integration
│   └── cli.py           # Command-line interface
├── tests/               # Test suite
├── data/                # Sample data and logs
├── docs/                # Documentation
└── config/              # Configuration files
```

## Next Steps

1. **Explore Agents**: Read individual agent documentation
   - [Weather Agent](../src/agents/weather.py) - METAR/TAF parsing
   - [RAG Agent](../src/agents/rag.py) - Document retrieval
   - [Database Agent](../src/agents/database.py) - Data persistence
   - [Coordinator](../src/agents/coordinator.py) - Multi-agent orchestration

2. **MATLAB Integration**: Set up Simulink models
   - See [MATLAB_INTEGRATION.md](MATLAB_INTEGRATION.md)

3. **Add Documents**: Index aviation documents for RAG
   - Place PDFs in `data/sample_docs/`
   - Run indexing script (coming soon)

4. **Customize**: Adapt agents for your specific use case

## Common Tasks

### Run Specific Tests

```bash
# All tests
pytest

# Skip slow tests
pytest -m "not slow"

# Skip MATLAB tests
pytest -m "not matlab"

# Integration tests only
pytest -m integration

# Verbose output
pytest -v
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
ruff check src/ tests/

# Type check
mypy src/
```

### Development Mode

```bash
# Install in development mode
pip install -e .

# Run with debug logging
python -m src.cli run --log-level DEBUG
```

## Troubleshooting

### ImportError: No module named 'src'

Make sure you're running from the project root:
```bash
cd /path/to/IPAS
python -m src.cli --help
```

### Tests Failing

Update dependencies:
```bash
pip install -U -r requirements.txt
```

### MATLAB Not Found

Either:
1. Install MATLAB Engine for Python (see MATLAB_INTEGRATION.md)
2. Skip MATLAB tests: `pytest -m "not matlab"`

## Getting Help

- **Documentation**: See `docs/` folder
- **Issues**: Check GitHub issues
- **Tests**: Look at `tests/` for usage examples

## What's Next?

Based on your project plan, you should:

1. ✓ Complete Week 0 environment setup
2. Implement Weather Agent METAR/TAF parsing
3. Build RAG pipeline with sample documents
4. Create MATLAB confidence baseline
5. Develop evaluation harness

Happy coding! 🚀
