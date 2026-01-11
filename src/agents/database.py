"""Database Agent for persistent storage and data management."""

from typing import Optional, Dict, Any, List
import logging
from datetime import datetime

from src.core.agent_base import BaseAgent, AgentConfig, Message


class DatabaseAgent(BaseAgent):
    """Agent specialized in data persistence and retrieval.

    Capabilities:
    - Store and retrieve flight data
    - Manage weather history
    - Track agent interactions
    - Query historical data
    - Provide analytics
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Database Agent.

        Args:
            config: Agent configuration (uses defaults if not provided)
        """
        if config is None:
            config = AgentConfig(
                name="database_agent",
                agent_type="database",
                log_level="INFO"
            )

        super().__init__(config)

        # Database connection
        self.db_connection = None
        self.session = None

        # In-memory cache (for development)
        self.data_cache: Dict[str, List[Dict[str, Any]]] = {
            "weather": [],
            "flights": [],
            "queries": [],
            "interactions": []
        }

        self.logger.info("Database Agent initialized")

    async def initialize(self) -> None:
        """Initialize database agent resources."""
        self.logger.info("Initializing Database Agent...")

        # TODO: Initialize database connection (SQLAlchemy)
        # TODO: Create tables if they don't exist
        # TODO: Setup connection pooling

        self.logger.info("Database Agent ready to process requests")

    async def shutdown(self) -> None:
        """Cleanup database agent resources."""
        self.logger.info("Database Agent shutting down")

        # TODO: Close database connections
        # TODO: Flush any pending writes

        if self.session:
            # Close database session
            pass

    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming database message.

        Args:
            message: Incoming message

        Returns:
            Response message with database operation result
        """
        self.logger.info(f"Processing message from {message.sender}: {message.message_id}")

        try:
            action = message.content.get("action")

            if action == "store":
                return await self._store_data(message)
            elif action == "retrieve":
                return await self._retrieve_data(message)
            elif action == "query":
                return await self._query_data(message)
            elif action == "delete":
                return await self._delete_data(message)
            elif action == "get_stats":
                return await self._get_stats(message)
            else:
                return self._create_error_response(
                    message,
                    f"Unknown action: {action}"
                )

        except Exception as e:
            self.logger.error(f"Error processing message: {e}", exc_info=True)
            return self._create_error_response(message, str(e))

    async def _store_data(self, message: Message) -> Message:
        """Store data in database.

        Args:
            message: Message containing data to store

        Returns:
            Response with storage status
        """
        data_type = message.content.get("data_type")
        data = message.content.get("data")

        if not data_type or not data:
            return self._create_error_response(
                message,
                "data_type and data are required"
            )

        # Add metadata
        record = {
            "timestamp": datetime.now().isoformat(),
            "source": message.sender,
            "data": data
        }

        # Store in cache (in-memory for now)
        if data_type in self.data_cache:
            self.data_cache[data_type].append(record)
        else:
            self.data_cache[data_type] = [record]

        # TODO: Store in actual database
        # session.add(Record(**record))
        # session.commit()

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": {
                    "stored": True,
                    "data_type": data_type,
                    "record_id": f"rec_{len(self.data_cache[data_type])}"
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    async def _retrieve_data(self, message: Message) -> Message:
        """Retrieve data from database.

        Args:
            message: Message with retrieval parameters

        Returns:
            Response with retrieved data
        """
        data_type = message.content.get("data_type")
        record_id = message.content.get("record_id")
        limit = message.content.get("limit", 10)

        if not data_type:
            return self._create_error_response(message, "data_type is required")

        # Retrieve from cache
        if data_type not in self.data_cache:
            return self._create_error_response(
                message,
                f"No data found for type: {data_type}"
            )

        records = self.data_cache[data_type]

        if record_id:
            # Retrieve specific record
            # This is a simplified implementation
            results = records[:1] if records else []
        else:
            # Retrieve latest N records
            results = records[-limit:]

        # TODO: Retrieve from actual database
        # results = session.query(Record).filter_by(data_type=data_type).limit(limit).all()

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": {
                    "data_type": data_type,
                    "records": results,
                    "count": len(results)
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    async def _query_data(self, message: Message) -> Message:
        """Query data with filters.

        Args:
            message: Message with query parameters

        Returns:
            Response with query results
        """
        data_type = message.content.get("data_type")
        filters = message.content.get("filters", {})
        limit = message.content.get("limit", 100)

        if not data_type:
            return self._create_error_response(message, "data_type is required")

        # TODO: Implement complex queries with filters
        # For now, just return recent records

        records = self.data_cache.get(data_type, [])
        results = records[-limit:]

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": {
                    "data_type": data_type,
                    "filters": filters,
                    "results": results,
                    "count": len(results)
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    async def _delete_data(self, message: Message) -> Message:
        """Delete data from database.

        Args:
            message: Message with deletion parameters

        Returns:
            Response with deletion status
        """
        data_type = message.content.get("data_type")
        record_id = message.content.get("record_id")

        if not data_type:
            return self._create_error_response(message, "data_type is required")

        # TODO: Implement deletion from actual database

        deleted_count = 0
        if data_type in self.data_cache:
            if record_id:
                # Delete specific record (simplified)
                if self.data_cache[data_type]:
                    self.data_cache[data_type].pop(0)
                    deleted_count = 1
            else:
                # Clear all records of type
                deleted_count = len(self.data_cache[data_type])
                self.data_cache[data_type].clear()

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": {
                    "deleted_count": deleted_count
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    async def _get_stats(self, message: Message) -> Message:
        """Get database statistics.

        Args:
            message: Message requesting stats

        Returns:
            Response with database statistics
        """
        stats = {
            "total_records": sum(len(records) for records in self.data_cache.values()),
            "data_types": {
                data_type: len(records)
                for data_type, records in self.data_cache.items()
            },
            "storage_backend": "in_memory"  # Will change to "postgresql" or "sqlite"
        }

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": stats
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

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
