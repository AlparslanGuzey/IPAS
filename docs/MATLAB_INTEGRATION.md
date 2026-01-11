# MATLAB/Simulink Integration Guide

This guide explains how to integrate MATLAB and Simulink with the IPAS multi-agent system for confidence baseline modeling and signal processing.

## Overview

The MATLAB integration provides:

1. **MATLAB Engine for Python**: Execute MATLAB code from Python
2. **Simulink Model Interface**: Run simulations and log signals
3. **Data Transfer**: Seamless conversion between Python (NumPy) and MATLAB arrays
4. **Confidence Baseline**: Run models for system validation

## Prerequisites

### MATLAB Installation

Ensure you have MATLAB installed with:
- MATLAB (R2020b or later recommended)
- Simulink
- Required toolboxes (depends on your models)

### Python Package

Install MATLAB Engine for Python:

```bash
# Method 1: Using pip (if available in your MATLAB installation)
cd "matlabroot/extern/engines/python"
python setup.py install

# Method 2: Using matlabengine package
pip install matlabengine
```

Note: Replace `matlabroot` with your actual MATLAB installation path:
- Linux: `/usr/local/MATLAB/R2023b`
- Mac: `/Applications/MATLAB_R2023b.app`
- Windows: `C:\Program Files\MATLAB\R2023b`

## Verification (Week 0 - Day 2)

### Check MATLAB Installation

In MATLAB command window:

```matlab
% Check MATLAB version
version

% Check architecture
computer('arch')
% Linux: 'glnxa64'
% Mac Intel: 'maci64'
% Mac Apple Silicon: 'maca64'
% Windows: 'win64'

% Check MATLAB root directory
matlabroot
```

### Test Python-MATLAB Connection

```python
from src.matlab_interface.matlab_bridge import MATLABBridge

# Create bridge and connect
bridge = MATLABBridge()
if bridge.connect():
    print("✓ Successfully connected to MATLAB")

    # Test simple calculation
    result = bridge.eval("sqrt(16)")
    print(f"✓ MATLAB sqrt(16) = {result}")

    # Disconnect
    bridge.disconnect()
else:
    print("✗ Failed to connect to MATLAB")
```

## Basic Usage

### Using Context Manager (Recommended)

```python
from src.matlab_interface.matlab_bridge import MATLABBridge

# Automatic connection/disconnection
with MATLABBridge() as matlab:
    # Execute MATLAB commands
    result = matlab.eval("2 + 2")
    print(f"Result: {result}")  # Output: 4.0
```

### Manual Connection

```python
from src.matlab_interface.matlab_bridge import MATLABBridge

bridge = MATLABBridge()

# Connect
bridge.connect()

# Use MATLAB
result = bridge.call_function("magic", 3)
print(result)

# Disconnect when done
bridge.disconnect()
```

## Data Transfer

### Python to MATLAB

```python
import numpy as np
from src.matlab_interface.matlab_bridge import MATLABBridge

with MATLABBridge() as matlab:
    # NumPy array to MATLAB
    data = np.array([1, 2, 3, 4, 5])
    matlab.set_workspace_variable("mydata", data)

    # Verify in MATLAB
    result = matlab.eval("mean(mydata)")
    print(f"Mean: {result}")  # Output: 3.0
```

### MATLAB to Python

```python
import numpy as np
from src.matlab_interface.matlab_bridge import MATLABBridge

with MATLABBridge() as matlab:
    # Create data in MATLAB
    matlab.eval("A = magic(4)")

    # Get as NumPy array
    A = matlab.get_workspace_variable("A")
    print(type(A))  # <class 'numpy.ndarray'>
    print(A.shape)  # (4, 4)
```

## Simulink Integration

### Loading a Model

```python
from src.matlab_interface.matlab_bridge import MATLABBridge

with MATLABBridge() as matlab:
    # Load Simulink model
    model_name = "confidence_baseline"
    matlab.load_simulink_model(model_name)

    print(f"Loaded model: {model_name}")
```

### Running a Simulation

```python
from src.matlab_interface.matlab_bridge import MATLABBridge

with MATLABBridge() as matlab:
    # Run simulation with parameters
    results = matlab.run_simulink_model(
        "confidence_baseline",
        parameters={
            "StopTime": "10",
            "Solver": "ode45"
        }
    )

    print(f"Simulation completed: {results}")
```

### Logging Signals

```python
from src.matlab_interface.matlab_bridge import MATLABBridge

with MATLABBridge() as matlab:
    # Log specific signals during simulation
    logged_data = matlab.log_signals(
        "confidence_baseline",
        signal_names=["altitude", "velocity", "thrust"]
    )

    # Process logged data
    for signal_name, data in logged_data.items():
        print(f"{signal_name}: {len(data)} samples")
```

## Confidence Baseline Models

The confidence baseline provides reference implementations for validating the multi-agent system.

### Example Workflow

```python
import numpy as np
from src.matlab_interface.matlab_bridge import MATLABBridge

def run_confidence_baseline():
    """Run confidence baseline simulation."""

    with MATLABBridge() as matlab:
        # 1. Load model
        matlab.load_simulink_model("confidence_baseline")

        # 2. Set input parameters
        matlab.set_workspace_variable("wind_speed", 15.0)
        matlab.set_workspace_variable("wind_direction", 270.0)

        # 3. Run simulation
        results = matlab.run_simulink_model(
            "confidence_baseline",
            parameters={"StopTime": "60"}
        )

        # 4. Get output signals
        altitude = matlab.get_workspace_variable("altitude_log")
        velocity = matlab.get_workspace_variable("velocity_log")

        # 5. Process results in Python
        max_altitude = np.max(altitude)
        avg_velocity = np.mean(velocity)

        return {
            "max_altitude": max_altitude,
            "avg_velocity": avg_velocity,
            "status": results["status"]
        }

# Run baseline
results = run_confidence_baseline()
print(f"Baseline Results: {results}")
```

## Creating a Simple Simulink Model

For testing, create a simple Simulink model:

1. Open MATLAB
2. Type `simulink` to open Simulink
3. Create a new model: File → New → Model
4. Add blocks:
   - Signal Generator (Sources)
   - Scope (Sinks)
   - To Workspace (Sinks)
5. Connect blocks
6. Save as `test_model.slx`

### Test the Model from Python

```python
from src.matlab_interface.matlab_bridge import MATLABBridge

with MATLABBridge() as matlab:
    # Add model directory to path
    matlab.eval("addpath('path/to/model/directory')")

    # Load and run
    matlab.load_simulink_model("test_model")
    matlab.run_simulink_model("test_model")

    print("Test model ran successfully!")
```

## Integration with IPAS Agents

### Example: Weather Agent + MATLAB

```python
from src.matlab_interface.matlab_bridge import MATLABBridge
from src.agents.weather import WeatherAgent
from src.core.message_bus import MessageBus

async def weather_matlab_integration():
    """Integrate weather data with MATLAB simulation."""

    # Parse weather
    weather_agent = WeatherAgent()
    await weather_agent.initialize()

    # Get weather data (simplified)
    # In practice, this would go through message bus
    metar = "KJFK 121853Z 31008KT 10SM FEW250 M04/M17 A3034"

    # Extract wind data
    # ... (parse METAR)

    # Use in MATLAB simulation
    with MATLABBridge() as matlab:
        matlab.set_workspace_variable("wind_speed", 8.0)
        matlab.set_workspace_variable("wind_direction", 310.0)

        results = matlab.run_simulink_model("flight_model")

    return results
```

## Troubleshooting

### Common Issues

#### 1. MATLAB Engine Not Found

```
ImportError: No module named 'matlab.engine'
```

**Solution**: Install MATLAB Engine for Python (see Prerequisites)

#### 2. MATLAB Not in PATH

```
RuntimeError: Failed to start MATLAB engine
```

**Solution**: Add MATLAB to your system PATH or specify `matlab_path` when creating `MATLABBridge`

#### 3. Architecture Mismatch

On Apple Silicon Macs, ensure both Python and MATLAB are arm64:

```bash
# Check Python architecture
python -c "import platform; print(platform.machine())"

# Should output: arm64
```

#### 4. License Issues

```
License checkout failed
```

**Solution**: Verify MATLAB license is valid and not in use by another process

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

from src.matlab_interface.matlab_bridge import MATLABBridge

with MATLABBridge() as matlab:
    # Detailed logs will be printed
    matlab.eval("1+1")
```

## Performance Considerations

1. **Engine Startup**: Starting MATLAB engine takes 5-10 seconds
   - Reuse connection for multiple operations
   - Use context manager for automatic cleanup

2. **Data Transfer**: Large arrays have transfer overhead
   - Minimize data transfers between Python and MATLAB
   - Process data in MATLAB when possible

3. **Simulation Time**: Simulink simulations can be slow
   - Use compiled (accelerated) models for production
   - Run long simulations asynchronously

## Next Steps

1. Create your confidence baseline Simulink models
2. Implement signal logging for your specific use case
3. Integrate MATLAB results with evaluation harness
4. Document model-specific interfaces

## References

- [MATLAB Engine API for Python](https://www.mathworks.com/help/matlab/matlab-engine-for-python.html)
- [Simulink Documentation](https://www.mathworks.com/help/simulink/)
- [Python-MATLAB Data Type Mapping](https://www.mathworks.com/help/matlab/matlab_external/python-data-types.html)
