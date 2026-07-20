
from typing import Dict, Optional, Tuple, Union

from omymodels.types.sql_types import datetime_types, json_types


class TypeConverter:

    def __init__(self, mapping: Dict[str, str], prefix: str = ""):
        """Initialize type converter.

        Args:
            mapping: Dictionary mapping SQL types to target types
            prefix: Prefix to add to types (e.g., "db." for Gino)
        """
        self.mapping = mapping
        self.prefix = prefix
        self._lookup: Dict[str, str] = {}
        self._build_lookup()

    def _build_lookup(self) -> None:
        """Build lowercase lookup table for fast type resolution."""
        self._lookup = {}
        for sql_type, target_type in self.mapping.items():
            self._lookup[sql_type.lower()] = target_type

    def convert(self, sql_type: str) -> str:
        """Convert SQL type to target type.

        Args:
            sql_type: SQL column type (e.g., "VARCHAR(100)", "INTEGER")

        Returns:
            Target framework type
        """
        normalized = sql_type.lower().split("(")[0].split("[")[0].strip()
        return self._lookup.get(normalized, sql_type)

    def with_size(
        self, type_str: str, size: Optional[Union[int, Tuple[int, ...]]]
    ) -> str:
        pass

    def is_datetime(self, sql_type: str) -> bool:
        pass

    def is_json(self, sql_type: str) -> bool:
        pass

    def update(self, mapping: Dict[str, str]) -> None:
        """Update type mapping with additional types.

        Args:
            mapping: Additional type mappings to add
        """
        self.mapping.update(mapping)
        self._build_lookup()

    def get(self, sql_type: str, default: Optional[str] = None) -> Optional[str]:
        """Get target type for SQL type.

        Args:
            sql_type: SQL column type
            default: Default value if type not found

        Returns:
            Target type or default
        """
        normalized = sql_type.lower().split("(")[0].strip()
        return self._lookup.get(normalized, default)
