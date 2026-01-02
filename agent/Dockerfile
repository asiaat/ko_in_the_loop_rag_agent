# Use a slim Python base image
FROM python:3.11-slim-bookworm

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Install uv for fast dependency management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Set working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
# Using pip to install from uv generated requirements or uv pip directly 
# to avoid venv issues in the container
RUN uv pip install --system --no-cache -r pyproject.toml

# Copy the rest of the application
COPY . .

# Expose the port the app runs on (adjust if main.py uses a different port)
EXPOSE 8000

# Command to run the application
# Assuming main.py is the entry point
CMD ["python", "main.py"]
