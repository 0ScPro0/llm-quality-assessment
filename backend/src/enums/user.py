from enum import Enum


class UserRole(str, Enum):
    CLIENT = "client"
    OPERATOR = "operator"
    ADMIN = "admin"
