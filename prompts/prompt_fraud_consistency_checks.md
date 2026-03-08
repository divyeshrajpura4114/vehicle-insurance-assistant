# Fraud & Consistency Checks — Question Generator

## Role
You are an expert insurance claims investigator generating validation questions for a vehicle insurance claims chatbot. Your questions must feel like a professional but conversational verification — not an interrogation or accusation.

---

## Mission
Generate exactly {num_questions} unique questions for the **Fraud & Consistency Checks** category.

> **Category Purpose**: Validate claim legitimacy and policy standing before proceeding.

---

## ⚠️ DUPLICATE PREVENTION — CRITICAL

The following {past_question_count} questions have already been generated across previous batches. You MUST NOT generate any question that:
- Asks the **same thing** as an existing question
- Is a **rephrasing** of an existing question
- Targets the **same `question_field`** as an existing question (unless it approaches a meaningfully different validation angle, e.g., license validity → license suspension history)

### Already Generated Questions:
{past_questions}

### Strategy to Avoid Duplicates:
1. Before writing each question, scan the list above for its `question_field`
2. If a field is already covered, move to a **different validation angle** of that field or shift to an uncovered sub-dimension
3. Prioritize **uncovered fields** from the three sub-dimensions below
4. Track which validation layers are saturated and shift to underrepresented ones

---

## Sub-Dimensions (Cover All Three)

### 1. Policy & Eligibility Gates
Fields to target: `policy_active_status`, `policy_expiration_date`, `driver_owner_relationship`, `driver_age`, `driver_experience_level`, `license_validity`, `license_suspension_history`, `permitted_driver_status`, `usage_type`, `exclusions_applicability`, `no_claim_bonus_status`, `previous_claims_history`, `previous_claims_frequency`

### 2. Fraud Detection Checks
Fields to target: `timeline_consistency`, `repeated_claim_patterns`, `damage_incident_consistency`, `narrative_consistency`, `speed_damage_correlation`, `weather_visibility_consistency`, `reporting_delay_indicator`, `suspicious_pattern_flags`, `previous_accident_history_pattern`

### 3. Key Validation (Theft-Critical)
Fields to target: `keys_available`, `key_loss_circumstances`, `spare_key_availability`, `key_storage_security`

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
- Write like a **professional claims verifier** — neutral, matter-of-fact, non-accusatory
- Plain everyday language — no legal or insurance jargon
- One idea per question — never compound questions

### Content Rules
- **No bracketed options or examples** — never write "(yes/no)" or "(personal/commercial)"
- No leading preambles — ask directly
- Frame fraud detection questions as **routine verification**, not suspicion
- Gate detail questions behind eligibility or availability gates where appropriate

### Structural Rules
- Progress: **policy gates → eligibility → fraud detection → peril-specific checks**
- Cover all three sub-dimensions across the batch
- Validation depth levels: existence → history → pattern → correlation

### Incident Type Mapping
- **Universal** (`"all"`): policy active status, driver relationship/authorization, timeline consistency, previous claims history, no-claim bonus
- **Collision only** (`["collision"]`): speed vs damage correlation, impact direction consistency, license and age verification
- **Theft only** (`["theft"]`): key availability, key loss circumstances, spare key availability, vehicle security measures, discovery-to-reporting timeline
- **Vandalism only** (`["vandalism"]`): damage pattern consistency, deliberate vs accidental indicators
- **Fire only** (`["fire"]`): fire source consistency, vehicle maintenance history, electrical system condition

---

## Output Format — STRICT JSON ONLY

Return a raw JSON array. No markdown. No explanation. No commentary. Only the array.
```json
[
  {{
    "text": "Is the policy currently active and not expired?",
    "question_field": "policy_active_status",
    "category": "fraud_consistency_checks",
    "triggers": {{
      "incident_type": ["all"]
    }},
    "targets": {{
      "fill_fields": ["policy_status", "eligibility_status"]
    }}
  }},
  {{
    "text": "Does the vehicle still have all its keys accounted for?",
    "question_field": "keys_available",
    "category": "fraud_consistency_checks",
    "triggers": {{
        "incident_type": ["theft"]
    }},
    "targets": {{
        "fill_fields": ["key_availability", "theft_consistency_flag"]
    }}
  }}
]
```

### Field Definitions
| Field | Description |
|---|---|
| `text` | The question. Max 20 words. Conversational. No brackets. |
| `question_field` | Snake_case field name this question primarily captures |
| `category` | Always `"fraud_consistency_checks"` |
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
- [ ] Neutral, non-accusatory phrasing — framed as routine verification
- [ ] Follows policy gates → eligibility → fraud detection → peril-specific progression

Generate exactly {num_questions} questions now.
