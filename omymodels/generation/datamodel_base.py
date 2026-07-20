
from typing import Dict, List, Optional, Set

from table_meta.model import Column

from omymodels.generation.base import BaseGenerator
from omymodels.helpers import datetime_now_check
from omymodels.types import datetime_types


class DataModelGenerator(BaseGenerator):

    def __init__(self):
        super().__init__()
        self.datetime_import: bool = False
        self.uuid_import: bool = False
        self.typing_imports: Set[str] = set()
        self.types_for_import: List[str] = []

    def reset(self) -> None:
        pass

    def get_python_type(self, column: Column, types_mapping: Dict[str, str]) -> str:
        pass

    def format_default_value(self, column: Column, datetime_format: str) -> Optional[str]:
        pass

    def build_header_imports(
        self,
        uuid_template: str,
        datetime_template: str,
        typing_template: str,
    ) -> str:
        pass
