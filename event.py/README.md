# Acme Corp Corporate Event Management API

A RESTful backend API built with FastAPI, PostgreSQL, SQLAlchemy 2.0, and Pydantic for managing corporate events and employee registrations.

## Project Structure
- `db.py` – Database engine, session management, and Base declaration
- `models.py` – SQLAlchemy ORM models (`Event`, `Registration`)
- `schemas.py` – Pydantic validation and response schemas
- `services.py` – Business logic and CRUD operations
- `main.py` – FastAPI routes and application entry point

## Setup & Installation
1. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # macOS/Linux