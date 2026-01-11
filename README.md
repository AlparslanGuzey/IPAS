# IPAS - Intelligent Pilot Advisory System

A multi-agent prototype system featuring Coordinator, Weather, Database, and RAG (Retrieval-Augmented Generation) agents with MATLAB/Simulink integration for aviation decision support.

## Project Overview

This project implements a comprehensive multi-agent system designed to:

1. **Parse and analyze aviation weather data** (METAR/TAF formats)
2. **Provide intelligent document retrieval** using RAG pipelines on aviation documentation (FCOM/AIP)
3. **Coordinate multiple specialized agents** for complex aviation queries
4. **Interface with MATLAB/Simulink** for confidence baseline modeling
5. **Evaluate system performance** with accuracy and latency metrics

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Coordinator Agent                     │
│  (Orchestrates multi-agent collaboration)                │
└─────┬───────────────────┬──────────────┬────────────────┘
      │                   │              │
      ▼                   ▼              ▼
┌──────────┐      ┌──────────────┐  ┌─────────────┐
│ Weather  │      │   RAG Agent  │  │  DB Agent   │
│  Agent   │      │ (Doc Search) │  │ (Database)  │
└──────────┘      └──────────────┘  └─────────────┘
      │                   │                  │
      └───────────────────┴──────────────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │  MATLAB/Simulink      │
              │  Integration Layer    │
              └───────────────────────┘
```

## Features

- **Weather Agent**: Parses METAR/TAF aviation weather reports and answers weather-related queries
- **RAG Agent**: Retrieval-augmented generation on aviation documents (FCOM, AIP, etc.)
- **Database Agent**: Manages persistent storage and historical data
- **Coordinator Agent**: Orchestrates multi-agent interactions and query routing
- **MATLAB Integration**: Interfaces with MATLAB/Simulink for signal processing and confidence modeling
- **Evaluation Framework**: Reproduces accuracy and latency metrics for system performance

## Project Structure

```
IPAS/
├── src/
│   ├── agents/              # Agent implementations
│   │   ├── coordinator.py   # Main coordinator agent
│   │   ├── weather.py       # Weather agent (METAR/TAF parsing)
│   │   ├── rag.py          # RAG agent for document retrieval
│   │   └── database.py     # Database agent
│   ├── core/               # Core system components
│   │   ├── agent_base.py   # Base agent class
│   │   └── message_bus.py  # Inter-agent communication
│   ├── utils/              # Utility functions
│   ├── matlab_interface/   # MATLAB/Simulink integration
│   └── evaluation/         # Evaluation harness
├── tests/                  # Test suite
├── docs/                   # Documentation
├── data/                   # Data directory
│   ├── sample_docs/        # Sample aviation documents
│   ├── metar_taf/         # Weather data samples
│   └── logs/              # System logs
├── config/                # Configuration files
├── requirements.txt       # Python dependencies
├── environment.yml        # Conda environment specification
├── pyproject.toml        # Project configuration
└── README.md             # This file
```

## Week 0: Environment Setup

### Day 1: Lock Python Runtime (PyCharm-friendly)

**Goal**: Create one reproducible Python environment for everything.

#### Using Conda (Recommended)

```bash
# Create conda environment
conda env create -f environment.yml

# Activate environment
conda activate ipas

# Verify installation
python --version  # Should show Python 3.11.x
pytest --version
ruff --version
```

#### Using venv + pip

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

#### PyCharm Setup

1. Open PyCharm
2. File → Settings → Project → Python Interpreter
3. Add Interpreter → Conda Environment (or Virtual Environment)
4. Select the `ipas` environment
5. Verify that pytest and ruff are recognized

**Expected Output**: PyCharm runs pytest and ruff inside the ipas environment!

### Day 2: Verify MATLAB/Simulink + Architecture

#### MATLAB Verification (if available)

In MATLAB command window:

```matlab
% Check MATLAB version
version

% Check architecture
computer('arch')
% Should show 'glnxa64' on Linux, 'maci64' on Intel Mac, 'maca64' on Apple Silicon

% Check MATLAB root
matlabroot
```

#### Python-MATLAB Interface Setup

```python
# Test MATLAB engine for Python
import matlab.engine

# Start MATLAB engine
eng = matlab.engine.start_matlab()

# Run simple command
result = eng.sqrt(4.0)
print(f"MATLAB sqrt(4.0) = {result}")

# Close engine
eng.quit()
```

## Getting Started

### 1. Install Dependencies

```bash
# Using conda (recommended)
conda env create -f environment.yml
conda activate ipas

# OR using pip
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your API keys
# - ANTHROPIC_API_KEY=your_key_here
# - OPENAI_API_KEY=your_key_here
```

### 3. Run Tests

```bash
# Run all tests
pytest

# Run specific test suite
pytest tests/test_weather.py

# Run with coverage
pytest --cov=src tests/
```

### 4. Start the System

```bash
# Run the coordinator
python -m src.agents.coordinator

# Or use the CLI
python -m src.cli --help
```

## Development

### Code Quality

```bash
# Format code with black
black src/ tests/

# Lint with ruff
ruff check src/ tests/

# Type checking with mypy
mypy src/
```

### Running Tests

```bash
# All tests
pytest

# Skip slow tests
pytest -m "not slow"

# Skip MATLAB tests (if MATLAB not available)
pytest -m "not matlab"

# Integration tests only
pytest -m integration
```

## Roadmap

### Phase 1: Core Multi-Agent System ✓ (Setup Complete)
- [x] Project structure
- [x] Python environment
- [ ] Base agent implementation
- [ ] Message bus for inter-agent communication

### Phase 2: Specialized Agents
- [ ] Weather Agent (METAR/TAF parsing)
- [ ] RAG Agent (document retrieval)
- [ ] Database Agent (persistence)
- [ ] Coordinator Agent (orchestration)

### Phase 3: MATLAB Integration
- [ ] MATLAB Engine setup
- [ ] Signal logging interface
- [ ] Confidence baseline models
- [ ] Python-MATLAB data bridge

### Phase 4: Evaluation
- [ ] Accuracy metrics
- [ ] Latency benchmarks
- [ ] Performance profiling
- [ ] Results visualization

## Contributing

1. Create a feature branch from `main`
2. Make your changes
3. Run tests and linters
4. Submit a pull request

## License

See [LICENSE](LICENSE) file for details.

## References

- METAR/TAF Format: [NOAA Aviation Weather](https://www.aviationweather.gov/metar)
- RAG Architecture: [LangChain Documentation](https://python.langchain.com/)
- MATLAB Engine API: [MathWorks Documentation](https://www.mathworks.com/help/matlab/matlab-engine-for-python.html)
