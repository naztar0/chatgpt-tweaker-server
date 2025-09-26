from fastapi import APIRouter, HTTPException
from app.api.v1 import config


router = APIRouter(prefix='/v1')

router.include_router(config.router, tags=['config'])
