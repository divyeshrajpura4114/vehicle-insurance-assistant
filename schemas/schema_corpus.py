#!/usr/bin/env python3
from typing import Dict, List
from dataclasses import dataclass, asdict

@dataclass
class DomainVocab:
    incident_types: List[str]
    damage_areas: List[str]
    road_types: List[str]
    document_types: List[str]
    coverage_flags: List[str]

@dataclass
class SchemaCorpus:
    num_questions: int
    domain_vocab: DomainVocab
    questions: Dict[str, List[str]]
    priority: int
    start_index: int = 0
    cur_index: int = 0

    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SchemaCorpus':
        vocab = DomainVocab(**data['domain_vocab'])
        return cls(
            num_questions=data['num_questions'],
            categories=data['categories'],
            domain_vocab=vocab,
            questions=data['questions'],
            priority=data['priority'],
            start_index=data['start_index'],
            cur_index=data['cur_index']
        )