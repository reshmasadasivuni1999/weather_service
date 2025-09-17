# models.py

from sqlalchemy import Column, Integer, String, Float, UniqueConstraint
from db import Base 

class WeatherPoint(Base):
    __tablename__ = "weather_points"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(String, nullable=False)
    temperature_2m = Column(Float, nullable=False)
    relative_humidity_2m = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

   
    __table_args__ = (
        UniqueConstraint('timestamp', 'latitude', 'longitude', name='_time_location_uc'),
    )