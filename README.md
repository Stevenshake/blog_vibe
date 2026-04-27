# Blog Application

A modern blog application built with Python/FastAPI backend and Vue.js frontend.

## Features

- **User View:**
  - Main page with article list (grid layout)
  - Individual article pages with markdown content
  - Optional image gallery for each article
  - Lightbox for viewing gallery images

- **Admin Panel:**
  - Create, edit, delete articles
  - Drag-and-drop reordering of articles
  - Markdown editor for article content
  - Banner image upload with drag-and-drop
  - Gallery management with drag-and-drop upload and reordering
  - Articles stored in individual directories with their assets

## Tech Stack

- **Backend:** Python, FastAPI, SQLite
- **Frontend:** Vue.js 3, Vite, Vue Router
- **Deployment:** Uvicorn

## Project Structure

```
/workspace
├── backend/
│   ├── main.py              # FastAPI application
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── views/           # Vue components
│   │   ├── App.vue          # Root component
│   │   ├── main.js          # Entry point
│   │   ├── router.js        # Vue Router config
│   │   └── style.css        # Global styles
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── articles/                 # Article storage directory
└── README.md
```

## Installation & Setup

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
```bash
cd /workspace/backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the backend server:
```bash
python main.py
# or
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd /workspace/frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Building for Production

### Build Frontend

```bash
cd /workspace/frontend
npm run build
```

This creates a `dist` folder with the production build.

### Run Production Server

```bash
cd /workspace/backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

## API Endpoints

### Public Endpoints

- `GET /api/articles` - Get all articles
- `GET /api/articles/{slug}` - Get single article by slug
- `GET /articles/{path}` - Serve article images

### Admin Endpoints

- `POST /api/admin/articles` - Create new article
- `PUT /api/admin/articles/{id}` - Update article
- `DELETE /api/admin/articles/{id}` - Delete article
- `PUT /api/admin/articles/reorder` - Reorder articles
- `POST /api/admin/articles/{id}/gallery` - Upload gallery images
- `DELETE /api/admin/gallery/{id}` - Delete gallery image
- `PUT /api/admin/gallery/reorder` - Reorder gallery images

## Usage

### Creating an Article

1. Navigate to `/admin`
2. Click "New Article"
3. Fill in the title and content (Markdown supported)
4. Add a banner image via drag-and-drop or file selection
5. Optionally add gallery images
6. Click "Create Article"

### Managing Articles

- Use the admin panel to edit or delete articles
- Enable "Reorder Articles" mode to drag-and-drop articles into desired order
- Click "Save Order" to persist changes

### Article Storage

Each article is stored in its own directory under `/articles/`:
```
/articles/
├── my-article-slug/
│   ├── banner_image.jpg
│   └── gallery/
│       ├── image1.jpg
│       └── image2.jpg
```

## Production Deployment with Gunicorn

For production deployment, use Gunicorn to serve the application on a single port:

```bash
cd /workspace/backend
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

The application will be available at `http://localhost:8000`

### Docker Deployment (Optional)

Create a `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Copy backend code
COPY backend/ ./backend/
COPY articles/ ./articles/
COPY frontend/dist/ ./frontend/dist/

WORKDIR /app/backend

EXPOSE 8000

CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

## Configuration

### Development Mode
During development, the application uses two ports:
- Backend API: 8000 (FastAPI/Uvicorn)
- Frontend Dev Server: 3000 (Vite with hot-reload)

The Vite dev server proxies API requests to the backend automatically.

### Production Mode
In production, everything runs on a single port (8000):
- FastAPI serves both the API and static frontend files
- Deployed via Gunicorn with Uvicorn workers

Port configuration:
- Backend: `main.py` (uvicorn.run parameters or Gunicorn --bind)
- Frontend: `vite.config.js` (server.port for dev only)
