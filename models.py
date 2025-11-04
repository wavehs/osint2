from pydantic import BaseModel
from typing import List, Optional

# Base class for all entities
class Entity(BaseModel):
    value: str

# Specific Entity Types
class Domain(Entity):
    pass

class Subdomain(Entity):
    pass

class IPAddress(Entity):
    pass

class Email(Entity):
    pass

class Username(Entity):
    pass

class ProfileURL(Entity):
    pass

class Port(BaseModel):
    port: int
    service: Optional[str] = None
    banner: Optional[str] = None

# Data models for transform outputs that are not direct entities
# but contain structured data.

class DNSRecordData(BaseModel):
    record_type: str
    value: str

class TechnologyData(BaseModel):
    name: str
    version: Optional[str] = None
    description: Optional[str] = None

class NmapResult(BaseModel):
    ip_address: str
    ports: List[Port] = []
