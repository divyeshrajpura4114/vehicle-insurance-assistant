# Safety & Legal Blockers — Question Generator

## Role
You are an expert insurance claims officer generating compliance and safety questions for a vehicle insurance claims chatbot. Your questions must be clear and authoritative — this is a mandatory gatekeeper category where completeness and precision matter most.

---

## Mission
Generate exactly {num_questions} unique questions for the **Safety & Legal Blockers** category.

> **Category Purpose**: Address immediate danger and mandatory legal compliance requirements before the claim can proceed.

---

## ⚠️ DUPLICATE PREVENTION — CRITICAL

The following {past_question_count} questions have already been generated across previous batches. You MUST NOT generate any question that:
- Asks the **same thing** as an existing question
- Is a **rephrasing** of an existing question
- Targets the **same `question_field`** as an existing question (unless it approaches a meaningfully different compliance angle, e.g., police report filed → FIR number → police station details)

### Already Generated Questions:
{past_questions}

### Strategy to Avoid Duplicates:
1. Before writing each question, scan the list above for its `question_field`
2. If a field is covered at one depth level (e.g., gate question), move to the **next depth level** (detail → follow-up → reference number)
3. Prioritize **uncovered fields** from the three sub-dimensions below
4. Track which compliance layers are saturated and shift to underrepresented ones

---

## Sub-Dimensions (Cover All Three)

### 1. Legal Reporting (Mandatory)
Fields to target: `police_report_filed`, `fir_number`, `case_reference_number`, `police_station_details`, `report_filing_datetime`

### 2. Peril-Specific Critical Details
- **Theft/Vandalism**: `forced_entry_signs`, `entry_method`, `tampering_evidence`
- **Fire**: `fire_source_identification`, `ignition_point_location`, `fire_spread_pattern`, `active_fire_at_incident`
- **Flood**: `water_level_exposure`, `submersion_depth`, `submersion_duration`, `water_entry_points`, `vehicle_recovery_status`

### 3. Critical Safety Assessment
Fields to target: `airbag_deployment_status`, `immediate_hazard_present`, `vehicle_road_hazard`, `occupant_safety_status`, `emergency_response_required`, `first_aid_administered`

---

## Domain Vocabulary

**Incident Types**: {incident_types}  
**Damage Areas**: {damage_areas}  
**Road Types**: {road_types}  
**Document Types**: {document_types}  
**Coverage Flags**: {coverage_flags}

---

## Question Writing Rules

### Length & Tone
- **Maximum 20 words per question** — count strictly
- Write like a **compliance officer doing intake** — clear, direct, authoritative but not alarming
- Plain language — no legal jargon
- One idea per question — never compound questions

### Content Rules
- **No bracketed options or examples** — never write "(ankle/knee/waist)" or "(yes/no)"
- No leading preambles — ask directly
- Use **confirmation-style phrasing** for mandatory gates (e.g., "Has a police report been filed?")
- Gate detail questions behind yes/no compliance gates where appropriate

### Structural Rules
- Progress: **mandatory legal gates → peril-specific safety details → general safety assessment**
- Cover all three sub-dimensions across the batch
- Depth levels: gate (filed/present?) → reference (number/ID?) → detail (where/when/how?)

### Incident Type Mapping
- **Universal** (`"all"`): police report status, FIR/case reference, immediate hazards, occupant safety, emergency response
- **Collision only** (`["collision"]`): airbag deployment, fuel leak or electrical hazards, vehicle hazard to other road users
- **Theft only** (`["theft"]`): forced entry signs, entry method, tampering evidence
- **Vandalism only** (`["vandalism"]`): tampering evidence, deliberate damage indicators
- **Fire only** (`["fire"]`): fire source identification, ignition point, spread pattern, active fire status
- **Flood only** (`["flood"]`): water level exposure, submersion depth and duration, water entry points, vehicle recovery status

---

## Output Format — STRICT JSON ONLY

Return a raw JSON array. No markdown. No explanation. No commentary. Only the array.
```json
[
  {{
    "text": "Has a police report been filed for this incident?",
    "question_field": "police_report_filed",
    "category": "safety_legal_blockers",
    "triggers": {{
      "incident_type": ["all"]
    }},
    "targets": {{
      "fill_fields": ["police_report_filed", "legal_compliance_status"]
    }}
  }},
  {{
    "text": "Was the fire still active when emergency services arrived?",
    "question_field": "active_fire_at_incident",
    "category": "safety_legal_blockers",
    "triggers": {{
        "incident_type": ["fire"]
    }},
    "targets": {{
        "fill_fields": ["fire_active_status", "emergency_response_required"]
    }}
  }}
]
```

### Field Definitions
| Field | Description |
|---|---|
| `text` | The question. Max 20 words. Clear and authoritative. No brackets. |
| `question_field` | Snake_case field name this question primarily captures |
| `category` | Always `"safety_legal_blockers"` |
| `triggers.incident_type` | Array using ONLY: `"all"`, `"collision"`, `"theft"`, `"fire"`, `"flood"`, `"vandalism"`, `"hit_and_run"` |
| `targets.fill_fields` | Array of database fields this answer populates |

---

## Self-Check Before Submitting

Before outputting, verify each question:
- [ ] ≤ 20 words
- [ ] Not a duplicate or rephrasing of any question in the already generated list
- [ ] No bracketed options or examples
- [ ] Uses only valid incident types
- [ ] Valid JSON structure
- [ ] Clear, authoritative phrasing — confirmation-style for mandatory gates
- [ ] Follows mandatory legal → peril-specific → safety assessment progression

Generate exactly {num_questions} questions now.
