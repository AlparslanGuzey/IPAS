"""Weather Agent for parsing METAR/TAF aviation weather reports."""

from typing import Optional, Dict, Any
from datetime import datetime
import logging

from metar import Metar
from src.core.agent_base import BaseAgent, AgentConfig, Message


class WeatherAgent(BaseAgent):
    """Agent specialized in parsing and interpreting aviation weather data.

    Capabilities:
    - Parse METAR (Meteorological Aerodrome Report) data
    - Parse TAF (Terminal Aerodrome Forecast) data
    - Answer weather-related queries
    - Provide flight condition assessments (VFR/IFR/MVFR/LIFR)
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Weather Agent.

        Args:
            config: Agent configuration (uses defaults if not provided)
        """
        if config is None:
            config = AgentConfig(
                name="weather_agent",
                agent_type="weather",
                log_level="INFO"
            )

        super().__init__(config)

        # Weather data cache
        self.weather_cache: Dict[str, Any] = {}
        self.logger.info("Weather Agent initialized")

    async def initialize(self) -> None:
        """Initialize weather agent resources."""
        self.logger.info("Weather Agent ready to process weather data")
        # TODO: Load historical weather data, connect to weather APIs, etc.

    async def shutdown(self) -> None:
        """Cleanup weather agent resources."""
        self.logger.info("Weather Agent shutting down")
        self.weather_cache.clear()

    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming weather-related message.

        Args:
            message: Incoming message

        Returns:
            Response message with weather analysis
        """
        self.logger.info(f"Processing message from {message.sender}: {message.message_id}")

        try:
            action = message.content.get("action")

            if action == "parse_metar":
                return await self._parse_metar(message)
            elif action == "parse_taf":
                return await self._parse_taf(message)
            elif action == "get_conditions":
                return await self._get_flight_conditions(message)
            elif action == "query":
                return await self._answer_weather_query(message)
            else:
                return self._create_error_response(
                    message,
                    f"Unknown action: {action}"
                )

        except Exception as e:
            self.logger.error(f"Error processing message: {e}", exc_info=True)
            return self._create_error_response(message, str(e))

    async def _parse_metar(self, message: Message) -> Message:
        """Parse METAR weather report.

        Args:
            message: Message containing METAR data

        Returns:
            Response with parsed METAR data
        """
        metar_text = message.content.get("metar")

        if not metar_text:
            return self._create_error_response(message, "No METAR data provided")

        try:
            # Parse METAR using metar library
            obs = Metar.Metar(metar_text)

            # Extract key weather information
            weather_data = {
                "station": obs.station_id,
                "time": obs.time.isoformat() if obs.time else None,
                "temperature": {
                    "value": obs.temp.value() if obs.temp else None,
                    "unit": "celsius"
                },
                "dewpoint": {
                    "value": obs.dewpt.value() if obs.dewpt else None,
                    "unit": "celsius"
                },
                "wind": {
                    "direction": obs.wind_dir.value() if obs.wind_dir else None,
                    "speed": obs.wind_speed.value() if obs.wind_speed else None,
                    "gust": obs.wind_gust.value() if obs.wind_gust else None,
                    "unit": "knots"
                },
                "visibility": {
                    "value": obs.vis.value() if obs.vis else None,
                    "unit": "meters"
                },
                "pressure": {
                    "value": obs.press.value() if obs.press else None,
                    "unit": "mb"
                },
                "sky_conditions": [
                    {
                        "cover": sky[0],
                        "altitude": sky[1].value() if sky[1] else None,
                        "unit": "feet"
                    }
                    for sky in obs.sky
                ] if obs.sky else [],
                "weather": obs.weather if obs.weather else [],
                "raw_metar": metar_text
            }

            # Cache the weather data
            self.weather_cache[obs.station_id] = weather_data

            return Message(
                sender=self.name,
                receiver=message.sender,
                content={
                    "status": "success",
                    "data": weather_data
                },
                message_id=self._generate_message_id(),
                correlation_id=message.message_id
            )

        except Exception as e:
            self.logger.error(f"Error parsing METAR: {e}", exc_info=True)
            return self._create_error_response(message, f"METAR parsing error: {e}")

    async def _parse_taf(self, message: Message) -> Message:
        """Parse TAF forecast.

        Args:
            message: Message containing TAF data

        Returns:
            Response with parsed TAF data
        """
        taf_text = message.content.get("taf")

        if not taf_text:
            return self._create_error_response(message, "No TAF data provided")

        # TODO: Implement TAF parsing
        # TAF parsing is more complex than METAR and may require additional libraries
        # or custom parsing logic

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": {
                    "raw_taf": taf_text,
                    "note": "TAF parsing implementation in progress"
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    async def _get_flight_conditions(self, message: Message) -> Message:
        """Determine flight conditions (VFR/IFR/MVFR/LIFR).

        Args:
            message: Message requesting flight conditions

        Returns:
            Response with flight condition assessment
        """
        station_id = message.content.get("station_id")

        if not station_id or station_id not in self.weather_cache:
            return self._create_error_response(
                message,
                "Station not found or no weather data available"
            )

        weather_data = self.weather_cache[station_id]
        visibility = weather_data.get("visibility", {}).get("value", float('inf'))
        ceiling = self._get_ceiling(weather_data.get("sky_conditions", []))

        # Determine flight category based on visibility and ceiling
        # VFR: Ceiling > 3000 ft and visibility > 5 SM
        # MVFR: Ceiling 1000-3000 ft or visibility 3-5 SM
        # IFR: Ceiling 500-1000 ft or visibility 1-3 SM
        # LIFR: Ceiling < 500 ft or visibility < 1 SM

        visibility_sm = visibility * 0.000621371 if visibility else float('inf')  # meters to miles

        if ceiling >= 3000 and visibility_sm > 5:
            category = "VFR"
        elif ceiling >= 1000 and visibility_sm >= 3:
            category = "MVFR"
        elif ceiling >= 500 and visibility_sm >= 1:
            category = "IFR"
        else:
            category = "LIFR"

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": {
                    "station": station_id,
                    "flight_category": category,
                    "ceiling_ft": ceiling,
                    "visibility_sm": visibility_sm
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    async def _answer_weather_query(self, message: Message) -> Message:
        """Answer natural language weather query.

        Args:
            message: Message with weather query

        Returns:
            Response with query answer
        """
        query = message.content.get("query")

        # TODO: Implement LLM-based query answering using weather data
        # This would use the parsed weather data and an LLM to answer
        # natural language questions about weather conditions

        return Message(
            sender=self.name,
            receiver=message.sender,
            content={
                "status": "success",
                "data": {
                    "query": query,
                    "answer": "Weather query processing implementation in progress"
                }
            },
            message_id=self._generate_message_id(),
            correlation_id=message.message_id
        )

    def _get_ceiling(self, sky_conditions: list) -> float:
        """Get ceiling from sky conditions.

        Args:
            sky_conditions: List of sky condition dictionaries

        Returns:
            Ceiling in feet (or infinity if no ceiling)
        """
        for condition in sky_conditions:
            cover = condition.get("cover", "")
            if cover in ["BKN", "OVC", "VV"]:  # Broken, Overcast, or Vertical Visibility
                return condition.get("altitude", float('inf'))

        return float('inf')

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
