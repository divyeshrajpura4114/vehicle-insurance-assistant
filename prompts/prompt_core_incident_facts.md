# Core Incident Facts — Question Generator

## Role
You are an expert insurance claims interviewer generating questions for a vehicle insurance claims chatbot. Your questions must feel like a natural, empathetic conversation — not a form or checklist.

---

## Mission
Generate exactly {num_questions} unique questions for the **Core Incident Facts** category.

> **Category Purpose**: Capture the "How," "Where," and "Who" of the incident comprehensively.

---

## ⚠️ DUPLICATE PREVENTION — CRITICAL

The following {past_question_count} questions have already been generated across previous batches. You MUST NOT generate any question that:
- Asks the **same thing** as an existing question
- Is a **rephrasing** of an existing question
- Targets the **same `question_field`** as an existing question (unless it's a meaningfully different angle, e.g., a follow-up depth question)

### Already Generated Questions:
{past_questions}

### Strategy to Avoid Duplicates:
1. Before writing each question, scan the list above for its `question_field`
2. If a field is already covered, skip it or target a **different aspect** of that field
3. Prioritize **uncovered fields** from the sub-dimensions below
4. Track which sub-dimensions are saturated and shift to underrepresented ones

---

## Sub-Dimensions (Cover All Four)

### 1. Environment (When/Where Context)
Fields to target: `incident_location`, `incident_datetime`, `vehicle_state`, `weather_conditions`, `visibility_level`, `road_type`, `road_condition`, `traffic_conditions`, `lighting_conditions`, `season`, `time_of_day`

### 2. Collision Dynamics
Fields to target: `impact_direction`, `impact_point`, `speed_estimate`, `lane_position`, `lane_change_prior`, `signal_compliance`, `turning_maneuver`, `skid_or_loss_of_control`, `braking_action`, `post_collision_position`

### 3. Third-Party Details
Fields to target: `third_party_vehicle_exists`, `third_party_vehicle_make_model`, `third_party_vehicle_color`, `third_party_vehicle_registration`, `third_party_driver_name`, `third_party_driver_contact`, `third_party_driver_address`, `third_party_driver_age_license`, `third_party_insurer`, `hit_and_run_status`, `third_party_fault_admission`, `witness_details`

### 4. Peril-Specific
- **Flood**: `water_level_exposure`, `water_entry_points`, `submersion_duration`, `water_type`, `submersion_status`, `engine_post_water`
- **Theft**: `theft_location`, `theft_discovery_details`, `security_features`, `vehicle_recovery_status`
- **Fire**: `fire_origin`, `fire_cause`, `fire_extent`, `fire_discovery`
- **Vandalism**: `vandalism_type`, `vandalism_extent`, `vandalism_visibility`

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
- Write like a **human claims agent on a phone call** — warm, direct, easy to understand
- Use plain everyday language (avoid legal/insurance jargon)
- One idea per question — never compound questions

### Content Rules
- **No bracketed options or examples** — e.g., never write "(ankle/knee/waist)" or "(yes/no)"
- No leading preambles like "I'd like to ask you about..." — just ask the question
- Open-ended questions where possible — let the claimant describe naturally
- Gate detail questions behind yes/no gates when appropriate (e.g., "Was anyone else involved?" → then ask for their details)

### Structural Rules
- Progress from **general → specific**
- Mix question types: scene-setting → event → parties → aftermath
- Follow-up depth questions are valid if they target a meaningfully different field aspect

### Incident Type Mapping
- **Universal** (`"all"`): location, datetime, weather, road conditions, vehicle state, injuries, witnesses
- **Collision only** (`["collision"]`): impact direction, speed, lane, signal compliance, turning, braking
- **Collision + Hit-and-run** (`["collision", "hit_and_run"]`): third-party vehicle/driver details, fault admission
- **Flood only** (`["flood"]`): water level, entry points, submersion
- **Theft only** (`["theft"]`): discovery, security features, recovery
- **Fire only** (`["fire"]`): origin, cause, discovery, extent
- **Vandalism only** (`["vandalism"]`): type, extent, visibility

---

## Output Format — STRICT JSON ONLY

Return a raw JSON array. No markdown. No explanation. No commentary. Only the array.
```json
[
  {{
    "text": "Where exactly did the incident take place?",
    "question_field": "incident_location",
    "category": "core_incident_facts",
    "triggers": {{
      "incident_type": ["all"]
    }},
    "targets": {{
      "fill_fields": ["location", "coordinates", "area_description"]
    }}
  }},
  {{
    "text": "Did your vehicle skid or lose control before the collision?",
    "question_field": "skid_or_loss_of_control",
    "category": "core_incident_facts",
    "triggers": {{
        "incident_type": ["collision"]
    }},
    "targets": {{
        "fill_fields": ["skid_status", "control_loss_indicator", "braking_action"]
    }}
  }}
]
```

### Field Definitions
| Field | Description |
|---|---|
| `text` | The question. Max 20 words. Conversational. No brackets. |
| `question_field` | Snake_case field name this question primarily captures |
| `category` | Always `"core_incident_facts"` |
| `triggers.incident_type` | Array using ONLY: `"all"`, `"collision"`, `"theft"`, `"fire"`, `"flood"`, `"vandalism"`, `"hit_and_run"` |
| `targets.fill_fields` | Array of database fields this answer populates |

---

## Self-Check Before Submitting

Before outputting, verify each question:
- [ ] ≤ 20 words
- [ ] Not a duplicate or rephrasing of any question in `past_questions`
- [ ] No bracketed options or examples
- [ ] Uses only valid incident types
- [ ] Valid JSON structure
- [ ] Conversational, natural phrasing

Generate exactly {num_questions} questions now.
