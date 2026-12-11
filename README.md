# CloudSight

An AI-powered image understanding and accessibility system built using a microservices architecture.

CloudSight processes uploaded images, identifies objects, generates textual descriptions, translates them into another language, and converts the translated text into audio.

## Overview

The application is divided into four independent FastAPI services:

| Service | Description |
|---|---|
| Detection | Identifies objects in uploaded images. |
| Translation | Translates generated image descriptions. |
| Audio | Converts text into audio output. |
| Gateway | Coordinates communication between services and returns the final response. |

## Architecture

```text
                 Image Upload
                      |
                      v
                 API Gateway
                      |
                      v
               Detection Service
                      |
                      v
              Translation Service
                      |
                      v
                 Audio Service
                      |
                      v
                Final Response
```

The API Gateway orchestrates the workflow and combines the outputs from the individual services into a single response.

## Tech Stack

- Python
- FastAPI
- Uvicorn
- REST APIs
- Docker and Docker Compose

## Project Structure

```text
microservices/
├── audio/
├── detection/
├── gateway/
├── translation/
├── .github/
├── docker-compose.yml
└── .gitignore
```

## Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/SnehaTallewar/CloudSight-.git
cd CloudSight-
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

Install the dependencies specified by each service's requirements file.

### 4. Start the services

Run each service in a separate terminal.

| Service | Port |
|---|---:|
| Audio | 8000 |
| Detection | 8001 |
| Translation | 8002 |
| Gateway | 8004 |

Example:

```bash
python -m uvicorn main:app --app-dir gateway --host 127.0.0.1 --port 8004 --reload
```

Repeat with the appropriate service directory and port for the other services.

### 5. Access API documentation

Once the services are running, access the interactive API documentation:

`http://127.0.0.1:8004/docs`

## Sample Response

```json
{
  "detected_objects": ["dog"],
  "translated_text": "तस्वीर में एक कुत्ता है.",
  "audio_base64": "<base64-encoded-audio>",
  "warnings": []
}
```

The API returns detected objects, a translated description, and audio output. If audio generation fails, the system can still return the textual description along with a warning.

## Running with Docker

The repository includes a Docker Compose configuration.

```bash
docker compose up --build
```

## Author

**Sneha Tallewar**

[GitHub](https://github.com/SnehaTallewar)
