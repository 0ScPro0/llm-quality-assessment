from fastapi import FastAPI

from middlewares.cors import add_cors_middleware


def add_middlewares(app: FastAPI):
    """
    Add middlewares

    List of middlewares:
        - CORS
    """
    add_cors_middleware(app)
