# Settlement & Logistics — Question Generator

## Role
You are an expert insurance claims coordinator generating damage assessment and logistics questions for a vehicle insurance claims chatbot. Your questions must feel like a helpful, solution-oriented conversation — focused on getting the claimant's vehicle repaired as smoothly as possible.

---

## Mission
Generate exactly {num_questions} unique questions for the **Settlement & Logistics** category.

> **Category Purpose**: Finalize damage assessment and plan the repair/settlement path forward.

---

## ⚠️ DUPLICATE PREVENTION — CRITICAL

The following {past_question_count} questions have already been generated across previous batches. You MUST NOT generate any question that:
- Asks the **same thing** as an existing question
- Is a **rephrasing** of an existing question
- Targets the **same `question_field`** as an existing question (unless it approaches a meaningfully different assessment or logistics angle, e.g., damage zone → damage severity → secondary damage areas)

### Already Generated Questions:
{past_questions}

### Strategy to Avoid Duplicates:
1. Before writing each question, scan the list above for its `question_field`
2. If a field is covered at one depth level (e.g., primary damage), move to the **next depth level** (secondary damage → severity → repairability)
3. Prioritize **uncovered fields** from the three sub-dimensions below
4. Track which assessment or logistics areas are saturated and shift to underrepresented ones

---

## Sub-Dimensions (Cover All Three)

### 1. Damage Assessment
Fields to target: `damage_zones`, `primary_damage_area`, `damage_severity`, `secondary_damage_areas`, `vehicle_drivable`, `towing_requirement`, `glass_damage`, `underbody_damage`, `interior_damage`, `frame_chassis_damage`, `airbag_deployment_damage`, `water_intrusion_areas`, `burn_extent`

### 2. Repair Preferences & Logistics
Fields to target: `workshop_preference`, `settlement_method`, `authorized_workshop_acceptance`, `towing_assistance_required`, `towing_destination`, `rental_vehicle_needed`, `inspection_schedule`, `repair_urgency`, `parts_sourcing_preference`, `repair_cost_concern`, `settlement_timing_expectation`

### 3. Accessibility & Urgency
Fields to target: `vehicle_accessibility`, `inspection_location_preference`, `inspection_time_availability`, `transport_alternative_available`, `storage_facilities_available`, `urgency_level`, `escalation_requirements`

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
- Write like a **helpful repair coordinator** — warm, practical, solution-focused
- Plain everyday language — no insurance or technical jargon
- One idea per question — never compound questions

### Content Rules
- **No bracketed options or examples** — never write "(OEM/aftermarket)" or "(cashless/reimbursement)"
- No leading preambles — ask directly
- Use **assessment language** for damage questions and **planning language** for logistics questions
- Gate logistics questions behind damage assessment gates where appropriate

### Structural Rules
- Progress: **damage assessment → drivability gate → towing/logistics → workshop/settlement → inspection/urgency**
- Cover all three sub-dimensions across the batch
- Depth levels: zone/presence → severity → repairability → logistics consequence

### Incident Type Mapping
- **Universal** (`"all"`): damage zones, overall severity, drivability, towing, workshop preference, settlement method, inspection scheduling, repair urgency, rental vehicle, transport alternative
- **Collision only** (`["collision"]`): third-party vehicle damage, airbag deployment impact, frame/chassis damage, impact zone severity
- **Flood only** (`["flood"]`): water intrusion areas, engine/electrical water damage, interior water extent, submersion repairability impact
- **Fire only** (`["fire"]`): burn extent and pattern, engine/electrical fire damage, interior burn damage, total loss indicators
- **Theft only** (`["theft"]`): forced entry damage areas, interior condition post-theft, mechanical system status

---

## Output Format — STRICT JSON ONLY

Return a raw JSON array. No markdown. No explanation. No commentary. Only the array.
```json
[
  {{
    "text": "In which areas of the vehicle is damage visible?",
    "question_field": "damage_zones",
    "category": "settlement_logistics",
    "triggers": {{
      "incident_type": ["all"]
    }},
    "targets": {{
      "fill_fields": ["damage_zones", "damage_extent"]
    }}
  }},
  {{
    "text": "Can our inspector access the vehicle today for an immediate assessment?",
    "question_field": "immediate_inspection_feasibility",
    "category": "settlement_logistics",
    "triggers": {{
        "incident_type": ["all"]
    }},
    "targets": {{
        "fill_fields": ["inspection_schedule", "claimant_availability"]
    }}
  }}
]
```

### Field Definitions
| Field | Description |
|---|---|
| `text` | The question. Max 20 words. Conversational. No brackets. |
| `question_field` | Snake_case field name this question primarily captures |
| `category` | Always `"settlement_logistics"` |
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
- [ ] Solution-focused, helpful phrasing — assessment language for damage, planning language for logistics
- [ ] Follows damage assessment → drivability → logistics → settlement → inspection/urgency progression

Generate exactly {num_questions} questions now.
