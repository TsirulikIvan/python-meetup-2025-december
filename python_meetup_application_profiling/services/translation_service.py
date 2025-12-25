import typing

import dataclasses
from pydantic import BaseModel

from python_meetup_application_profiling.external.pyroscope import trace


class NotificationPreferences(BaseModel):
    email: bool
    sms: bool
    push: bool


class UserPreferences(BaseModel):
    theme: str
    newsletter: bool
    languages: list[str]
    notifications: NotificationPreferences


class UserLocation(BaseModel):
    country: str
    city: str
    timezone: str


class UserProfile(BaseModel):
    user_id: str
    full_name: str
    email: str
    age: int
    roles: list[str]
    preferences: UserPreferences
    location: UserLocation


class SessionInfo(BaseModel):
    session_id: str
    ip_address: str
    user_agent: str
    started_at: str


class CartItem(BaseModel):
    sku: str
    title: str
    price: float
    quantity: int
    tags: list[str]


class ShippingAddress(BaseModel):
    line1: str
    line2: str | None
    city: str
    postal_code: str
    country: str


class PaymentMethod(BaseModel):
    provider: str
    last4: str
    currency: str
    amount: float


class AuditEvent(BaseModel):
    event: str
    timestamp: str
    source: str


class ResourceLimits(BaseModel):
    max_items: int
    max_total: float
    warnings: list[str]


class TranslationPayload(BaseModel):
    user: UserProfile
    session: SessionInfo
    cart: list[CartItem]
    shipping: ShippingAddress
    payments: list[PaymentMethod]
    audit: list[AuditEvent]
    limits: ResourceLimits
    metadata: dict[str, str]


@dataclasses.dataclass(slots=True, frozen=True, kw_only=True)
class TranslationService:
    @trace("service.translation.translate")
    async def translate(self, payload: TranslationPayload) -> dict[str, typing.Any]:
        return payload.model_dump(mode="json")

    @trace("service.translation.sample_payload")
    async def sample_payload(self) -> dict[str, typing.Any]:
        return {
            "user": {
                "user_id": "u-1024",
                "full_name": "Ada Lovelace",
                "email": "ada@example.com",
                "age": 28,
                "roles": ["member", "speaker"],
                "preferences": {
                    "theme": "ocean",
                    "newsletter": True,
                    "languages": ["en", "ru"],
                    "notifications": {
                        "email": True,
                        "sms": False,
                        "push": True,
                    },
                },
                "location": {
                    "country": "UK",
                    "city": "London",
                    "timezone": "Europe/London",
                },
            },
            "session": {
                "session_id": "s-7781",
                "ip_address": "203.0.113.10",
                "user_agent": "Mozilla/5.0",
                "started_at": "2024-10-05T10:12:45Z",
            },
            "cart": [
                {
                    "sku": "book-async-01",
                    "title": "Async Patterns",
                    "price": 39.5,
                    "quantity": 1,
                    "tags": ["books", "python"],
                },
                {
                    "sku": "workshop-99",
                    "title": "Profiling Workshop",
                    "price": 120.0,
                    "quantity": 2,
                    "tags": ["ticket", "workshop"],
                },
            ],
            "shipping": {
                "line1": "221B Baker Street",
                "line2": None,
                "city": "London",
                "postal_code": "NW1",
                "country": "UK",
            },
            "payments": [
                {
                    "provider": "visa",
                    "last4": "4242",
                    "currency": "GBP",
                    "amount": 279.5,
                }
            ],
            "audit": [
                {
                    "event": "cart.created",
                    "timestamp": "2024-10-05T10:13:10Z",
                    "source": "web",
                },
                {
                    "event": "cart.updated",
                    "timestamp": "2024-10-05T10:15:22Z",
                    "source": "web",
                },
            ],
            "limits": {
                "max_items": 20,
                "max_total": 1000.0,
                "warnings": ["bulk-discount-available"],
            },
            "metadata": {
                "request_id": "req-55a1",
                "campaign": "py-meetup-2024",
                "experiment": "profiler-demo",
            },
        }
