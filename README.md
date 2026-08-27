# AETHER Learner Intelligence

Learner Intelligence module for AETHER.

## Purpose

Maintain an evidence-backed representation of a learner.

## Current Status

Phase 1 - Project Foundation

## Architecture

Conversation Layer
        ↓
ConversationContext
        ↓
Learner Intelligence
        ↓
LearnerState
        ↓
Learning Intelligence

## Run

```bash
uvicorn app.main:app --reload

##Test
pytest

##API

GET /

GET /health

GET /docs


---

# 10. Your first architecture checkpoint

At this point, **nothing intelligent is happening**.

And that's intentional.

We have:

```text
                    AETHER
                       │
                       ▼
          ┌──────────────────────┐
          │ Learner Intelligence │
          │                      │
          │      FastAPI         │
          └──────────┬───────────┘
                     │
              ┌──────┴──────┐
              ▼             ▼
           /health          /