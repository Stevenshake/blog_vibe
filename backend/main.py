from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import sqlite3
import os
import shutil
import markdown
from datetime import datetime
import json

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "blog.db")
ARTICLES_DIR = os.path.join(BASE_DIR, "..", "articles")
UPLOAD_DIR = os.path.join(ARTICLES_DIR, "uploads")

os.makedirs(ARTICLES_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Mount static files for serving article images
app.mount("/articles", StaticFiles(directory=ARTICLES_DIR), name="articles")

# Serve frontend static files
from fastapi.responses import FileResponse, HTMLResponse
import re

@app.get("/")
async def serve_frontend():
    return FileResponse(os.path.join(BASE_DIR, "..", "frontend", "dist", "index.html"))

@app.get("/static/{path:path}")
async def serve_static(path: str):
    return FileResponse(os.path.join(BASE_DIR, "..", "frontend", "dist", "static", path))

# Database functions
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Articles table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            slug TEXT UNIQUE NOT NULL,
            content TEXT NOT NULL,
            banner_image TEXT,
            order_index INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Gallery images table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gallery_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER NOT NULL,
            image_path TEXT NOT NULL,
            order_index INTEGER DEFAULT 0,
            FOREIGN KEY (article_id) REFERENCES articles(id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    conn.close()

init_db()

# Pydantic models
class ArticleCreate(BaseModel):
    title: str
    slug: str
    content: str
    banner_image: Optional[str] = None
    order_index: int = 0

class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    content: Optional[str] = None
    banner_image: Optional[str] = None
    order_index: Optional[int] = None

class ArticleResponse(BaseModel):
    id: int
    title: str
    slug: str
    content: str
    banner_image: Optional[str]
    order_index: int
    created_at: str
    updated_at: str
    gallery: List[dict] = []

# Helper functions
def generate_slug(title: str) -> str:
    slug = title.lower().strip()
    slug = ''.join(c if c.isalnum() or c == ' ' else '' for c in slug)
    slug = '-'.join(slug.split())
    return slug

def article_to_dict(row, gallery=None) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "slug": row["slug"],
        "content": row["content"],
        "banner_image": row["banner_image"],
        "order_index": row["order_index"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "gallery": gallery or []
    }

# API Endpoints

@app.get("/api/articles")
def get_articles():
    """Get all articles for the main page"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM articles ORDER BY order_index ASC")
    rows = cursor.fetchall()
    
    articles = []
    for row in rows:
        article = article_to_dict(row)
        # Get gallery for each article
        cursor.execute("SELECT id, image_path, order_index FROM gallery_images WHERE article_id = ? ORDER BY order_index ASC", (row["id"],))
        gallery_rows = cursor.fetchall()
        article["gallery"] = [{"id": g["id"], "image_path": g["image_path"], "order_index": g["order_index"]} for g in gallery_rows]
        articles.append(article)
    
    conn.close()
    return {"articles": articles}

@app.get("/api/articles/{slug}")
def get_article(slug: str):
    """Get a single article by slug"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM articles WHERE slug = ?", (slug,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Article not found")
    
    article = article_to_dict(row)
    
    # Get gallery
    cursor.execute("SELECT id, image_path, order_index FROM gallery_images WHERE article_id = ? ORDER BY order_index ASC", (row["id"],))
    gallery_rows = cursor.fetchall()
    article["gallery"] = [{"id": g["id"], "image_path": g["image_path"], "order_index": g["order_index"]} for g in gallery_rows]
    
    conn.close()
    return {"article": article}

@app.post("/api/admin/articles")
def create_article(
    title: str = Form(...),
    slug: str = Form(None),
    content: str = Form(...),
    banner_image: UploadFile = File(None),
    order_index: int = Form(0)
):
    """Create a new article"""
    if not slug:
        slug = generate_slug(title)
    
    # Create article directory
    article_dir = os.path.join(ARTICLES_DIR, slug)
    os.makedirs(article_dir, exist_ok=True)
    
    banner_path = None
    if banner_image and banner_image.filename:
        banner_filename = f"banner_{banner_image.filename}"
        banner_path = os.path.join(slug, banner_filename)
        full_path = os.path.join(ARTICLES_DIR, banner_path)
        with open(full_path, "wb") as buffer:
            shutil.copyfileobj(banner_image.file, buffer)
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO articles (title, slug, content, banner_image, order_index)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, slug, content, banner_path, order_index))
        conn.commit()
        article_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Slug already exists")
    
    conn.close()
    
    return {"message": "Article created", "article_id": article_id, "slug": slug}

@app.put("/api/admin/articles/{article_id}")
def update_article(
    article_id: int,
    title: str = Form(None),
    slug: str = Form(None),
    content: str = Form(None),
    banner_image: UploadFile = File(None),
    order_index: int = Form(None)
):
    """Update an existing article"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get current article
    cursor.execute("SELECT * FROM articles WHERE id = ?", (article_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Article not found")
    
    updates = []
    values = []
    
    if title is not None:
        updates.append("title = ?")
        values.append(title)
    
    if slug is not None:
        # If slug changes, move the directory
        old_slug = row["slug"]
        if slug != old_slug:
            old_dir = os.path.join(ARTICLES_DIR, old_slug)
            new_dir = os.path.join(ARTICLES_DIR, slug)
            if os.path.exists(old_dir):
                os.rename(old_dir, new_dir)
            
            # Update banner path
            if row["banner_image"]:
                updates.append("banner_image = ?")
                values.append(row["banner_image"].replace(old_slug, slug))
        
        updates.append("slug = ?")
        values.append(slug)
    
    if content is not None:
        updates.append("content = ?")
        values.append(content)
    
    if order_index is not None:
        updates.append("order_index = ?")
        values.append(order_index)
    
    # Handle new banner image
    if banner_image and banner_image.filename:
        banner_filename = f"banner_{banner_image.filename}"
        banner_path = os.path.join(slug or row["slug"], banner_filename)
        full_path = os.path.join(ARTICLES_DIR, banner_path)
        with open(full_path, "wb") as buffer:
            shutil.copyfileobj(banner_image.file, buffer)
        
        updates.append("banner_image = ?")
        values.append(banner_path)
    
    if updates:
        updates.append("updated_at = CURRENT_TIMESTAMP")
        values.append(article_id)
        
        query = f"UPDATE articles SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, values)
        conn.commit()
    
    conn.close()
    return {"message": "Article updated"}

@app.delete("/api/admin/articles/{article_id}")
def delete_article(article_id: int):
    """Delete an article"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get article to find directory
    cursor.execute("SELECT slug FROM articles WHERE id = ?", (article_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Delete article directory
    article_dir = os.path.join(ARTICLES_DIR, row["slug"])
    if os.path.exists(article_dir):
        shutil.rmtree(article_dir)
    
    # Delete from database
    cursor.execute("DELETE FROM articles WHERE id = ?", (article_id,))
    conn.commit()
    conn.close()
    
    return {"message": "Article deleted"}

@app.post("/api/admin/articles/{article_id}/gallery")
def upload_gallery_images(article_id: int, images: List[UploadFile] = File(...)):
    """Upload gallery images for an article"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get article slug
    cursor.execute("SELECT slug FROM articles WHERE id = ?", (article_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Article not found")
    
    slug = row["slug"]
    gallery_dir = os.path.join(ARTICLES_DIR, slug, "gallery")
    os.makedirs(gallery_dir, exist_ok=True)
    
    uploaded = []
    for image in images:
        if image.filename:
            filename = f"{datetime.now().timestamp()}_{image.filename}"
            image_path = os.path.join(slug, "gallery", filename)
            full_path = os.path.join(ARTICLES_DIR, image_path)
            
            with open(full_path, "wb") as buffer:
                shutil.copyfileobj(image.file, buffer)
            
            # Get max order index
            cursor.execute("SELECT MAX(order_index) FROM gallery_images WHERE article_id = ?", (article_id,))
            max_order = cursor.fetchone()[0] or -1
            
            cursor.execute('''
                INSERT INTO gallery_images (article_id, image_path, order_index)
                VALUES (?, ?, ?)
            ''', (article_id, image_path, max_order + 1))
            
            uploaded.append({"image_path": image_path})
    
    conn.commit()
    conn.close()
    
    return {"uploaded": uploaded}

@app.delete("/api/admin/gallery/{image_id}")
def delete_gallery_image(image_id: int):
    """Delete a gallery image"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT article_id, image_path FROM gallery_images WHERE id = ?", (image_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Image not found")
    
    # Delete file
    full_path = os.path.join(ARTICLES_DIR, row["image_path"])
    if os.path.exists(full_path):
        os.remove(full_path)
    
    cursor.execute("DELETE FROM gallery_images WHERE id = ?", (image_id,))
    conn.commit()
    conn.close()
    
    return {"message": "Image deleted"}

@app.put("/api/admin/gallery/reorder")
def reorder_gallery(article_id: int, image_ids: str = Form(...)):
    """Reorder gallery images. image_ids is a comma-separated list of IDs in new order"""
    conn = get_db()
    cursor = conn.cursor()
    
    ids = [int(id.strip()) for id in image_ids.split(",")]
    
    for index, image_id in enumerate(ids):
        cursor.execute('''
            UPDATE gallery_images SET order_index = ? WHERE id = ? AND article_id = ?
        ''', (index, image_id, article_id))
    
    conn.commit()
    conn.close()
    
    return {"message": "Gallery reordered"}

@app.put("/api/admin/articles/reorder")
def reorder_articles(article_ids: str = Form(...)):
    """Reorder articles. article_ids is a comma-separated list of IDs in new order"""
    conn = get_db()
    cursor = conn.cursor()
    
    ids = [int(id.strip()) for id in article_ids.split(",")]
    
    for index, article_id in enumerate(ids):
        cursor.execute('''
            UPDATE articles SET order_index = ? WHERE id = ?
        ''', (index, article_id))
    
    conn.commit()
    conn.close()
    
    return {"message": "Articles reordered"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
