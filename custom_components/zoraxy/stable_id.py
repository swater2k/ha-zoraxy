"""Entitäts-IDs ohne den Namen des Bereichs.

Neue Versionen von Home Assistant bilden neue IDs aus Bereich, Gerät und Entität. Home Assistant
übernimmt aber eine ID, die die Integration vorschlägt. Die Integration bildet den Vorschlag erst
beim Hinzufügen, weil vorher der übersetzte Name fehlt. Bestehende Entitäten behalten ihre ID.
"""

from __future__ import annotations

try:
    # Home Assistant 2026.12 ersetzt ``UNDEFINED`` durch ``Undefined``.
    from homeassistant.helpers.typing import Undefined as _UNDEFINED
except ImportError:
    from homeassistant.helpers.typing import UNDEFINED as _UNDEFINED
from homeassistant.util import slugify


class StableEntityIdMixin:
    """Schlägt die ID ``<domain>.<gerät>_<name>`` vor."""

    _id_prefix: str = ""
    _assigned_entity_id: str | None = None

    @property
    def entity_id(self) -> str | None:  # type: ignore[override]
        if self._assigned_entity_id is not None:
            return self._assigned_entity_id
        platform = getattr(self, "platform", None)
        if platform is None:
            return None
        name = self.name  # type: ignore[attr-defined]
        if name is _UNDEFINED or not name:
            return None
        object_id = slugify(f"{self._id_prefix} {name}".strip())
        return f"{platform.domain}.{object_id}" if object_id else None

    @entity_id.setter
    def entity_id(self, value: str | None) -> None:
        self._assigned_entity_id = value
