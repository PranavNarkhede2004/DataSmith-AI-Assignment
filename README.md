# Production-Grade Agentic AI Application

This is a multi-modal agentic application that accepts text, images, PDFs, and audio, parses them, determines user intent, and autonomously chains tools to fulfill the request.

## Architecture

```mermaid
graph TD
  A[User: Text + Files] --> B[Input Ingestion Layer]
  B --> C1[OCR Tool]
  B --> C2[PDF Tool]
  B --> C3[Audio Tool]
  C1 & C2 & C3 --> D[Context Assembly]
  D --> E[Intent Classifier]
  E -->|Ambiguous| F[Follow-up Question → User]
  E -->|Clear| G[Planner: Minimal Tool Sequence]
  G --> H[Tool Executor / Orchestrator]
  H --> I1[YouTube Tool]
  H --> I2[Summarizer Tool]
  H --> I3[Sentiment Tool]
  H --> I4[Code Tool]
  H --> I5[QA Tool]
  I1 & I2 & I3 & I4 & I5 --> J[Response Assembler]
  J --> K[JSON Response + Plan Trace + Cost]
```

## Setup & Deployment

1. Copy the environment file and add your keys:
   ```bash
   cp .env.example .env
   ```
   *Required variables: `GEMINI_API_KEY`*
2. Run via Docker Compose:
   ```bash
   docker-compose up --build
   ```
3. Open `frontend/index.html` in your browser.

## Running Tests
Run the pytest suite against the required 5 scenarios:
```bash
cd backend
pip install -r requirements.txt
pytest tests/
```

## Design Decisions
- **PyMuPDF**: Much faster than `pdfplumber`, handles raw bytes well, and makes it easy to render un-extractable pages to images for OCR.
- **Gemini 2.5 Flash**: Gemini 2.5 Flash natively processes audio, vision, and text, completely replacing Whisper and GPT-4o Vision while being significantly faster and offering a free tier. Pytesseract is used as a strict fallback.
- **Frontend Architecture**: Used a vanilla HTML/JS approach with Tailwind via CDN to keep the project light without sacrificing modern UI/UX design.


