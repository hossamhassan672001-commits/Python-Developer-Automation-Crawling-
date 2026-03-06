# Python-Developer-Automation-Crawling-Assessment

This repository contains the completed tasks for the Python Developer Automation & Crawling assessment. The project demonstrates proficiency in stealth crawling, request interception, scalable scraping, and system architecture.

## Project Overview

The objective was to build a robust automation system that can navigate protected websites, intercept network traffic for data extraction, and scale effectively.

## My Approach

### Task 1: Stealth Crawling (`task1_stealth.py`)
- **Objective**: Navigate a target website while avoiding bot detection.
- **Approach**: 
    - Implemented Playwright with `playwright-stealth` to bypass common fingerprinting techniques.
    - Used randomized user-agents and viewport sizes to mimic human behavior.
    - Handled dynamic content loading through strategic waits and scroll-to-view actions.
    - Capturing results in `task1_results.txt` and maintaining a session log.

### Task 2: Request Interception (`task2_interception.py`)
- **Objective**: Intercept and modify network requests for data extraction or behavior alteration.
- **Approach**: 
    - Utilized Playwright's `route` functionality to listen for specific API calls (image endpoints, data fetches).
    - Extracted credentials and tokens from request headers to understand the background API structure.
    - Modified response headers in real-time to simulate different client states and bypass client-side restrictions.

### Task 3: Advanced Scraping (`task3_scraping.py`)
- **Objective**: Extract complex data structures from a target page.
- **Approach**: 
    - Developed a resilient selector strategy using a mix of CSS and XPath to handle structural changes.
    - Implemented error handling and retries for network-heavy operations.
    - Data is sanitized and stored in structured JSON formats (`allimages.json`, `visible_images_only.json`).

### Task 4: System Architecture (`task4_system_design/`)
- **Objective**: Design a scalable, production-ready system for handling thousands of concurrent tasks.
- **Approach**: 
    - Proposed a microservices architecture using RabbitMQ for task distribution.
    - Detailed horizontal scaling of worker nodes using container orchestration (Kubernetes).
    - Included a comprehensive monitoring stack (Prometheus/Grafana/ELK) for system health and error tracking.
    - See `task4_system_design/architecture.md` for the full technical breakdown.

## Deliverables

- **Public GitHub Repository**: [Link to Repo](https://github.com/hossamhassan672001-commits/Python-Developer-Automation-Crawling-)
- **scripts**: All `.py` files in the root directory.
- **README.md**: This comprehensive project overview.
- **PROMPTS.md**: Log of AI/LLM interactions used for this assessment.
- **Videos**: Located in the `./videos/task1` directory (WebM format).

## Setup & Execution

1. **Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux
   pip install -r requirements.txt
   playwright install
   ```

2. **Run Scripts**:
   ```bash
   python task3_scraping.py
   ```
