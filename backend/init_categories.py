import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path
import uuid
from datetime import datetime, timezone

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def init_categories():
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    # Clear existing categories
    await db.categories.delete_many({})
    print("Categorías existentes eliminadas")
    
    categories_structure = {
        "Decoración & Hogar": {
            "icon": "home",
            "subcategories": ["Interior", "Exterior", "Cocina", "Baño", "Plantas", "Herramientas"]
        },
        "Mujer": {
            "icon": "user",
            "subcategories": ["Ropa", "Calzado", "Bolsos", "Sombreros", "Perfumes", "Accesorios"]
        },
        "Niños": {
            "icon": "baby",
            "subcategories": ["Juguetes", "Ropa", "Calzado", "Abrigo", "Accesorios"]
        },
        "Hombres": {
            "icon": "user",
            "subcategories": ["Ropa", "Calzado", "Perfumes", "Guantes", "Accesorios"]
        },
        "Fiestas": {
            "icon": "party",
            "subcategories": ["Decoración", "Globos", "Vasos", "Bolsas"]
        }
    }
    
    for main_category, data in categories_structure.items():
        # Create main category
        main_cat_id = str(uuid.uuid4())
        main_cat = {
            "id": main_cat_id,
            "name": main_category,
            "description": f"Categoría principal de {main_category}",
            "parent_id": None,
            "icon": data["icon"],
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.categories.insert_one(main_cat)
        print(f"✓ Categoría principal creada: {main_category}")
        
        # Create subcategories
        for subcategory in data["subcategories"]:
            sub_cat = {
                "id": str(uuid.uuid4()),
                "name": subcategory,
                "description": f"{subcategory} de {main_category}",
                "parent_id": main_cat_id,
                "icon": None,
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            await db.categories.insert_one(sub_cat)
            print(f"  ✓ Subcategoría creada: {subcategory}")
    
    print("\n¡Todas las categorías han sido creadas exitosamente!")
    
    # Show summary
    total_main = len(categories_structure)
    total_sub = sum(len(data["subcategories"]) for data in categories_structure.values())
    print(f"\nResumen:")
    print(f"- {total_main} categorías principales")
    print(f"- {total_sub} subcategorías")
    print(f"- Total: {total_main + total_sub} categorías")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(init_categories())
