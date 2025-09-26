import json
from fastapi import APIRouter, HTTPException
from app.core.services import redis


router = APIRouter(prefix='/config')

@router.get('')
async def get_config():
    value = await redis.get('config:data')
    if not value:
        raise HTTPException(status_code=404)
    data = json.loads(value)

    data['scriptsUrls'] = [x['url'] for x in data['scriptsConfig']]
    del data['scriptsConfig']

    return data
