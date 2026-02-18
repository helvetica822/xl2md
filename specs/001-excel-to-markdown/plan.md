# Implementation Plan: Excel to Markdown Converter

**Branch**: `001-excel-to-markdown` | **Date**: 2026-02-18 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-excel-to-markdown/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

An Excel to Markdown conversion tool that provides both CLI and web interfaces for converting .xlsx files to Markdown format. The system processes Excel tables, removes excessive whitespace (empty rows/columns), handles multiple sheets, and generates properly formatted Markdown tables. Development environment uses Docker and docker-compose for easy container management.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: markitdown (Excel conversion), pandas (data processing), openpyxl (Excel backend), Flask (web framework), Click (CLI framework)
**Storage**: File-based (temporary uploads, output files) - no database required
**Testing**: pytest with fixtures for test Excel files
**Target Platform**: Docker containers (Linux), managed via docker-compose
**Project Type**: web (CLI command + web interface with file upload/download)
**Performance Goals**: Process typical Excel file (10 sheets, 1000 rows) in <5 seconds (SC-001)
**Constraints**: Max 50MB file size (FR-015), <100MB memory usage (SC-005), no authentication required
**Scale/Scope**: Single-user tool, batch processing capability, up to 100K rows per file

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Status**: No constitution file found - skipping gate checks.

This is the first feature in the project, so no constitutional constraints apply. Future features should establish project principles if architectural patterns emerge.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── core/                    # Core conversion logic
│   ├── converter.py        # Main Excel to Markdown conversion
│   ├── parser.py           # Excel file parsing (openpyxl wrapper)
│   ├── formatter.py        # Markdown formatting and whitespace cleanup
│   └── validator.py        # File validation (size, format, protection)
├── cli/                     # Command-line interface
│   └── main.py             # Click-based CLI commands
├── api/                     # Web API (FastAPI)
│   ├── routes.py           # API endpoints (upload, convert, download)
│   ├── models.py           # Request/Response schemas
│   └── middleware.py       # File size validation, error handling
├── web/                     # Frontend (static HTML/JS)
│   ├── index.html          # Upload form and download interface
│   ├── app.js              # Client-side logic
│   └── styles.css          # Basic styling
└── utils/
    ├── errors.py           # Custom exceptions
    └── helpers.py          # Shared utilities

tests/
├── unit/                    # Unit tests for core logic
│   ├── test_converter.py
│   ├── test_parser.py
│   └── test_formatter.py
├── integration/             # API and CLI integration tests
│   ├── test_cli.py
│   └── test_api.py
└── fixtures/                # Test Excel files
    ├── simple.xlsx
    ├── multi_sheet.xlsx
    └── with_whitespace.xlsx

docker/
├── Dockerfile              # Application container
└── docker-compose.yml      # Service orchestration
```

**Structure Decision**: Single project structure with clear separation between core logic (reusable), CLI interface, and web API. Frontend is simple static files served by FastAPI. This approach allows both CLI and web interfaces to share the same conversion logic without code duplication. Docker environment ensures consistent development and deployment.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations - this is the first feature establishing baseline architecture.

---

## Phase 0: Research & Technical Decisions

*Completed: 2026-02-18*

### Technology Stack Summary

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Language** | Python 3.11+ | Mature Excel ecosystem, rapid development |
| **Excel Processing** | markitdown + pandas | Two-stage pipeline: basic conversion + advanced processing |
| **Package Management** | Poetry 1.7+ | Modern dependency management with lock files |
| **Web Framework** | Flask 3.0+ | Lightweight, simple for file upload/download |
| **CLI Framework** | Click 8.1+ | Intuitive decorator-based API |
| **Testing** | pytest 7.4+ | Industry standard with fixtures support |
| **Container Platform** | Docker + docker-compose | Consistent dev/prod environment, easy setup |

### Key Architectural Decisions

1. **Two-Stage Conversion Pipeline**:
   - Stage 1: markitdown for basic Excel → Markdown conversion
   - Stage 2: pandas for whitespace cleanup and formatting
   - Rationale: Separation of concerns, easier testing

2. **Docker-First Development**:
   - Primary development environment uses Docker
   - docker-compose for service orchestration
   - Volume mounting for live code reload
   - Rationale: Environment consistency, easy onboarding (user requirement)

3. **Dual Interface Architecture**:
   - Shared core conversion logic
   - CLI wrapper using Click
   - Web wrapper using Flask
   - Rationale: Code reuse, different user preferences

4. **File-Based Processing**:
   - No database required
   - Temporary files for uploads
   - Direct file I/O for outputs
   - Rationale: Simplicity, matches use case

See `research.md` for detailed analysis and alternatives considered.

---

## Phase 1: Design & Contracts

*Completed: 2026-02-17*

### Artifacts Generated

- `data-model.md`: Core entities and their relationships
- `contracts/`: API specifications (if applicable)
- `quickstart.md`: Developer onboarding guide (updated 2026-02-18 with Docker instructions)

### Design Highlights

1. **Core Domain Model**:
   - ExcelFile, Worksheet, Cell (input domain)
   - MarkdownDocument, ConversionJob (output/process domain)
   - Clear separation between parsing and formatting concerns

2. **API Contracts**:
   - REST endpoints for file upload/download
   - JSON responses for status and errors
   - See `contracts/` directory for OpenAPI specs

3. **Integration Points**:
   - CLI → Core Converter
   - Web API → Core Converter
   - Both share same validation and error handling

---

## Phase 2: Implementation Tasks

*Status*: Ready for task generation

Next step: Run `/speckit.tasks` to generate `tasks.md` with detailed implementation tasks based on this plan and design artifacts.
