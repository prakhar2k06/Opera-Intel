from datetime import datetime
from enum import Enum, auto


class PropertyType(Enum):
    STRING = auto()
    INTEGER = auto()
    FLOAT = auto()
    BOOLEAN = auto()
    DATETIME = auto()

    def validate(self, value) -> bool:
        if self == PropertyType.STRING:
            return type(value) is str

        if self == PropertyType.INTEGER:
            return type(value) is int

        if self == PropertyType.FLOAT:
            return type(value) is int or type(value) is float

        if self == PropertyType.BOOLEAN:
            return type(value) is bool

        if self == PropertyType.DATETIME:
            return type(value) is datetime

        return False

    def is_numeric(self) -> bool:
        return self == PropertyType.INTEGER or self == PropertyType.FLOAT

    def can_accept_other(self, other) -> bool:
        if self == PropertyType.STRING:
            return other == PropertyType.STRING

        if self == PropertyType.INTEGER:
            return other == PropertyType.INTEGER

        if self == PropertyType.FLOAT:
            return other == PropertyType.INTEGER or other == PropertyType.FLOAT

        if self == PropertyType.BOOLEAN:
            return other == PropertyType.BOOLEAN

        if self == PropertyType.DATETIME:
            return other == PropertyType.DATETIME

    def supports_delta(self) -> bool:
        return (
            self == PropertyType.INTEGER
            or self == PropertyType.FLOAT
            or self == PropertyType.DATETIME
        )
