from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
import jwt
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import random
import string

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()
SECRET_KEY = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# ========== EMAIL SERVICE ==========

def send_email(to_email: str, subject: str, html_content: str):
    """Send email using Gmail SMTP"""
    try:
        sender_email = os.environ.get('GMAIL_USER', 'abbaplenitud@gmail.com')
        sender_password = os.environ.get('GMAIL_APP_PASSWORD', '')
        
        if not sender_password:
            logging.warning("Gmail app password not configured. Email not sent.")
            return False
        
        msg = MIMEMultipart('alternative')
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        html_part = MIMEText(html_content, 'html')
        msg.attach(html_part)
        
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        
        return True
    except Exception as e:
        logging.error(f"Error sending email: {str(e)}")
        return False

def generate_coupon_code(prefix="ABBA"):
    """Generate random coupon code"""
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"{prefix}-{random_part}"

# ========== MODELS ==========

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "editor"  # admin or editor

class UserLogin(BaseModel):
    username: str
    password: str

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    role: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: User

class CustomerRegister(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    referral_code: Optional[str] = None

class Customer(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    phone: Optional[str] = None
    welcome_coupon: str
    referral_code: str
    registered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CouponCreate(BaseModel):
    code: str
    discount_percentage: float
    discount_type: str = "percentage"  # percentage or fixed
    max_uses: Optional[int] = None  # None = unlimited
    expiration_date: Optional[datetime] = None
    is_active: bool = True

class Coupon(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    code: str
    discount_percentage: float
    discount_type: str
    max_uses: Optional[int] = None
    current_uses: int = 0
    expiration_date: Optional[datetime] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProductVariant(BaseModel):
    design: Optional[str] = None
    size: Optional[str] = None
    color: Optional[str] = None

class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    image_url: str
    category_id: Optional[str] = None
    variants: List[ProductVariant] = []

class Product(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    price: float
    image_url: str
    category_id: Optional[str] = None
    variants: List[ProductVariant] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    parent_id: Optional[str] = None
    icon: Optional[str] = None

class Category(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    parent_id: Optional[str] = None
    icon: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# ========== AUTH HELPERS ==========

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=7)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    token = credentials.credentials
    payload = decode_token(token)
    user = await db.users.find_one({"id": payload.get("user_id")}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

async def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# ========== ROUTES ==========

@api_router.get("/")
async def root():
    return {"message": "ABBA Plenitud API"}

# Customer registration routes
@api_router.post("/customers/register", response_model=Customer)
async def register_customer(customer_data: CustomerRegister):
    # Check if email already exists
    existing = await db.customers.find_one({"email": customer_data.email}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Generate welcome coupon and referral code
    welcome_coupon = generate_coupon_code("BIENVENIDO")
    referral_code = generate_coupon_code("REF")
    
    customer_obj = Customer(
        name=customer_data.name,
        email=customer_data.email,
        phone=customer_data.phone,
        welcome_coupon=welcome_coupon,
        referral_code=referral_code
    )
    
    doc = customer_obj.model_dump()
    doc["registered_at"] = doc["registered_at"].isoformat()
    await db.customers.insert_one(doc)
    
    # Create welcome coupon (single use, 15% discount)
    welcome_coupon_obj = Coupon(
        code=welcome_coupon,
        discount_percentage=15.0,
        discount_type="percentage",
        max_uses=1
    )
    coupon_doc = welcome_coupon_obj.model_dump()
    coupon_doc["created_at"] = coupon_doc["created_at"].isoformat()
    if coupon_doc.get("expiration_date"):
        coupon_doc["expiration_date"] = coupon_doc["expiration_date"].isoformat()
    await db.coupons.insert_one(coupon_doc)
    
    # Check if used referral code
    bonus_text = ""
    if customer_data.referral_code:
        referrer = await db.customers.find_one({"referral_code": customer_data.referral_code}, {"_id": 0})
        if referrer:
            # Give 10% bonus coupon to referrer
            bonus_coupon = generate_coupon_code("BONUS")
            bonus_coupon_obj = Coupon(
                code=bonus_coupon,
                discount_percentage=10.0,
                discount_type="percentage",
                max_uses=1
            )
            bonus_doc = bonus_coupon_obj.model_dump()
            bonus_doc["created_at"] = bonus_doc["created_at"].isoformat()
            if bonus_doc.get("expiration_date"):
                bonus_doc["expiration_date"] = bonus_doc["expiration_date"].isoformat()
            await db.coupons.insert_one(bonus_doc)
            
            # Send bonus email to referrer
            bonus_html = f"""
            <html>
                <body style="font-family: 'Lato', sans-serif; color: #1A2F1A;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
                        <h1 style="color: #D4AF37; font-family: 'Playfair Display', serif;">¡Felicitaciones!</h1>
                        <p>Has recibido un cupón de bonificación por recomendar ABBA Plenitud.</p>
                        <div style="background: #F9F9F7; padding: 20px; border-radius: 10px; margin: 20px 0;">
                            <h2 style="color: #A8C5A8;">Tu Cupón de Bonificación:</h2>
                            <p style="font-size: 24px; font-weight: bold; color: #D4AF37;">{bonus_coupon}</p>
                            <p>10% de descuento en tu próxima compra</p>
                        </div>
                        <p>¡Gracias por recomendar ABBA Plenitud!</p>
                    </div>
                </body>
            </html>
            """
            send_email(referrer["email"], "¡Cupón de Bonificación ABBA Plenitud!", bonus_html)
            bonus_text = f"<p><strong>¡Además!</strong> Tu código de referido fue utilizado y has ganado un cupón adicional de 10% de descuento.</p>"
    
    # Send welcome email
    html_content = f"""
    <html>
        <body style="font-family: 'Lato', sans-serif; color: #1A2F1A;">
            <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
                <h1 style="color: #D4AF37; font-family: 'Playfair Display', serif;">¡Bienvenido a ABBA Plenitud!</h1>
                <p>Hola {customer_data.name},</p>
                <p>Gracias por registrarte en ABBA Plenitud. Estamos encantados de tenerte con nosotros.</p>
                
                <div style="background: #F9F9F7; padding: 20px; border-radius: 10px; margin: 20px 0;">
                    <h2 style="color: #A8C5A8;">Tu Cupón de Bienvenida:</h2>
                    <p style="font-size: 24px; font-weight: bold; color: #D4AF37;">{welcome_coupon}</p>
                    <p>15% de descuento en tu primera compra</p>
                </div>
                
                <div style="background: #A8C5A8; color: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
                    <h2>Comparte y Gana:</h2>
                    <p>Tu código de referido personal:</p>
                    <p style="font-size: 20px; font-weight: bold;">{referral_code}</p>
                    <p>Compártelo con amigos y recibe 10% de descuento adicional cuando ellos se registren.</p>
                </div>
                
                {bonus_text}
                
                <p style="margin-top: 30px;">Te ayudamos a encontrar lo que estas necesitando</p>
                <p style="color: #A8C5A8;">El equipo de ABBA Plenitud</p>
            </div>
        </body>
    </html>
    """
    
    send_email(customer_data.email, "¡Bienvenido a ABBA Plenitud!", html_content)
    
    return customer_obj

# Coupon routes
@api_router.post("/coupons", response_model=Coupon)
async def create_coupon(coupon_data: CouponCreate, admin: dict = Depends(require_admin)):
    existing = await db.coupons.find_one({"code": coupon_data.code}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Coupon code already exists")
    
    coupon_obj = Coupon(**coupon_data.model_dump())
    doc = coupon_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    if doc.get("expiration_date"):
        doc["expiration_date"] = doc["expiration_date"].isoformat()
    await db.coupons.insert_one(doc)
    return coupon_obj

@api_router.get("/coupons", response_model=List[Coupon])
async def get_coupons(admin: dict = Depends(require_admin)):
    coupons = await db.coupons.find({}, {"_id": 0}).to_list(1000)
    for coupon in coupons:
        if isinstance(coupon.get('created_at'), str):
            coupon['created_at'] = datetime.fromisoformat(coupon['created_at'])
        if coupon.get('expiration_date') and isinstance(coupon.get('expiration_date'), str):
            coupon['expiration_date'] = datetime.fromisoformat(coupon['expiration_date'])
    return coupons

@api_router.get("/coupons/validate/{code}")
async def validate_coupon(code: str):
    coupon = await db.coupons.find_one({"code": code}, {"_id": 0})
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found")
    
    if not coupon["is_active"]:
        raise HTTPException(status_code=400, detail="Coupon is not active")
    
    if coupon.get("max_uses") and coupon.get("current_uses", 0) >= coupon["max_uses"]:
        raise HTTPException(status_code=400, detail="Coupon has reached maximum uses")
    
    if coupon.get("expiration_date"):
        exp_date = datetime.fromisoformat(coupon["expiration_date"]) if isinstance(coupon["expiration_date"], str) else coupon["expiration_date"]
        if exp_date < datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Coupon has expired")
    
    return {
        "valid": True,
        "discount_percentage": coupon["discount_percentage"],
        "discount_type": coupon["discount_type"]
    }

@api_router.get("/customers", response_model=List[Customer])
async def get_customers(admin: dict = Depends(require_admin)):
    customers = await db.customers.find({}, {"_id": 0}).to_list(1000)
    for customer in customers:
        if isinstance(customer.get('registered_at'), str):
            customer['registered_at'] = datetime.fromisoformat(customer['registered_at'])
    return customers

# Auth routes
@api_router.post("/auth/register", response_model=User)
async def register(user_data: UserCreate, admin: dict = Depends(require_admin)):
    existing = await db.users.find_one({"username": user_data.username}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    user_obj = User(
        username=user_data.username,
        role=user_data.role,
        created_by=admin["id"]
    )
    doc = user_obj.model_dump()
    doc["password"] = hash_password(user_data.password)
    doc["created_at"] = doc["created_at"].isoformat()
    
    await db.users.insert_one(doc)
    return user_obj

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user = await db.users.find_one({"username": credentials.username}, {"_id": 0})
    if not user or not verify_password(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"user_id": user["id"], "role": user["role"]})
    user_obj = User(**{k: v for k, v in user.items() if k != "password"})
    return TokenResponse(access_token=token, token_type="bearer", user=user_obj)

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: dict = Depends(get_current_user)):
    return User(**current_user)

# User routes
@api_router.get("/users", response_model=List[User])
async def get_users(admin: dict = Depends(require_admin)):
    users = await db.users.find({}, {"_id": 0, "password": 0}).to_list(1000)
    for user in users:
        if isinstance(user.get('created_at'), str):
            user['created_at'] = datetime.fromisoformat(user['created_at'])
    return users

@api_router.delete("/users/{user_id}")
async def delete_user(user_id: str, admin: dict = Depends(require_admin)):
    if user_id == admin["id"]:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    result = await db.users.delete_one({"id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}

# Category routes
@api_router.post("/categories", response_model=Category)
async def create_category(category_data: CategoryCreate, current_user: dict = Depends(get_current_user)):
    category_obj = Category(**category_data.model_dump())
    doc = category_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    await db.categories.insert_one(doc)
    return category_obj

@api_router.get("/categories", response_model=List[Category])
async def get_categories():
    categories = await db.categories.find({}, {"_id": 0}).to_list(1000)
    for cat in categories:
        if isinstance(cat.get('created_at'), str):
            cat['created_at'] = datetime.fromisoformat(cat['created_at'])
    return categories

@api_router.get("/categories/{category_id}", response_model=Category)
async def get_category(category_id: str):
    category = await db.categories.find_one({"id": category_id}, {"_id": 0})
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    if isinstance(category.get('created_at'), str):
        category['created_at'] = datetime.fromisoformat(category['created_at'])
    return category

@api_router.put("/categories/{category_id}", response_model=Category)
async def update_category(category_id: str, category_data: CategoryCreate, current_user: dict = Depends(get_current_user)):
    existing = await db.categories.find_one({"id": category_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Category not found")
    
    update_data = category_data.model_dump()
    await db.categories.update_one({"id": category_id}, {"$set": update_data})
    
    updated = await db.categories.find_one({"id": category_id}, {"_id": 0})
    if isinstance(updated.get('created_at'), str):
        updated['created_at'] = datetime.fromisoformat(updated['created_at'])
    return Category(**updated)

@api_router.delete("/categories/{category_id}")
async def delete_category(category_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.categories.delete_one({"id": category_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"message": "Category deleted successfully"}

# Product routes
@api_router.post("/products", response_model=Product)
async def create_product(product_data: ProductCreate, current_user: dict = Depends(get_current_user)):
    product_obj = Product(**product_data.model_dump())
    doc = product_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    doc["updated_at"] = doc["updated_at"].isoformat()
    await db.products.insert_one(doc)
    return product_obj

@api_router.get("/products", response_model=List[Product])
async def get_products(category_id: Optional[str] = None, search: Optional[str] = None):
    query = {}
    if category_id:
        query["category_id"] = category_id
    if search:
        query["name"] = {"$regex": search, "$options": "i"}
    
    products = await db.products.find(query, {"_id": 0}).to_list(1000)
    for prod in products:
        if isinstance(prod.get('created_at'), str):
            prod['created_at'] = datetime.fromisoformat(prod['created_at'])
        if isinstance(prod.get('updated_at'), str):
            prod['updated_at'] = datetime.fromisoformat(prod['updated_at'])
    return products

@api_router.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    product = await db.products.find_one({"id": product_id}, {"_id": 0})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if isinstance(product.get('created_at'), str):
        product['created_at'] = datetime.fromisoformat(product['created_at'])
    if isinstance(product.get('updated_at'), str):
        product['updated_at'] = datetime.fromisoformat(product['updated_at'])
    return product

@api_router.put("/products/{product_id}", response_model=Product)
async def update_product(product_id: str, product_data: ProductCreate, current_user: dict = Depends(get_current_user)):
    existing = await db.products.find_one({"id": product_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_data.model_dump()
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.products.update_one({"id": product_id}, {"$set": update_data})
    
    updated = await db.products.find_one({"id": product_id}, {"_id": 0})
    if isinstance(updated.get('created_at'), str):
        updated['created_at'] = datetime.fromisoformat(updated['created_at'])
    if isinstance(updated.get('updated_at'), str):
        updated['updated_at'] = datetime.fromisoformat(updated['updated_at'])
    return Product(**updated)

@api_router.delete("/products/{product_id}")
async def delete_product(product_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.products.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()