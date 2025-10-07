import logging
import os

from geopy.exc import GeocoderServiceError, GeocoderTimedOut, GeocoderUnavailable
from geopy.geocoders import Nominatim
from geopy.location import Location
from telegram import User
from timezonefinder import TimezoneFinder

from app import model

logger = logging.getLogger(__name__)
DEFAULT_TZ = "Europe/Kiev"


def get_bot_token() -> str:
    """Get a bot token."""
    token: str | None = os.environ.get("BOT_TOKEN")

    if not token:
        raise ValueError("No BOT_TOKEN provided")  # noqa: TRY003

    return token


def get_user_appeal(user: User) -> str:
    """Get a proper way to address the user."""
    user_appeal = "mate"

    if user.first_name or user.last_name:
        user_appeal = f"{user.first_name or ''} {user.last_name or ''}"
    elif user.username:
        user_appeal = user.username

    return user_appeal


def get_user(user_id: int) -> model.User | None:
    """Get a user from the database by user_id."""
    return model.User.get(user_id)


def get_timezone_by_city(city: str) -> str:
    """Get timezone string for a given city name.

    Args:
        city: Name of the city to look up

    Returns:
        Timezone string (e.g., 'America/New_York') or DEFAULT_TZ if not found
    """
    try:
        geolocator = Nominatim(user_agent="mmw-tg-bot")
        location: Location | None = geolocator.geocode(city, exactly_one=True)  # type: ignore

        if not location:
            logging.warning("No location found for city: %s", city)
            return DEFAULT_TZ

        tz_finder = TimezoneFinder()
        timezone = tz_finder.timezone_at(lng=location.longitude, lat=location.latitude)

        if not timezone:
            logging.warning(
                "No timezone found for coordinates: %s, %s",
                location.latitude,
                location.longitude,
            )
            return DEFAULT_TZ
    except (GeocoderTimedOut, GeocoderServiceError, GeocoderUnavailable):
        logging.exception("Geocoding error for city '%s'", city)
        return DEFAULT_TZ
    else:
        return timezone
