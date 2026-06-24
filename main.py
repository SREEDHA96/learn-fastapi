from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from database import session, engine
import database_models
from sqlalchemy.orm import Session

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3002"],
    allow_methods=["*"]
)

database_models.Base.metadata.create_all(bind=engine)

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def greet():
    return "Hello, Sreedha!"

products = [
    Product(id=1, name="Samsung", description="Samsung A series", price=10.99, quantity=100),
    Product(id=2, name="Apple", description="Apple 16", price=19.99, quantity=200),
    Product(id=3, name="Google Pixel", description="Google Pixel 9", price=5.49, quantity=300)
]

@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):
    db_products =  db.query(database_models.Product).all()
    return db_products


def init_db():
    db = session()
    count = db.query(database_models.Product).count
    if count == 0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
    db.commit()

init_db()    

@app.get("/products/{id}")
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if product:
        return product
    return {"error": "Product not found"}


@app.post("/products")
def add_product(product: Product, db: Session = Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return product

@app.put("/products/{id}")
def update_product(product_id: int, product: Product, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if db_product:
        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.quantity = product.quantity
        db.commit()
        return {"message": "Product updated successfully"}
    else:
       return {"message": "Product not updated successfully"}

@app.delete("/products")
def delete_product(id: int, db: Session = Depends(get_db)):
   db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
   if db_product:
       db.delete(db_product)
       db.commit()
       return {"message": "Product deleted successfully"}
   return {"error": "Product not found"}