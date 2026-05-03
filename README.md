# Resume Chatbot

Local resume chatbot powered by Ollama, `qwen3:4b`, and a React frontend.

## Prerequisites

Install these before running the project:

- Python 3.10 or newer
- Node.js and npm
- Ollama

Clone the repo and enter the project directory:

```bash
git clone <repo-url>
cd ResumeChatBot
```

Pull the local LLM model:

```bash
ollama pull qwen3:4b
```

Make sure Ollama is running before asking chat questions. If the Ollama desktop
app is not already running the service, start it from another terminal:

```bash
ollama serve
```

## Add Your Resume

Replace the placeholder content in `data/resume.md` with your resume in Markdown.
The backend splits this file into sections and sends only relevant sections to
the model for each question. The frontend also loads profile content from this
same Markdown file through `GET /resume`, so the resume stays the single source
of truth.

Keep the main section headings in this shape so the parser can build the UI:

```md
# Your Name

Your headline or current role

## Contact

- Email: your.email@example.com
- Phone: +1-000-000-0000
- LinkedIn: linkedin.com/in/your-profile
- GitHub: github.com/your-username

## Summary

Write a short professional summary here. Multiple paragraphs are fine.

## Technical Skills

- Languages: Python, JavaScript, SQL
- Frontend: React, HTML, CSS
- Backend: FastAPI, Spring Boot, REST
- Infrastructure: Docker, AWS, Kubernetes

## Professional Experience

### Company Name - Job Title

Jan 2024 - Present

- Add impact-focused bullets for this role.
- Include measurable outcomes where possible.

### Previous Company - Previous Job Title

Jun 2021 - Dec 2023

- Add bullets for the previous role.

## Education

### College or University Name

- Degree name
- Completed: May 2021
```

Notes:

- Use one `#` heading for the person's name.
- Put the role/headline directly below the name.
- Use `##` for top-level sections such as `Contact`, `Summary`,
  `Technical Skills`, `Professional Experience`, and `Education`.
- Use `### Company - Role` under `Professional Experience`.
- Use date ranges like `Oct 2024 - Present` or `Jun 2022 - Oct 2024` so the
  backend can calculate total work experience.
- Use `### School Name` under `Education`, followed by degree bullets.
- After changing only `data/resume.md`, refresh the browser. The backend reads
  the resume file on each request, so a backend restart is usually not needed.

To test a different resume without replacing `data/resume.md`, create another
Markdown file and start the backend with `RESUME_PATH`:

```bash
RESUME_PATH=data/another-person-resume.md python3 backend/server.py
```

## Run The Backend

From the project root, start the backend:

```bash
python3 backend/server.py
```

The server runs on:

```text
http://127.0.0.1:8000
```

## Run The Frontend

Install frontend dependencies:

```bash
cd frontend
npm install
```

Start the React dev server:

```bash
npm run dev
```

The frontend runs on:

```text
http://127.0.0.1:5173
```

By default, the frontend calls the backend at `http://127.0.0.1:8000`.
To override that, copy `frontend/.env.example` to `frontend/.env` and set:

```bash
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Try It

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Ask a question:

```bash
curl http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What are my strongest skills?"}'
```

## Configuration

You can override defaults with environment variables:

```bash
OLLAMA_MODEL=qwen3:4b PORT=8000 python3 backend/server.py
```

Supported variables:

- `OLLAMA_HOST`: default `http://localhost:11434`
- `OLLAMA_MODEL`: default `qwen3:4b`
- `RESUME_PATH`: default `data/resume.md`
- `PORT`: default `8000`
- `TOP_K`: default `4`
- `CACHE_MAX_ITEMS`: default `100`; set to `0` to disable in-memory response caching

## Backend Structure

The backend is split by responsibility:

- `backend/server.py`: HTTP routes and request orchestration
- `backend/config.py`: environment variables and defaults
- `backend/resume_store.py`: resume loading and Markdown chunking
- `backend/resume_profile.py`: structured profile extraction for the frontend
- `backend/retrieval.py`: keyword retrieval and resume context building
- `backend/experience.py`: date-range extraction and experience duration answers
- `backend/llm.py`: Ollama prompt, request, and response parsing
- `backend/cache.py`: in-memory response cache
- `backend/http_utils.py`: JSON and plain-text HTTP response helpers
- `backend/history.py`: conversation history validation
- `backend/query.py`: query normalization, synonyms, and intent detection
- `backend/models.py`: shared dataclasses

## API

### `GET /health`

Returns backend status, selected model, resume path, and chunk count.

### `GET /resume`

Returns structured resume profile data for the frontend, including name,
headline, summary, contact details, links, skills, experience, education, and
resume-derived metrics.

### `POST /chat`

Request:

```json
{
  "message": "What projects has this candidate built?",
  "history": [
    { "role": "user", "content": "What are their skills?" },
    { "role": "assistant", "content": "They list Python and JavaScript." }
  ],
  "topK": 4
}
```

JSON response:

```json
{
  "answer": "The candidate lists a resume chatbot project...",
  "model": "qwen3:4b",
  "sources": [
    { "index": 4, "heading": "Projects" }
  ],
  "cached": false
}
```

To get only the conversational answer as plain text, use `POST /chat/text`:

```bash
curl http://127.0.0.1:8000/chat/text \
  -H "Content-Type: application/json" \
  -d '{"message":"What are this candidate’s backend skills?"}'
```

You can also request plain text from `POST /chat`:

```bash
curl http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -H "Accept: text/plain" \
  -d '{"message":"What are this candidate’s backend skills?"}'
```

## License

This project is licensed under the MIT License. See `LICENSE` for details.
