"""Base agent class for IPAS multi-agent system."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from datetime import datetime
from pydantic import BaseModel, Field
import logging


class Message(BaseModel):
    """Message passed between agents."""

    sender: str
    receiver: str
    content: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)
    message_id: str
    correlation_id: Optional[str] = None

    class Config:
        """Pydantic config."""
        arbitrary_types_allowed = True


class AgentConfig(BaseModel):
    """Configuration for an agent."""

    name: str
    agent_type: str
    max_retries: int = 3
    timeout_seconds: float = 30.0
    log_level: str = "INFO"

    class Config:
        """Pydantic config."""
        arbitrary_types_allowed = True


class BaseAgent(ABC):
    """Base class for all IPAS agents.

    Provides common functionality for:
    - Message handling
    - Logging
    - Error handling
    - State management
    """

    def __init__(self, config: AgentConfig):
        """Initialize base agent.

        Args:
            config: Agent configuration
        """
        self.config = config
        self.name = config.name
        self.agent_type = config.agent_type
        self.state: Dict[str, Any] = {}
        self.message_bus: Optional[Any] = None

        # Setup logging
        self.logger = logging.getLogger(f"ipas.{self.name}")
        self.logger.setLevel(getattr(logging, config.log_level))

        self.logger.info(f"Initialized {self.agent_type} agent: {self.name}")

    def set_message_bus(self, message_bus: Any) -> None:
        """Set the message bus for inter-agent communication.

        Args:
            message_bus: MessageBus instance
        """
        self.message_bus = message_bus
        self.logger.debug(f"Message bus set for {self.name}")

    @abstractmethod
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming message.

        Args:
            message: Incoming message to process

        Returns:
            Optional response message
        """
        pass

    @abstractmethod
    async def initialize(self) -> None:
        """Initialize agent resources.

        Called once before agent starts processing messages.
        """
        pass

    @abstractmethod
    async def shutdown(self) -> None:
        """Cleanup agent resources.

        Called when agent is shutting down.
        """
        pass

    async def send_message(self, receiver: str, content: Dict[str, Any],
                          correlation_id: Optional[str] = None) -> None:
        """Send message to another agent.

        Args:
            receiver: Name of receiving agent
            content: Message content
            correlation_id: Optional correlation ID for request tracking
        """
        if not self.message_bus:
            raise RuntimeError(f"Message bus not set for agent {self.name}")

        message = Message(
            sender=self.name,
            receiver=receiver,
            content=content,
            message_id=self._generate_message_id(),
            correlation_id=correlation_id
        )

        self.logger.debug(f"Sending message to {receiver}: {message.message_id}")
        await self.message_bus.publish(message)

    def _generate_message_id(self) -> str:
        """Generate unique message ID.

        Returns:
            Unique message identifier
        """
        import uuid
        return f"{self.name}_{uuid.uuid4().hex[:8]}"

    def update_state(self, key: str, value: Any) -> None:
        """Update agent state.

        Args:
            key: State key
            value: State value
        """
        self.state[key] = value
        self.logger.debug(f"State updated: {key}")

    def get_state(self, key: str, default: Any = None) -> Any:
        """Get agent state value.

        Args:
            key: State key
            default: Default value if key not found

        Returns:
            State value or default
        """
        return self.state.get(key, default)

    def __repr__(self) -> str:
        """String representation of agent."""
        return f"{self.__class__.__name__}(name='{self.name}', type='{self.agent_type}')"
