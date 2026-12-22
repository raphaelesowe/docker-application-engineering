"""Load the demo catalogue after Alembic migrations."""
import uuid

from sqlalchemy import text

from app.db.database import SessionLocal
from app.models import Product


def init_db():
    with SessionLocal() as db, db.begin():
        # Serialise concurrent startup checks within this PostgreSQL database.
        db.execute(text("SELECT pg_advisory_xact_lock(802021)"))
        if db.query(Product).first() is not None:
            print("Existing catalogue preserved.")
            return
        products = [
            Product(
                id=str(uuid.uuid4()),
                name="Laptop Premium",
                description="Laptop de alta performance para trabalho e gaming",
                price=3999.99,
                original_price=4999.99,
                stock=10,
                category="Eletrônicos",
                sku="LAPTOP-001",
                is_featured=True,
                rating=4.5,
                review_count=15,
                image_url="https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=600&h=400&fit=crop",
            ),
            Product(
                id=str(uuid.uuid4()),
                name="Smartphone 5G",
                description="Smartphone último modelo com câmera 5G",
                price=1999.99,
                original_price=2499.99,
                stock=20,
                category="Eletrônicos",
                sku="PHONE-001",
                is_featured=True,
                rating=4.8,
                review_count=42,
                image_url="https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=600&h=400&fit=crop",
            ),
            Product(
                id=str(uuid.uuid4()),
                name="Fone de Ouvido Sem Fio",
                description="Fone premium com cancelamento de ruído",
                price=599.99,
                original_price=799.99,
                stock=30,
                category="Acessórios",
                sku="HEADPHONE-001",
                rating=4.3,
                review_count=28,
                image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&h=400&fit=crop",
            ),
            Product(
                id=str(uuid.uuid4()),
                name="Smart Watch",
                description="Relógio inteligente com monitoramento de saúde",
                price=799.99,
                stock=15,
                category="Eletrônicos",
                sku="WATCH-001",
                is_featured=True,
                rating=4.6,
                review_count=34,
                image_url="https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600&h=400&fit=crop",
            ),
            Product(
                id=str(uuid.uuid4()),
                name="Webcam Full HD",
                description="Webcam 1080p para streaming e videoconferência",
                price=299.99,
                stock=25,
                category="Acessórios",
                sku="WEBCAM-001",
                rating=4.2,
                review_count=18,
                image_url="https://images.unsplash.com/photo-1587826080692-f439cd0b70da?w=600&h=400&fit=crop",
            ),
            Product(
                id=str(uuid.uuid4()),
                name="Teclado Mecânico",
                description="Teclado RGB com switches mecânicos",
                price=499.99,
                stock=20,
                category="Acessórios",
                sku="KEYBOARD-001",
                rating=4.7,
                review_count=45,
                image_url="https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=600&h=400&fit=crop",
            ),
        ]
        db.add_all(products)
    print("Loaded six demonstration products.")


if __name__ == "__main__":
    init_db()
