# Meme Creator

A small Flask-based meme generator that overlays text on template images using Pillow.

## Requirements

- Python 3.12+
- See `requirements.txt` for development requirements and `requirements-prod.txt` for production.

## Run locally (PowerShell)

1. Create and activate a virtual environment:

```powershell
python -m venv .venv; . .venv/Scripts/Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the app:

```powershell
python app.py
```

The app will be available at http://127.0.0.1:5000

## Docker

Build and run the image:

```powershell
docker build -t meme-creator .
docker run -p 5000:5000 meme-creator
```

## Deploy on GitHub

1. Create a new repository on GitHub and push this project.
2. Add GitHub Actions workflow (included) to run basic checks.
3. Use GitHub Pages (static only) is not suitable — use Heroku/Azure/App Service/Render or deploy the Docker image to GitHub Container Registry and connect to your host.

### Quick PaaS options

- Heroku / Railway / Render: add `Procfile` (included) and push.
- Azure App Service: use the Dockerfile or deploy from source.
- AWS Elastic Beanstalk: use Dockerfile or Python platform.
