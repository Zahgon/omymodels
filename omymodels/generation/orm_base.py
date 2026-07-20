
from typing import Any, Dict, List, Set

from table_meta.model import Column

from omymodels.generation.base import BaseGenerator
from omymodels.helpers import datetime_now_check
from omymodels.types import datetime_types


class ORMGenerator(BaseGenerator):

    def __init__(self):
        super().__init__()
        self.state: Set[str] = set()
        self.postgresql_dialect_cols: Set[str] = set()
        self.constraint: bool = False
        self.im_index: bool = False
        self.types_mapping: Dict[str, str] = {}
        self.templates: Any = None

    def reset(self) -> None:
        pass

    def prepare_column_default(self, column: Column, column_str: str) -> str:
        """Process default value for ORM column.

        Handles datetime functions (NOW(), CURRENT_TIMESTAMP) and
        string quoting for server_default values.

        Args:
            column: Column metadata with default value
            column_str: Current column definition string

        Returns:
            Updated column string with default value
        """
        if column.default is None:
            return column_str

        default = column.default

        if isinstance(default, str):
            if column.type.upper() in datetime_types:
                if datetime_now_check(default.lower()):
                    default = "func.now()"
                    self.state.add("func")
                elif "'" not in default:
                    default = f"'{default}'"
            else:
                if "'" not in default:
                    default = f"'{default}'"
        else:
            default = f"'{str(default)}'"

        column_str += self.templates.default.format(default=default)
        return column_str

    def build_orm_header(
        self,
        tables: List,
        schema: bool,
        func_import: str,
        dialect_import: str,
        constraint_import: str,
        index_import: str,
    ) -> str:
        pass
