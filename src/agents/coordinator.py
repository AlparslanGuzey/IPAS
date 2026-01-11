"""Coordinator Agent for orchestrating multi-agent collaboration."""

from typing import Optional, Dict, Any, List
import logging
import asyncio

from src.core.agent_base import BaseAgent, AgentConfig, Message


class CoordinatorAgent(BaseAgent):
    """Coordinator agent that orchestrates multi-agent collaboration.

    Capabilities:
    - Route queries to appropriate agents
    - Coordinate multi-step tasks across agents
    - Aggregate responses from multiple agents
    - Track task progress and dependencies
    - Provide unified interface for user queries
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Coordinator Agent.

        Args:
            config: Agent configuration (uses defaults if not provided)
        """
        if config is None:
            config = AgentConfig(
                name="coordinator_agent",
                agent_type="coordinator",
                log_level="INFO"
            )

        super().__init__(config)

        # Track active tasks and pending responses
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        self.pending_responses: Dict[str, List[Message]] = {}

        # Available agents registry
        self.available_agents = {
            "weather": "weather_agent",
            "rag": "rag_agent",
            "database": "database_agent"
        }

        self.logger.info("Coordinator Agent initialized")

    async def initialize(self) -> None:
        """Initialize coordinator agent resources."""
        self.logger.info("Coordinator Agent ready to orchestrate tasks")

    async def shutdown(self) -> None:
        """Cleanup coordinator agent resources."""
        self.logger.info("Coordinator Agent shutting down")
        self.active_tasks.clear()
        self.pending_responses.clear()

    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming message.

        Args:
            message: Incoming message

        Returns:
            Response message or None if delegating to other agents
        """
        self.logger.info(f"Processing message from {message.sender}: {message.message_id}")

        try:
            action = message.content.get("action")

            if action == "coordinate_query":
                return await self._coordinate_query(message)
            elif action == "agent_response":
                return await self._handle_agent_response(message)
            elif action == "get_status":
                return await self._get_task_status(message)
            elif action == "list_agents":
                return await self._list_agents(message)
            else:
                # Try to route to appropriate agent
                return await self._route_message(message)

        except Exception as e:
            self.logger.error(f"Error processing message: {e}", exc_info=True)
            return self._create_error_response(message, str(e))

    async def _coordinate_query(self, message: Message) -> Optional[Message]:
        """Coordinate a complex query across multiple agents.

        Args:
            message: Message containing query

        Returns:
            Response with coordinated results
        """
        query = message.content.get("query")
        task_id = message.message_id

        if not query:
            return self._create_error_response(message, "No query provided")

        # Create task tracking
        self.active_tasks[task_id] = {
            "query": query,
            "status": "processing",
            "start_time": message.timestamp,
            "requester": message.sender,
            "responses": []
        }

        # Determine which agents to involve based on query content
        agents_needed = self._determine_required_agents(query)

        self.logger.info(f"Task {task_id} requires agents: {agents_needed}")

        # For now, return acknowledgment and process asynchronously
        # In a full implementation, this would delegate to agents and wait for responses

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "accepted",
                "data": {
                    "task_id": task_id,
                    "agents_involved": agents_needed,
                    "note": "Multi-agent coordination implementation in progress"
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    async def _route_message(self, message: Message) -> Optional[Message]:
        """Route message to appropriate agent.

        Args:
            message: Message to route

        Returns:
            Response after routing
        """
        # Determine target agent based on message content
        target_agent = self._determine_target_agent(message)

        if not target_agent:
            return self._create_error_response(
                message,
                "Unable to determine appropriate agent for request"
            )

        self.logger.info(f"Routing message to {target_agent}")

        # Forward message to target agent
        await self.send_message(
            receiver=target_agent,
            content=message.content,
            correlation_id=message.message_id
        )

        # Return acknowledgment
        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "routed",
                "data": {
                    "target_agent": target_agent,
                    "correlation_id": message.message_id
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    async def _handle_agent_response(self, message: Message) -> Optional[Message]:
        """Handle response from delegated agent.

        Args:
            message: Response message from agent

        Returns:
            Aggregated response or None if waiting for more responses
        """
        correlation_id = message.correlation_id

        if not correlation_id or correlation_id not in self.active_tasks:
            self.logger.warning(f"Received response for unknown task: {correlation_id}")
            return None

        # Add response to task
        task = self.active_tasks[correlation_id]
        task["responses"].append(message)

        # Check if all expected responses received
        # This is simplified - in practice, track expected response count
        if len(task["responses"]) >= 1:  # Placeholder logic
            # Aggregate responses and send to requester
            aggregated = self._aggregate_responses(task["responses"])

            task["status"] = "completed"

            return Message(
                sender=self.name,
                receiver=task["requester"],
                content={
                    "status": "success",
                    "data": aggregated
                },
                message_id=self._generate_message_id(),
                correlation_id=correlation_id
            )

        return None

    async def _get_task_status(self, message: Message) -> Message:
        """Get status of a task.

        Args:
            message: Message requesting task status

        Returns:
            Response with task status
        """
        task_id = message.content.get("task_id")

        if not task_id or task_id not in self.active_tasks:
            return self._create_error_response(message, "Task not found")

        task = self.active_tasks[task_id]

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": {
                    "task_id": task_id,
                    "status": task["status"],
                    "query": task["query"],
                    "responses_received": len(task["responses"])
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    async def _list_agents(self, message: Message) -> Message:
        """List available agents.

        Args:
            message: Message requesting agent list

        Returns:
            Response with available agents
        """
        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": {
                    "agents": self.available_agents
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    def _determine_required_agents(self, query: str) -> List[str]:
        """Determine which agents are needed for a query.

        Args:
            query: User query

        Returns:
            List of required agent names
        """
        query_lower = query.lower()
        agents = []

        # Simple keyword-based routing (would use LLM in production)
        if any(kw in query_lower for kw in ["weather", "metar", "taf", "wind", "visibility"]):
            agents.append("weather_agent")

        if any(kw in query_lower for kw in ["manual", "procedure", "document", "fcom", "aip"]):
            agents.append("rag_agent")

        if any(kw in query_lower for kw in ["history", "past", "previous", "data", "store"]):
            agents.append("database_agent")

        # Default to all agents if uncertain
        if not agents:
            agents = list(self.available_agents.values())

        return agents

    def _determine_target_agent(self, message: Message) -> Optional[str]:
        """Determine target agent for a message.

        Args:
            message: Message to route

        Returns:
            Target agent name or None
        """
        action = message.content.get("action", "")

        # Map actions to agents
        if action in ["parse_metar", "parse_taf", "get_conditions"]:
            return "weather_agent"
        elif action in ["search", "index_documents", "query"]:
            return "rag_agent"
        elif action in ["store", "retrieve", "delete"]:
            return "database_agent"

        return None

    def _aggregate_responses(self, responses: List[Message]) -> Dict[str, Any]:
        """Aggregate responses from multiple agents.

        Args:
            responses: List of agent responses

        Returns:
            Aggregated response data
        """
        aggregated = {
            "sources": [],
            "results": []
        }

        for response in responses:
            aggregated["sources"].append(response.sender)
            if "data" in response.content:
                aggregated["results"].append(response.content["data"])

        return aggregated

    def _create_error_response(self, original_message: Message, error: str) -> Message:
        """Create error response message.

        Args:
            original_message: Original message that caused error
            error: Error description

        Returns:
            Error response message
        """
        return Message(
            sender=self.name,
            receiver=original_message.sender,
            content={
                "status": "error",
                "error": error
            },
            message_id=self._generate_message_id(),
            correlation_id=original_message.message_id
        )
