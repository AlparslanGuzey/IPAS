"""MATLAB/Simulink integration bridge for IPAS."""

from typing import Optional, Any, Dict, List
import logging
import numpy as np


class MATLABBridge:
    """Bridge for Python-MATLAB communication.

    Provides interface to:
    - Start/stop MATLAB engine
    - Run MATLAB functions and scripts
    - Transfer data between Python and MATLAB
    - Log signals from Simulink models
    - Run confidence baseline models
    """

    def __init__(self, matlab_path: Optional[str] = None):
        """Initialize MATLAB bridge.

        Args:
            matlab_path: Optional path to MATLAB installation
        """
        self.matlab_path = matlab_path
        self.engine = None
        self.is_connected = False

        self.logger = logging.getLogger("ipas.matlab_bridge")
        self.logger.setLevel(logging.INFO)

    def connect(self) -> bool:
        """Connect to MATLAB engine.

        Returns:
            True if connection successful, False otherwise
        """
        try:
            import matlab.engine

            self.logger.info("Starting MATLAB engine...")
            self.engine = matlab.engine.start_matlab()
            self.is_connected = True

            # Get MATLAB version info
            version = self.engine.version()
            self.logger.info(f"Connected to MATLAB version: {version}")

            return True

        except ImportError:
            self.logger.error(
                "MATLAB Engine for Python not installed. "
                "Install with: pip install matlabengine"
            )
            return False
        except Exception as e:
            self.logger.error(f"Failed to connect to MATLAB: {e}", exc_info=True)
            return False

    def disconnect(self) -> None:
        """Disconnect from MATLAB engine."""
        if self.engine and self.is_connected:
            self.logger.info("Disconnecting from MATLAB...")
            self.engine.quit()
            self.engine = None
            self.is_connected = False

    def eval(self, command: str) -> Any:
        """Evaluate MATLAB command.

        Args:
            command: MATLAB command string

        Returns:
            Result of command execution

        Raises:
            RuntimeError: If not connected to MATLAB
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to MATLAB. Call connect() first.")

        self.logger.debug(f"Evaluating MATLAB command: {command}")
        result = self.engine.eval(command, nargout=1)
        return result

    def call_function(self, func_name: str, *args, **kwargs) -> Any:
        """Call MATLAB function.

        Args:
            func_name: Name of MATLAB function
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Function result

        Raises:
            RuntimeError: If not connected to MATLAB
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to MATLAB. Call connect() first.")

        self.logger.debug(f"Calling MATLAB function: {func_name}")

        # Get function handle
        func = getattr(self.engine, func_name)

        # Call function
        nargout = kwargs.pop('nargout', 1)
        result = func(*args, nargout=nargout, **kwargs)

        return result

    def run_script(self, script_path: str) -> None:
        """Run MATLAB script.

        Args:
            script_path: Path to MATLAB script (.m file)

        Raises:
            RuntimeError: If not connected to MATLAB
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to MATLAB. Call connect() first.")

        self.logger.info(f"Running MATLAB script: {script_path}")
        self.engine.run(script_path, nargout=0)

    def python_to_matlab(self, data: Any) -> Any:
        """Convert Python data to MATLAB format.

        Args:
            data: Python data (list, numpy array, etc.)

        Returns:
            MATLAB-compatible data
        """
        import matlab

        if isinstance(data, np.ndarray):
            # Convert numpy array to MATLAB array
            if data.ndim == 1:
                return matlab.double(data.tolist())
            else:
                return matlab.double(data.tolist())
        elif isinstance(data, list):
            return matlab.double(data)
        else:
            return data

    def matlab_to_python(self, data: Any) -> Any:
        """Convert MATLAB data to Python format.

        Args:
            data: MATLAB data

        Returns:
            Python-compatible data (numpy array, list, etc.)
        """
        import matlab

        if isinstance(data, matlab.double):
            # Convert MATLAB double to numpy array
            return np.array(data._data).reshape(data.size)
        else:
            return data

    def load_simulink_model(self, model_name: str) -> None:
        """Load Simulink model.

        Args:
            model_name: Name of Simulink model

        Raises:
            RuntimeError: If not connected to MATLAB
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to MATLAB. Call connect() first.")

        self.logger.info(f"Loading Simulink model: {model_name}")
        self.engine.load_system(model_name, nargout=0)

    def run_simulink_model(
        self,
        model_name: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Run Simulink model simulation.

        Args:
            model_name: Name of Simulink model
            parameters: Optional simulation parameters

        Returns:
            Simulation results

        Raises:
            RuntimeError: If not connected to MATLAB
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to MATLAB. Call connect() first.")

        self.logger.info(f"Running Simulink simulation: {model_name}")

        # Set parameters if provided
        if parameters:
            for param, value in parameters.items():
                self.engine.set_param(model_name, param, str(value), nargout=0)

        # Run simulation
        self.engine.sim(model_name, nargout=0)

        # Get results (placeholder - actual implementation depends on model)
        results = {
            "status": "completed",
            "model": model_name
        }

        return results

    def log_signals(self, model_name: str, signal_names: List[str]) -> Dict[str, np.ndarray]:
        """Log signals from Simulink model.

        Args:
            model_name: Name of Simulink model
            signal_names: List of signal names to log

        Returns:
            Dictionary mapping signal names to logged data

        Raises:
            RuntimeError: If not connected to MATLAB
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to MATLAB. Call connect() first.")

        self.logger.info(f"Logging signals from {model_name}: {signal_names}")

        # TODO: Implement signal logging
        # This would typically involve:
        # 1. Configure logging for specified signals
        # 2. Run simulation
        # 3. Extract logged data
        # 4. Convert to Python/numpy format

        # Placeholder return
        logged_data = {
            signal: np.array([])
            for signal in signal_names
        }

        return logged_data

    def get_workspace_variable(self, var_name: str) -> Any:
        """Get variable from MATLAB workspace.

        Args:
            var_name: Variable name

        Returns:
            Variable value

        Raises:
            RuntimeError: If not connected to MATLAB
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to MATLAB. Call connect() first.")

        self.logger.debug(f"Getting workspace variable: {var_name}")
        value = self.engine.workspace[var_name]
        return self.matlab_to_python(value)

    def set_workspace_variable(self, var_name: str, value: Any) -> None:
        """Set variable in MATLAB workspace.

        Args:
            var_name: Variable name
            value: Variable value

        Raises:
            RuntimeError: If not connected to MATLAB
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to MATLAB. Call connect() first.")

        self.logger.debug(f"Setting workspace variable: {var_name}")
        matlab_value = self.python_to_matlab(value)
        self.engine.workspace[var_name] = matlab_value

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
        return False
