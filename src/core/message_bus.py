"""Message bus for inter-agent communication in IPAS."""

import asyncio
from typing import Dict, Optional, Callable, List
from collections import defaultdict
import logging

from src.core.agent_base import Message, BaseAgent


class MessageBus:
    """Message bus for routing messages between agents.

    Provides publish-subscribe pattern for agent communication with:
    - Message routing
    - Queue management
    - Dead letter handling
    """

    def __init__(self, max_queue_size: int = 1000):
        """Initialize message bus.

        Args:
            max_queue_size: Maximum messages per agent queue
        """
        self.agents: Dict[str, BaseAgent] = {}
        self.queues: Dict[str, asyncio.Queue] = {}
        self.handlers: Dict[str, Callable] = {}
        self.max_queue_size = max_queue_size
        self.running = False
        self.tasks: List[asyncio.Task] = []

        self.logger = logging.getLogger("ipas.message_bus")
        self.logger.setLevel(logging.INFO)

        # Message statistics
        self.stats = {
            "messages_sent": 0,
            "messages_delivered": 0,
            "messages_failed": 0,
        }

    def register_agent(self, agent: BaseAgent) -> None:
        """Register an agent with the message bus.

        Args:
            agent: Agent to register
        """
        if agent.name in self.agents:
            raise ValueError(f"Agent {agent.name} already registered")

        self.agents[agent.name] = agent
        self.queues[agent.name] = asyncio.Queue(maxsize=self.max_queue_size)
        agent.set_message_bus(self)

        self.logger.info(f"Registered agent: {agent.name}")

    def unregister_agent(self, agent_name: str) -> None:
        """Unregister an agent from the message bus.

        Args:
            agent_name: Name of agent to unregister
        """
        if agent_name in self.agents:
            del self.agents[agent_name]
            del self.queues[agent_name]
            self.logger.info(f"Unregistered agent: {agent_name}")

    async def publish(self, message: Message) -> None:
        """Publish a message to the bus.

        Args:
            message: Message to publish
        """
        receiver = message.receiver

        if receiver not in self.queues:
            self.logger.error(f"Unknown receiver: {receiver}")
            self.stats["messages_failed"] += 1
            return

        try:
            await self.queues[receiver].put(message)
            self.stats["messages_sent"] += 1
            self.logger.debug(
                f"Message queued: {message.sender} -> {receiver} ({message.message_id})"
            )
        except asyncio.QueueFull:
            self.logger.error(f"Queue full for agent: {receiver}")
            self.stats["messages_failed"] += 1

    async def _process_agent_messages(self, agent_name: str) -> None:
        """Process messages for a specific agent.

        Args:
            agent_name: Name of agent to process messages for
        """
        agent = self.agents[agent_name]
        queue = self.queues[agent_name]

        self.logger.info(f"Starting message processing for: {agent_name}")

        while self.running:
            try:
                # Wait for message with timeout to allow checking running flag
                message = await asyncio.wait_for(queue.get(), timeout=1.0)

                try:
                    # Process message
                    response = await agent.process_message(message)

                    self.stats["messages_delivered"] += 1

                    # If agent returns a response, publish it
                    if response:
                        await self.publish(response)

                except Exception as e:
                    self.logger.error(
                        f"Error processing message in {agent_name}: {e}",
                        exc_info=True
                    )
                    self.stats["messages_failed"] += 1

            except asyncio.TimeoutError:
                # No message received, continue loop
                continue
            except Exception as e:
                self.logger.error(
                    f"Error in message loop for {agent_name}: {e}",
                    exc_info=True
                )

        self.logger.info(f"Stopped message processing for: {agent_name}")

    async def start(self) -> None:
        """Start the message bus.

        Begins processing messages for all registered agents.
        """
        if self.running:
            self.logger.warning("Message bus already running")
            return

        self.running = True
        self.logger.info("Starting message bus")

        # Initialize all agents
        for agent in self.agents.values():
            try:
                await agent.initialize()
            except Exception as e:
                self.logger.error(f"Error initializing {agent.name}: {e}", exc_info=True)

        # Start message processing tasks for each agent
        for agent_name in self.agents:
            task = asyncio.create_task(self._process_agent_messages(agent_name))
            self.tasks.append(task)

        self.logger.info(f"Message bus started with {len(self.agents)} agents")

    async def stop(self) -> None:
        """Stop the message bus.

        Shuts down all agents and stops message processing.
        """
        if not self.running:
            return

        self.logger.info("Stopping message bus")
        self.running = False

        # Wait for all tasks to complete
        if self.tasks:
            await asyncio.gather(*self.tasks, return_exceptions=True)
            self.tasks.clear()

        # Shutdown all agents
        for agent in self.agents.values():
            try:
                await agent.shutdown()
            except Exception as e:
                self.logger.error(f"Error shutting down {agent.name}: {e}", exc_info=True)

        self.logger.info("Message bus stopped")
        self._log_stats()

    def _log_stats(self) -> None:
        """Log message bus statistics."""
        self.logger.info("Message Bus Statistics:")
        self.logger.info(f"  Messages Sent: {self.stats['messages_sent']}")
        self.logger.info(f"  Messages Delivered: {self.stats['messages_delivered']}")
        self.logger.info(f"  Messages Failed: {self.stats['messages_failed']}")

    def get_stats(self) -> Dict[str, int]:
        """Get message bus statistics.

        Returns:
            Dictionary of statistics
        """
        return self.stats.copy()

    def get_agent_queue_size(self, agent_name: str) -> int:
        """Get current queue size for an agent.

        Args:
            agent_name: Name of agent

        Returns:
            Current queue size
        """
        if agent_name not in self.queues:
            return 0
        return self.queues[agent_name].qsize()
