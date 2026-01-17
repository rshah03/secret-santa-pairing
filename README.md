# Secret Santa Backend - Quick Start

## Running the Application

The Secret Santa API is now ready to use! Follow these steps:

### 1. Start the Server

The server should already be running. If not:

```bash
cd /Users/ro/Dev/secret-santa
source venv/bin/activate
python main.py
```

### 2. Access the API

- **Swagger UI (Interactive API Docs)**: http://localhost:8000/docs
- **ReDoc (Alternative Docs)**: http://localhost:8000/redoc
- **API Root**: http://localhost:8000/

### 3. Test the API

Open http://localhost:8000/docs in your browser to:

1. **Register a user** - Click on `POST /auth/register`, try it out, and create a user
2. **Login** - Use `POST /auth/login` to get a JWT token
3. **Authorize** - Click the "Authorize" button (🔓) and paste your token
4. **Create an event** - Use `POST /events` to create a Secret Santa event
5. **Add participants** - Use `POST /events/{event_id}/participants` to add users
6. **Generate pairings** - Use `POST /events/{event_id}/generate-pairs` (admin only)
7. **View your assignment** - Use `GET /events/{event_id}/my-assignment`

## Storage Facade - Single Point of Change

To switch from in-memory to persistent storage (e.g., PostgreSQL):

**Edit only this file**: `app/core/dependencies.py`

Change line 23:
```python
_storage_instance: StorageFacade = InMemoryStorage()
```

To:
```python
_storage_instance: StorageFacade = YourDatabaseStorage()
```

That's it! No other changes needed.

## Project Files

All code is in `/Users/ro/Dev/secret-santa/`:
- `main.py` - Application entry point
- `app/storage/facade.py` - Storage interface (abstract)
- `app/storage/in_memory.py` - Current in-memory implementation
- `app/core/dependencies.py` - **Single point to switch storage**
- `app/services/` - Business logic
- `app/api/routes/` - API endpoints

See the walkthrough documentation for complete details.
