"""Tests for IPAS agents."""

import pytest
from datetime import datetime

from src.core.agent_base import BaseAgent, AgentConfig, Message
from src.core.message_bus import MessageBus
from src.agents.weather import WeatherAgent
from src.agents.rag import RAGAgent
from src.agents.database import DatabaseAgent
from src.agents.coordinator import CoordinatorAgent


class TestAgentConfig:
    """Test agent configuration."""

    def test_agent_config_creation(self):
        """Test creating agent config."""
        config = AgentConfig(
            name="test_agent",
            agent_type="test",
            max_retries=5,
            timeout_seconds=60.0
        )

        assert config.name == "test_agent"
        assert config.agent_type == "test"
        assert config.max_retries == 5
        assert config.timeout_seconds == 60.0


class TestMessage:
    """Test message class."""

    def test_message_creation(self):
        """Test creating a message."""
        message = Message(
            sender="agent1",
            receiver="agent2",
            content={"action": "test", "data": "hello"},
            message_id="msg_123"
        )

        assert message.sender == "agent1"
        assert message.receiver == "agent2"
        assert message.content["action"] == "test"
        assert message.message_id == "msg_123"
        assert isinstance(message.timestamp, datetime)


class TestWeatherAgent:
    """Test Weather Agent."""

    @pytest.mark.asyncio
    async def test_weather_agent_init(self):
        """Test weather agent initialization."""
        agent = WeatherAgent()

        assert agent.name == "weather_agent"
        assert agent.agent_type == "weather"

        await agent.initialize()
        await agent.shutdown()

    @pytest.mark.asyncio
    async def test_parse_metar(self):
        """Test METAR parsing."""
        agent = WeatherAgent()
        await agent.initialize()

        # Create test message
        message = Message(
            sender="test",
            receiver="weather_agent",
            content={
                "action": "parse_metar",
                "metar": "KJFK 121853Z 31008KT 10SM FEW250 M04/M17 A3034"
            },
            message_id="test_001"
        )

        response = await agent.process_message(message)

        assert response is not None
        assert response.content["status"] == "success"
        assert "data" in response.content

        await agent.shutdown()


class TestRAGAgent:
    """Test RAG Agent."""

    @pytest.mark.asyncio
    async def test_rag_agent_init(self):
        """Test RAG agent initialization."""
        agent = RAGAgent()

        assert agent.name == "rag_agent"
        assert agent.agent_type == "rag"

        await agent.initialize()
        await agent.shutdown()

    @pytest.mark.asyncio
    async def test_search_documents(self):
        """Test document search."""
        agent = RAGAgent()
        await agent.initialize()

        message = Message(
            sender="test",
            receiver="rag_agent",
            content={
                "action": "search",
                "query": "emergency procedures",
                "top_k": 3
            },
            message_id="test_002"
        )

        response = await agent.process_message(message)

        assert response is not None
        assert response.content["status"] == "success"
        assert "data" in response.content

        await agent.shutdown()


class TestDatabaseAgent:
    """Test Database Agent."""

    @pytest.mark.asyncio
    async def test_database_agent_init(self):
        """Test database agent initialization."""
        agent = DatabaseAgent()

        assert agent.name == "database_agent"
        assert agent.agent_type == "database"

        await agent.initialize()
        await agent.shutdown()

    @pytest.mark.asyncio
    async def test_store_and_retrieve(self):
        """Test storing and retrieving data."""
        agent = DatabaseAgent()
        await agent.initialize()

        # Store data
        store_message = Message(
            sender="test",
            receiver="database_agent",
            content={
                "action": "store",
                "data_type": "test_data",
                "data": {"value": 42}
            },
            message_id="test_003"
        )

        store_response = await agent.process_message(store_message)
        assert store_response.content["status"] == "success"

        # Retrieve data
        retrieve_message = Message(
            sender="test",
            receiver="database_agent",
            content={
                "action": "retrieve",
                "data_type": "test_data",
                "limit": 1
            },
            message_id="test_004"
        )

        retrieve_response = await agent.process_message(retrieve_message)
        assert retrieve_response.content["status"] == "success"
        assert retrieve_response.content["data"]["count"] > 0

        await agent.shutdown()


class TestCoordinatorAgent:
    """Test Coordinator Agent."""

    @pytest.mark.asyncio
    async def test_coordinator_agent_init(self):
        """Test coordinator agent initialization."""
        agent = CoordinatorAgent()

        assert agent.name == "coordinator_agent"
        assert agent.agent_type == "coordinator"

        await agent.initialize()
        await agent.shutdown()

    @pytest.mark.asyncio
    async def test_list_agents(self):
        """Test listing available agents."""
        agent = CoordinatorAgent()
        await agent.initialize()

        message = Message(
            sender="test",
            receiver="coordinator_agent",
            content={"action": "list_agents"},
            message_id="test_005"
        )

        response = await agent.process_message(message)

        assert response is not None
        assert response.content["status"] == "success"
        assert "agents" in response.content["data"]

        await agent.shutdown()


@pytest.mark.integration
class TestMessageBus:
    """Test message bus integration."""

    @pytest.mark.asyncio
    async def test_message_bus_registration(self):
        """Test registering agents with message bus."""
        bus = MessageBus()

        # Create agents
        weather = WeatherAgent()
        rag = RAGAgent()

        # Register
        bus.register_agent(weather)
        bus.register_agent(rag)

        assert "weather_agent" in bus.agents
        assert "rag_agent" in bus.agents

    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_message_bus_communication(self):
        """Test agent communication through message bus."""
        bus = MessageBus()

        # Create and register agents
        weather = WeatherAgent()
        db = DatabaseAgent()

        bus.register_agent(weather)
        bus.register_agent(db)

        # Start bus
        await bus.start()

        # Send message
        message = Message(
            sender="test",
            receiver="weather_agent",
            content={
                "action": "parse_metar",
                "metar": "KJFK 121853Z 31008KT 10SM FEW250 M04/M17 A3034"
            },
            message_id="test_006"
        )

        await bus.publish(message)

        # Give time for processing
        import asyncio
        await asyncio.sleep(0.5)

        # Stop bus
        await bus.stop()

        # Check stats
        stats = bus.get_stats()
        assert stats["messages_sent"] > 0
