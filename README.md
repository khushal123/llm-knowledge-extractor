# LLM Knowledge Extractor

A FastAPI application that extracts structured metadata from text using OpenAI's API, storing results in SQLite with async SQLAlchemy.

## API Endpoints

- `POST /api/v1/analyze` - Analyze text and extract metadata
- `GET /api/v1/analyses` - List all analyses with pagination
- `GET /api/v1/search` - Search analyses by topic, keyword, or sentiment
- `GET /api/v1/analysis/{id}` - Get specific analysis by ID

## Setup and Run

### Standard Installation

1. **Install dependencies:**

   ```bash
   uv sync
   ```

2. **Configure environment:**

   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

3. **Run the application:**

   ```bash
   uv run fastapi dev 
   ```

### Docker Installation

1. **Configure environment:**

   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

2. **Run with Docker Compose:**

   ```bash
   docker compose up -d
   ```

### Access the API

- Application: <http://localhost:8000>
- Documentation: <http://localhost:8000/docs>

## Design Choices

The codebase follows a layered architecture with routes handling HTTP requests, services containing business logic, and models defining database entities. FastAPI's dependency injection system is used for clean session management, with all database operations using async SQLAlchemy for better performance. I chose to use OpenAI's structured output for all text analysis (including keyword extraction). It uses pydantic models for request/response validation and serialization.

## Time Trade-offs

- Used simple JSON array storage for topics/keywords instead of normalized tables for faster development
- Implemented basic SQLite JSON search rather than full-text search capabilities
- Error handling stores failed analyses in database rather than implementing retry mechanisms
- Docker is missing volume mapping for persistent storage
- Missing logging and monitoring
- Missing Alembic migrations
