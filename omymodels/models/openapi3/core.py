
import json
from typing import Any, Dict, List, Optional

from table_meta.model import TableMeta

from omymodels.types import (
    boolean_types,
    datetime_types,
    float_types,
    integer_types,
    big_integer_types,
    json_types,
    string_types,
    text_types,
    uuid_types,
    binary_types,
    numeric_types,
)


TYPE_MAPPING = {
    "string": {"type": "string"},
    "str": {"type": "string"},
    "int": {"type": "integer"},
    "integer": {"type": "integer"},
    "bigint": {"type": "integer", "format": "int64"},
    "smallint": {"type": "integer", "format": "int32"},
    "float": {"type": "number", "format": "float"},
    "double": {"type": "number", "format": "double"},
    "decimal": {"type": "number"},
    "numeric": {"type": "number"},
    "bool": {"type": "boolean"},
    "boolean": {"type": "boolean"},
    "date": {"type": "string", "format": "date"},
    "time": {"type": "string", "format": "time"},
    "datetime": {"type": "string", "format": "date-time"},
    "timestamp": {"type": "string", "format": "date-time"},
    "uuid": {"type": "string", "format": "uuid"},
    "json": {"type": "object"},
    "jsonb": {"type": "object"},
    "bytea": {"type": "string", "format": "byte"},
    "binary": {"type": "string", "format": "binary"},
    "blob": {"type": "string", "format": "binary"},
}


def _add_types_to_mapping(mapping, type_group, oas_type):
    pass


def build_type_mapping() -> Dict[str, Dict[str, str]]:
    pass


class ModelGenerator:

    def __init__(self):
        self.custom_types: Dict[str, Any] = {}
        self.enum_imports: Dict[str, str] = {}
        self.type_mapping = build_type_mapping()
        self.schemas: Dict[str, Dict] = {}
        self.prefix: str = ""

    def _normalize_type(self, type_str: str) -> str:
        """Normalize SQL type for lookup."""
        return type_str.lower().split("(")[0].split("[")[0].strip()

    def _get_oas_type(self, column) -> Dict[str, Any]:
        """Get OpenAPI type for a column."""
        sql_type = self._normalize_type(column.type)

        if sql_type in self.custom_types:
            return {"$ref": f"#/components/schemas/{sql_type}"}

        oas_type = self.type_mapping.get(sql_type, {"type": "string"})

        if "[" in column.type:
            return {
                "type": "array",
                "items": dict(oas_type)
            }

        if oas_type.get("type") == "string" and column.size:
            result = dict(oas_type)
            if isinstance(column.size, int):
                result["maxLength"] = column.size
            return result

        return dict(oas_type)

    def _to_pascal_case(self, name: str) -> str:
        """Convert table name to PascalCase for schema name."""
        name = name.replace('"', '').replace("'", "")
        if "." in name:
            name = name.split(".")[-1]

        words = name.replace("-", "_").split("_")
        return "".join(word.capitalize() for word in words)

    def _parse_default_value(self, prop: Dict, default_str: str) -> None:
        """Parse and set default value based on property type."""
        if default_str.upper() == "NULL":
            return

        prop_type = prop.get("type")
        if prop_type == "integer":
            try:
                prop["default"] = int(default_str)
            except ValueError:
                pass
        elif prop_type == "number":
            try:
                prop["default"] = float(default_str)
            except ValueError:
                pass
        elif prop_type == "boolean":
            prop["default"] = default_str.lower() in ("true", "1")

    def generate_model(
        self,
        table: TableMeta,
        singular: bool = True,
        exceptions: Optional[List[str]] = None,
        **kwargs,
    ) -> str:
        """Generate OpenAPI 3 schema for a table."""
        schema_name = self._to_pascal_case(table.name)

        properties = {}
        required = []

        for column in table.columns:
            prop = self._get_oas_type(column)

            if hasattr(column, "comment") and column.comment:
                prop["description"] = column.comment

            if column.default is not None:
                self._parse_default_value(prop, str(column.default))

            properties[column.name] = prop

            if not column.nullable and column.default is None:
                required.append(column.name)

        schema = {
            "type": "object",
            "properties": properties,
        }

        if required:
            schema["required"] = required

        self.schemas[schema_name] = schema

        return ""

    def create_header(self, tables: List[TableMeta], **kwargs) -> str:
        """Generate complete OpenAPI 3 components/schemas section."""
        for table in tables:
            self.generate_model(table, **kwargs)

        enum_schemas = {}
        for enum_name, enum_def in self.custom_types.items():
            if hasattr(enum_def, "values"):
                enum_schemas[enum_name] = {
                    "type": "string",
                    "enum": list(enum_def.values)
                }

        all_schemas = {**enum_schemas, **self.schemas}

        output = {
            "components": {
                "schemas": all_schemas
            }
        }

        return json.dumps(output, indent=2)


def parse_openapi3_schema(schema_content: str) -> List[Dict]:
    pass


def _oas_to_python_type(prop_def: Dict) -> str:
    """Convert OpenAPI type definition to Python type string."""
    oas_type = prop_def.get("type", "string")
    oas_format = prop_def.get("format")

    if "$ref" in prop_def:
        ref = prop_def["$ref"]
        return ref.split("/")[-1]

    if oas_type == "array":
        items = prop_def.get("items", {})
        item_type = _oas_to_python_type(items)
        return f"List[{item_type}]"

    type_map = {
        ("string", None): "str",
        ("string", "date"): "datetime.date",
        ("string", "date-time"): "datetime.datetime",
        ("string", "time"): "datetime.time",
        ("string", "uuid"): "uuid.UUID",
        ("string", "byte"): "bytes",
        ("string", "binary"): "bytes",
        ("integer", None): "int",
        ("integer", "int32"): "int",
        ("integer", "int64"): "int",
        ("number", None): "float",
        ("number", "float"): "float",
        ("number", "double"): "float",
        ("boolean", None): "bool",
        ("object", None): "dict",
    }

    return type_map.get((oas_type, oas_format), "str")
