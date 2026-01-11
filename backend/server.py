from fastapi import FastAPI, APIRouter, Request, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import uuid
from datetime import datetime, timedelta
import httpx
from bson import ObjectId
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# In-memory rate limiting storage (device_id -> list of timestamps)
rate_limit_storage = {}

# Helper function to convert ObjectId to string
def confession_helper(confession) -> dict:
    return {
        "id": str(confession["_id"]),
        "text": confession["text"],
        "created_at": confession["created_at"],
        "region": confession["region"],
        "votes": confession["votes"],
        "reports": confession["reports"],
        "device_id": confession.get("device_id", "")
    }

# Helper function to get region from IP
async def get_region_from_ip(ip: str) -> str:
    """Get region/country from IP address using ipapi.co"""
    try:
        if ip == "127.0.0.1" or ip.startswith("192.168") or ip.startswith("10."):
            return "Unknown"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(f"https://ipapi.co/{ip}/country_name/", timeout=3.0)
            if response.status_code == 200:
                return response.text.strip()
    except Exception as e:
        logger.error(f"Error getting region from IP {ip}: {e}")
    
    return "Unknown"

# Helper function for soft rate limiting
def check_rate_limit(device_id: str) -> dict:
    """Check rate limit and return warning if needed"""
    now = datetime.utcnow()
    hour_ago = now - timedelta(hours=1)
    
    # Clean old entries
    if device_id in rate_limit_storage:
        rate_limit_storage[device_id] = [
            ts for ts in rate_limit_storage[device_id] if ts > hour_ago
        ]
    else:
        rate_limit_storage[device_id] = []
    
    count = len(rate_limit_storage[device_id])
    
    # Soft limit: warn after 3 per hour, stronger warning after 5
    warning = None
    if count >= 5:
        warning = "You're posting quite frequently. Please give others a chance to share! 🙏"
    elif count >= 3:
        warning = "You've been active! Consider taking a break and reading others' confessions 😊"
    
    # Add current timestamp
    rate_limit_storage[device_id].append(now)
    
    return {
        "allowed": True,  # Always allow (soft limit)
        "warning": warning,
        "count": count + 1
    }

# Helper function to calculate trending score
def calculate_trending_score(confession: dict) -> float:
    """Calculate trending score based on recent reactions and recency"""
    created_at = confession["created_at"]
    age_hours = (datetime.utcnow() - created_at).total_seconds() / 3600
    
    # Recency boost (decays over 24 hours)
    recency_boost = max(0, 1 - (age_hours / 24))
    
    # Total reactions
    total_reactions = sum(confession["votes"].values())
    
    # Recent reactions bonus (if created in last 6 hours)
    recent_bonus = 2.0 if age_hours < 6 else 1.0
    
    # Formula: (reactions * recent_bonus * recency_boost)
    score = total_reactions * recent_bonus * recency_boost
    
    return score

# Models
class ConfessionCreate(BaseModel):
    text: str
    device_id: str

class Confession(BaseModel):
    id: str
    text: str
    created_at: datetime
    region: str
    votes: Dict[str, int] = {"shocked": 0, "laugh": 0, "heart": 0, "shush": 0, "sad": 0}
    reports: int = 0
    device_id: str = ""

class ReactionCreate(BaseModel):
    confession_id: str
    emoji: str  # shocked, laugh, heart, shush, sad
    device_id: str

class ReportCreate(BaseModel):
    confession_id: str
    reason: str
    device_id: str

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Confessly API v1.0"}

@api_router.post("/confession")
async def create_confession(confession: ConfessionCreate, request: Request):
    """Create a new confession"""
    try:
        # Get client IP
        client_ip = request.client.host if request.client else "127.0.0.1"
        
        # Check rate limit (soft)
        rate_check = check_rate_limit(confession.device_id)
        
        # Get region from IP
        region = await get_region_from_ip(client_ip)
        
        # Create confession document
        confession_doc = {
            "text": confession.text,
            "created_at": datetime.utcnow(),
            "region": region,
            "votes": {"shocked": 0, "laugh": 0, "heart": 0, "shush": 0, "sad": 0},
            "reports": 0,
            "device_id": confession.device_id
        }
        
        result = await db.confessions.insert_one(confession_doc)
        confession_doc["_id"] = result.inserted_id
        
        response_data = confession_helper(confession_doc)
        response_data["rate_limit"] = rate_check
        
        return response_data
        
    except Exception as e:
        logger.error(f"Error creating confession: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/confessions")
async def get_confessions(skip: int = 0, limit: int = 20):
    """Get confessions with mixed ordering (trending + fresh + random)"""
    try:
        # Get all confessions
        confessions_cursor = db.confessions.find({"reports": {"$lt": 10}})  # Hide heavily reported
        all_confessions = await confessions_cursor.to_list(length=None)
        
        if not all_confessions:
            return []
        
        # Calculate trending scores
        for confession in all_confessions:
            confession["trending_score"] = calculate_trending_score(confession)
        
        # Sort by trending score for top posts
        trending = sorted(all_confessions, key=lambda x: x["trending_score"], reverse=True)
        
        # Get fresh posts (created in last 24 hours)
        day_ago = datetime.utcnow() - timedelta(hours=24)
        fresh = [c for c in all_confessions if c["created_at"] > day_ago]
        fresh = sorted(fresh, key=lambda x: x["created_at"], reverse=True)
        
        # Mixed ordering: 40% trending, 40% fresh, 20% random
        import random
        
        mixed = []
        trending_sample = trending[:max(1, len(trending) // 2)]
        fresh_sample = fresh[:max(1, len(fresh) // 2)]
        random_sample = random.sample(all_confessions, min(5, len(all_confessions)))
        
        # Interleave
        for i in range(max(len(trending_sample), len(fresh_sample), len(random_sample))):
            if i < len(trending_sample):
                mixed.append(trending_sample[i])
            if i < len(fresh_sample) and fresh_sample[i] not in mixed:
                mixed.append(fresh_sample[i])
            if i < len(random_sample) and random_sample[i] not in mixed:
                mixed.append(random_sample[i])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_mixed = []
        for conf in mixed:
            conf_id = str(conf["_id"])
            if conf_id not in seen:
                seen.add(conf_id)
                unique_mixed.append(conf)
        
        # Pagination
        paginated = unique_mixed[skip:skip + limit]
        
        return [confession_helper(c) for c in paginated]
        
    except Exception as e:
        logger.error(f"Error getting confessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/reaction")
async def add_reaction(reaction: ReactionCreate):
    """Add or toggle a reaction to a confession"""
    try:
        confession_id = ObjectId(reaction.confession_id)
        
        # Validate emoji
        valid_emojis = ["shocked", "laugh", "heart", "shush", "sad"]
        if reaction.emoji not in valid_emojis:
            raise HTTPException(status_code=400, detail="Invalid emoji")
        
        # Update vote count
        update_result = await db.confessions.update_one(
            {"_id": confession_id},
            {"$inc": {f"votes.{reaction.emoji}": 1}}
        )
        
        if update_result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Confession not found")
        
        # Get updated confession
        updated = await db.confessions.find_one({"_id": confession_id})
        
        return confession_helper(updated)
        
    except Exception as e:
        logger.error(f"Error adding reaction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/report")
async def report_confession(report: ReportCreate):
    """Report a confession"""
    try:
        confession_id = ObjectId(report.confession_id)
        
        # Increment report count
        update_result = await db.confessions.update_one(
            {"_id": confession_id},
            {"$inc": {"reports": 1}}
        )
        
        if update_result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Confession not found")
        
        # Store report details
        report_doc = {
            "confession_id": confession_id,
            "reason": report.reason,
            "device_id": report.device_id,
            "reported_at": datetime.utcnow()
        }
        
        await db.reports.insert_one(report_doc)
        
        return {"success": True, "message": "Report submitted successfully"}
        
    except Exception as e:
        logger.error(f"Error reporting confession: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
