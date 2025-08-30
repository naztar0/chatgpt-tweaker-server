from fastapi import FastAPI,  APIRouter
from fastapi.middleware.cors import CORSMiddleware
from app.api import config


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_headers=['*'],
    allow_methods=['GET'],
)

router = APIRouter(prefix='/api')

router.include_router(config.router)

app.include_router(router)
