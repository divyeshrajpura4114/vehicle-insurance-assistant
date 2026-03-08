# Vehicle Insurance Agent

An intelligent question retrieval system for vehicle insurance claim processing that dynamically selects the most relevant questions based on claim state, priority, and context.

## Overview

This system automates the insurance claim interview process by:
- Generating domain-specific questions using LLMs
- Validating question quality and coverage
- Retrieving optimal next questions based on claim context

## Main Tasks

### 1. Corpus Building (`corpus-builder.py`)

Generates a comprehensive question corpus across five priority categories using LLM-based agents.

**Usage:**
```bash
python corpus-builder.py \
  --in-domain-vocab-file resources/domain_vocabulary.json \
  --llm-provider groq \
  --model-name openai/gpt-oss-20b \
  --num-questions 1200 \
  --out-data-file data/corpus.jsonl
```

**Categories:**
- `safety_legal_blockers` (Priority 1)
- `fraud_consistency_checks` (Priority 2)
- `core_incident_facts` (Priority 3)
- `documentation_evidence` (Priority 4)
- `settlement_logistics` (Priority 5)

### 2. Corpus Validation (`corpus-validator.py`)

Validates generated questions through schema checks, deduplication, and coverage analysis.

**Usage:**
```bash
python corpus-validator.py \
  --in-data-file data/corpus.jsonl \
  --out-data-file data/corpus_validated.jsonl
```

**Validation Steps:**
- Schema validation (keys, IDs, text, categories, priorities)
- Exact text deduplication
- Semantic similarity deduplication (threshold: 0.92)
- Coverage verification for categories and red-flag fields

### 3. Question Retrieval (`retriever.py`)

Selects the optimal next question based on claim state using a weighted scoring system.

**Usage:**
```bash
python retriever.py \
  --in-claim-state-file resources/claim_state_schema.json \
  --in-corpus-file data/corpus_validated.jsonl \
  --out-retrieval-file data/retrieved.json
```

**Scoring Weights:**
- Priority: 3 (category-based urgency)
- Relevance: 2 (incident type matching)
- Gap Fill: 1 (missing field coverage)

## Project Structure

```
vehicle-insurance-agent/
├── agents/                    # LLM agent implementations
│   ├── agent_corpus_builder.py
│   └── agent_trigger_target_check.py
├── data/                      # Generated corpus and outputs
├── llms/                      # LLM provider integrations
│   ├── groq.py
│   └── openrouter.py
├── prompts/                   # Category-specific prompts
├── resources/                 # Domain schemas and policies
│   ├── claim_state_schema.json
│   ├── domain_vocabulary.json
│   └── priority_policy.md
├── schemas/                   # Data schemas
│   └── schema_corpus.py
├── corpus-builder.py          # Task 1: Generate questions
├── corpus-validator.py        # Task 2: Validate corpus
├── retriever.py              # Task 3: Retrieve questions
└── utils.py                  # Shared utilities
```

## Installation

```bash
pip install -r requirements.txt
```

**Environment Setup:**
```bash
# Create .env file
echo "GROQ_API_KEY=your_api_key_here" > .env
```

## Dependencies

- `langchain` & `langchain-groq` - LLM orchestration
- `sentence-transformers` - Semantic similarity
- `scikit-learn` - Cosine similarity computation
- `pydantic` - Data validation
- `python-dotenv` - Environment management

## Incident Types

- Collision
- Theft
- Fire
- Flood
- Vandalism
- Hit and Run

## Question Schema

```json
{
  "id": "unique_question_id",
  "text": "Question text",
  "question_field": "field_name",
  "category": "category_name",
  "priority": 1-5,
  "triggers": {
    "incident_type": ["collision", "theft"]
  },
  "targets": {
    "fill_fields": ["field1", "field2"]
  }
}
```
