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

# In-memory device profiles storage (device_id -> {pseudonym, avatar, university_id})
device_profiles = {}

# Turkish Universities Data
TURKISH_UNIVERSITIES = [
    {"id": "bogazici", "name": "Boğaziçi Üniversitesi", "name_en": "Bogazici University", "city": "Istanbul"},
    {"id": "metu", "name": "Orta Doğu Teknik Üniversitesi", "name_en": "Middle East Technical University", "city": "Ankara"},
    {"id": "itu", "name": "İstanbul Teknik Üniversitesi", "name_en": "Istanbul Technical University", "city": "Istanbul"},
    {"id": "hacettepe", "name": "Hacettepe Üniversitesi", "name_en": "Hacettepe University", "city": "Ankara"},
    {"id": "ankara", "name": "Ankara Üniversitesi", "name_en": "Ankara University", "city": "Ankara"},
    {"id": "istanbul", "name": "İstanbul Üniversitesi", "name_en": "Istanbul University", "city": "Istanbul"},
    {"id": "ege", "name": "Ege Üniversitesi", "name_en": "Ege University", "city": "Izmir"},
    {"id": "gazi", "name": "Gazi Üniversitesi", "name_en": "Gazi University", "city": "Ankara"},
    {"id": "marmara", "name": "Marmara Üniversitesi", "name_en": "Marmara University", "city": "Istanbul"},
    {"id": "sabanci", "name": "Sabancı Üniversitesi", "name_en": "Sabanci University", "city": "Istanbul"},
    {"id": "koc", "name": "Koç Üniversitesi", "name_en": "Koc University", "city": "Istanbul"},
    {"id": "bilkent", "name": "Bilkent Üniversitesi", "name_en": "Bilkent University", "city": "Ankara"},
    {"id": "yildiz", "name": "Yıldız Teknik Üniversitesi", "name_en": "Yildiz Technical University", "city": "Istanbul"},
    {"id": "dokuz-eylul", "name": "Dokuz Eylül Üniversitesi", "name_en": "Dokuz Eylul University", "city": "Izmir"},
    {"id": "ataturk", "name": "Atatürk Üniversitesi", "name_en": "Ataturk University", "city": "Erzurum"},
]

# Pseudonym components (Turkish-friendly)
ADJECTIVES_TR = [
    "Gizemli", "Sessiz", "Cesur", "Sakin", "Hızlı", "Akıllı", "Şanslı", "Neşeli",
    "Sıcak", "Soğuk", "Parlak", "Karanlık", "Güçlü", "Zarif", "Serbest", "Gizli"
]
ADJECTIVES_EN = [
    "Mystery", "Silent", "Brave", "Calm", "Swift", "Smart", "Lucky", "Happy",
    "Warm", "Cool", "Bright", "Dark", "Strong", "Elegant", "Free", "Secret"
]
NOUNS = [
    "Panda", "Phoenix", "Dragon", "Tiger", "Owl", "Fox", "Wolf", "Eagle",
    "Dolphin", "Lion", "Bear", "Hawk", "Raven", "Falcon", "Lynx", "Jaguar"
]

# Avatar emojis
AVATAR_EMOJIS = [
    "🐼", "🦊", "🐺", "🦁", "🐯", "🐨", "🐻", "🦉", "🦅", "🐧",
    "🦋", "🐝", "🐞", "🦄", "🐉", "🦖", "🌸", "🌺", "🌻", "🌹",
    "⭐", "💫", "✨", "🌙", "☀️", "🌈", "🔥", "💎", "👑", "🎭"
]

# Helper function to convert ObjectId to string
def confession_helper(confession) -> dict:
    return {
        "id": str(confession["_id"]),
        "text": confession["text"],
        "created_at": confession["created_at"],
        "region": confession.get("region", "Unknown"),
        "university_id": confession.get("university_id", ""),
        "pseudonym": confession.get("pseudonym", "Anonymous"),
        "avatar": confession.get("avatar", "🎭"),
        "votes": confession["votes"],
        "reports": confession["reports"],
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

# Helper function to generate pseudonym
def generate_pseudonym(language: str = "en") -> str:
    """Generate a random pseudonym"""
    if language == "tr":
        adj = random.choice(ADJECTIVES_TR)
    else:
        adj = random.choice(ADJECTIVES_EN)
    
    noun = random.choice(NOUNS)
    number = random.randint(1, 999)
    
    return f"{adj} {noun} {number}"

# Helper function to generate avatar
def generate_avatar() -> str:
    """Generate a random avatar emoji"""
    return random.choice(AVATAR_EMOJIS)

# Helper function to get or create device profile
def get_or_create_profile(device_id: str, university_id: str, language: str = "en") -> dict:
    """Get existing profile or create new one"""
    if device_id in device_profiles:
        return device_profiles[device_id]
    
    profile = {
        "pseudonym": generate_pseudonym(language),
        "avatar": generate_avatar(),
        "university_id": university_id,
        "created_at": datetime.utcnow()
    }
    
    device_profiles[device_id] = profile
    return profile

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
class ProfileCreate(BaseModel):
    device_id: str
    university_id: str
    language: str = "en"

class Profile(BaseModel):
    pseudonym: str
    avatar: str
    university_id: str

class ConfessionCreate(BaseModel):
    text: str
    device_id: str
    university_id: Optional[str] = None

class Confession(BaseModel):
    id: str
    text: str
    created_at: datetime
    region: str
    university_id: str
    pseudonym: str
    avatar: str
    votes: Dict[str, int] = {"shocked": 0, "laugh": 0, "heart": 0, "shush": 0, "sad": 0}
    reports: int = 0

class CommentCreate(BaseModel):
    confession_id: str
    text: str
    device_id: str

class Comment(BaseModel):
    id: str
    confession_id: str
    text: str
    pseudonym: str
    avatar: str
    created_at: datetime

class ReactionCreate(BaseModel):
    confession_id: str
    emoji: str  # shocked, laugh, heart, shush, sad
    device_id: str

class ReportCreate(BaseModel):
    confession_id: str
    reason: str
    device_id: str

class University(BaseModel):
    id: str
    name: str
    name_en: str
    city: str

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Confessly API v2.0", "features": ["pseudonyms", "universities", "filtered_feeds"]}

@api_router.get("/universities", response_model=List[University])
async def get_universities():
    """Get list of all universities"""
    return TURKISH_UNIVERSITIES

@api_router.post("/profile", response_model=Profile)
async def create_profile(profile_data: ProfileCreate):
    """Get or create user profile (pseudonym + avatar)"""
    profile = get_or_create_profile(
        profile_data.device_id,
        profile_data.university_id,
        profile_data.language
    )
    return profile

@api_router.get("/profile/{device_id}", response_model=Profile)
async def get_profile(device_id: str):
    """Get existing profile"""
    if device_id not in device_profiles:
        raise HTTPException(status_code=404, detail="Profile not found")
    return device_profiles[device_id]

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
        
        # Get device profile
        profile = device_profiles.get(confession.device_id, {
            "pseudonym": "Anonymous User",
            "avatar": "🎭",
            "university_id": confession.university_id
        })
        
        # Create confession document
        confession_doc = {
            "text": confession.text,
            "created_at": datetime.utcnow(),
            "region": region,
            "university_id": confession.university_id or "",
            "pseudonym": profile["pseudonym"],
            "avatar": profile["avatar"],
            "votes": {"shocked": 0, "laugh": 0, "heart": 0, "shush": 0, "sad": 0},
            "reports": 0,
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
async def get_confessions(
    skip: int = 0,
    limit: int = 20,
    filter: str = "global",  # university, turkey, global
    university_id: Optional[str] = None
):
    """Get confessions with mixed ordering and filtering"""
    try:
        # Build query based on filter
        query = {"reports": {"$lt": 10}}  # Hide heavily reported
        
        if filter == "university" and university_id:
            query["university_id"] = university_id
        elif filter == "turkey":
            # All Turkish universities
            turkey_uni_ids = [uni["id"] for uni in TURKISH_UNIVERSITIES]
            query["university_id"] = {"$in": turkey_uni_ids}
        # else: global (no filter)
        
        # Get all confessions matching filter
        confessions_cursor = db.confessions.find(query)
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

@api_router.get("/confession/{confession_id}/comments", response_model=List[Comment])
async def get_comments(confession_id: str):
    """Get comments for a confession (newest first)"""
    try:
        conf_id = ObjectId(confession_id)
        
        # Get all comments for this confession
        comments_cursor = db.comments.find({"confession_id": conf_id})
        comments = await comments_cursor.to_list(length=None)
        
        # Sort by created_at descending (newest first)
        comments.sort(key=lambda x: x["created_at"], reverse=True)
        
        # Format response
        return [
            {
                "id": str(comment["_id"]),
                "confession_id": confession_id,
                "text": comment["text"],
                "pseudonym": comment["pseudonym"],
                "avatar": comment["avatar"],
                "created_at": comment["created_at"]
            }
            for comment in comments
        ]
        
    except Exception as e:
        logger.error(f"Error getting comments: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/confession/{confession_id}/comment")
async def add_comment(confession_id: str, comment: CommentCreate):
    """Add a comment to a confession"""
    try:
        conf_id = ObjectId(confession_id)
        
        # Verify confession exists
        confession = await db.confessions.find_one({"_id": conf_id})
        if not confession:
            raise HTTPException(status_code=404, detail="Confession not found")
        
        # Get device profile
        profile = device_profiles.get(comment.device_id, {
            "pseudonym": "Anonymous User",
            "avatar": "🎭"
        })
        
        # Create comment document
        comment_doc = {
            "confession_id": conf_id,
            "text": comment.text,
            "pseudonym": profile["pseudonym"],
            "avatar": profile["avatar"],
            "created_at": datetime.utcnow()
        }
        
        result = await db.comments.insert_one(comment_doc)
        comment_doc["_id"] = result.inserted_id
        
        return {
            "id": str(comment_doc["_id"]),
            "confession_id": confession_id,
            "text": comment_doc["text"],
            "pseudonym": comment_doc["pseudonym"],
            "avatar": comment_doc["avatar"],
            "created_at": comment_doc["created_at"]
        }
        
    except Exception as e:
        logger.error(f"Error adding comment: {e}")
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
