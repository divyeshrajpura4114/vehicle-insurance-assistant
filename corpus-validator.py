#!/usr/bin/env python3

from asyncio.log import logger
import os
import io
import re
import sys
import csv
import yaml
import json
import time
import gzip
import copy
import tqdm
import shutil
import urllib
import string
import random
import requests
import argparse
import itertools
import functools
import traceback
import subprocess
import collections
import multiprocessing as mp
from typing import Any, Union, Optional, Literal, List, Tuple, Dict, Set, Generator, Iterable, Iterator

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from utils import category_priority_map, category_subdimensions, incident_types, red_flag_fields

def add_common_args() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(description = "",
									formatter_class = argparse.ArgumentDefaultsHelpFormatter
								)

	parser.add_argument("--in-data-file",
						type = str,
						dest = "in_data_file",
						default = None,
						required = True,
						help = ""
					)

	parser.add_argument("--llm-provider",
						type = str,
						dest = "llm_provider",
						default = "groq",
						required = False,
						choices = ["groq"],
						help = ""
					)

	parser.add_argument("--model-name",
						type = str,
						dest = "model_name",
						default = "openai/gpt-oss-20b",
						required = False,
						help = ""
					)

	parser.add_argument("--temperature",
						type = float,
						dest = "temperature",
						default = 0.7,
						required = False,
						help = ""
					)

	parser.add_argument("--out-data-file",
						type = str,
						dest = "out_data_file",
						default = "corpus.jsonl",
						required = False,
						help = ""
					)
	return parser

def check_args(args: argparse.Namespace) -> argparse.Namespace:
	dir_list = []
	for dir in dir_list:
		if not os.path.exists(dir):
			raise Exception("This script expects" + " " + dir + " " + "to exist")

	file_list = [ args.in_data_file ]
	for file in file_list:
		if not os.path.exists(file):
			raise Exception("This script expects" + " " + file + " " + "to exist")

	out_data_dir = os.path.dirname(args.out_data_file)
	if out_data_dir != '' and not os.path.exists(out_data_dir):
		os.makedirs(out_data_dir)
	return args

class CorpusValidator:
	def __init__(self,
			 	llm_provider: str = "groq",
				model_name: str = "openai/gpt-oss-20b",
				temperature: float = 0.7
			):
		self.llm_provider = llm_provider
		self.model_name = model_name
		self.temperature = temperature

		self.max_question_words = 30
		self.required_keys = [ "id", "text", "question_field", "category", "priority", "triggers", "targets" ]
		self.categories = list(category_subdimensions.keys())
		self.incident_types = incident_types
		self.red_flag_fields = red_flag_fields
		self.category_priority_map = category_priority_map

		self.category_coverage_map = {"safety_legal_blockers": 30,
										"fraud_consistency_checks": 30,
										"core_incident_facts": 30,
										"documentation_evidence": 30,
										"settlement_logistics": 30,
									}

	def load_corpus(self, in_file) -> List[Dict]:
		corpus = []
		with io.open(in_file, "r", encoding="utf-8") as f_in:
			for line in f_in:
				corpus.append(json.loads(line.strip()))
		return corpus

	def add_fields(self, corpus) -> List[Dict]:
		for sample in corpus:
			sample["is_valid"] = None
			sample["rejection_by"] = None
			sample["rejection_code"] = None
			sample["rejection_reason"] = None
		return corpus

	def write_corpus(self,
					corpus: List[Dict],
					out_file
				) -> int:
		key_order = ["id", "priority", "text", "question_field", "category", "triggers", "targets", "is_valid", "rejection_by", "rejection_code", "rejection_reason"]
		for sample in corpus:
			sample = {key: sample[key] for key in key_order}
			with io.open(out_file, "a", encoding="utf-8") as f_out:
				f_out.write(json.dumps(sample) + "\n")

	def validate_keys(self,
						corpus: List[Dict]
					) -> List[Dict]:
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				for key in self.required_keys:
					if key not in corpus[i]:
						corpus[i]["is_valid"] = False
						corpus[i]["rejection_by"] = "validate_required_keys"
						corpus[i]["rejection_code"] = "SCHEMA_MISSING_KEY"
						corpus[i]["rejection_reason"] = f"Required key '{key}' is absent."
		return corpus

	def validate_ids(self,
					corpus: List[Dict]
				) -> List[Dict]:
		seen_ids = []
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				qid = corpus[i]["id"]
				if not isinstance(qid, str) or not qid.strip():
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_ids"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_ID"
					corpus[i]["rejection_reason"] = f"'id' must be a non-empty string, got: {repr(qid)}"
				elif qid in seen_ids:
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_ids"
					corpus[i]["rejection_code"] = "SCHEMA_DUPLICATE_ID"
					corpus[i]["rejection_reason"] = f"Duplicate 'id' '{qid}' already seen in corpus."
				else:
					seen_ids.append(qid)
		return corpus

	def validate_text(self,
					corpus: List[Dict]
				) -> List[Dict]:
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				if not isinstance(corpus[i]["text"], str) or not corpus[i]["text"].strip():
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_text"
					corpus[i]["rejection_code"] = "SCHEMA_EMPTYT_TEXT"
					corpus[i]["rejection_reason"] = "'text' must be a non-empty string."
				elif len(corpus[i]["text"].split()) > self.max_question_words:
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_text"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_TEXT"
					corpus[i]["rejection_reason"] = f"'text' has {len(corpus[i]['text'].split())} words; maximum is {self.max_question_words}."
		return corpus

	def validate_questions(self,
								corpus: List[Dict]
							) -> List[Dict]:
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				if not isinstance(corpus[i]["question_field"], str) or not corpus[i]["question_field"].strip():
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_questions"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_QUESTION"
					corpus[i]["rejection_reason"] = "'question_field' must be a non-empty string."
				elif not re.match(r"^[a-z][a-z0-9_]*$", corpus[i]["question_field"]):
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_questions"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_QUESTION"
					corpus[i]["rejection_reason"] = f"'question_field' must be snake_case. Got: '{corpus[i]['question_field']}'"
		return corpus

	def validate_categories(self,
						corpus: List[Dict]
					) -> List[Dict]:
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				if corpus[i]["category"] not in self.categories:
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_categories"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_CATEGORY"
					corpus[i]["rejection_reason"] = f"'category' '{corpus[i]['category']}' is not valid. Must be one of: {sorted(self.categories)}"
		return corpus

	def validate_priorities(self,
						corpus: List[Dict]
					) -> List[Dict]:
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				if not isinstance(corpus[i]["priority"], int) or isinstance(corpus[i]["priority"], bool):
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_priorities"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_PRIORITY"
					corpus[i]["rejection_reason"] = f"'priority' must be an integer (1-5), got: {repr(corpus[i]['priority'])}"
				elif not (1 <= corpus[i]["priority"] <= 5):
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_priorities"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_PRIORITY"
					corpus[i]["rejection_reason"] = f"'priority' must be between 1 and 5, got: {corpus[i]['priority']}"
				elif corpus[i]["priority"] != self.category_priority_map.get(corpus[i]["category"]):
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_priorities"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_PRIORITY"
					corpus[i]["rejection_reason"] = f"'priority' {corpus[i]['priority']} does not match expected {self.category_priority_map.get(corpus[i]['category'])} for category '{corpus[i]['category']}'."
		return corpus

	def validate_triggers(self,
							corpus: List[Dict]
						) -> List[Dict]:
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				if not isinstance(corpus[i]["triggers"], dict):
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_triggers"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_TRIGGERS"
					corpus[i]["rejection_reason"] = "'triggers' must be a dict/object."
				elif not isinstance(corpus[i]["triggers"].get("incident_type"), list):
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_triggers"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_TRIGGERS"
					corpus[i]["rejection_reason"] = "'triggers.incident_type' must be an array."
				elif len(corpus[i]["triggers"]["incident_type"]) == 0:
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_triggers"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_TRIGGERS"
					corpus[i]["rejection_reason"] = "'triggers.incident_type' must not be empty."
				elif [t for t in corpus[i]["triggers"]["incident_type"] if t not in self.incident_types]:
					invalid_types = [t for t in corpus[i]["triggers"]["incident_type"] if t not in self.incident_types]
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_triggers"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_TRIGGER_TYPE"
					corpus[i]["rejection_reason"] = f"Invalid incident_type value(s): {invalid_types}. Allowed: {sorted(self.incident_types)}"
		return corpus

	def validate_targets(self,
						corpus: List[Dict]
					) -> List[Dict]:
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				if not isinstance(corpus[i]["targets"], dict):
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_targets"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_TARGETS"
					corpus[i]["rejection_reason"] = "'targets' must be a dict/object."
				elif not isinstance(corpus[i]["targets"].get("fill_fields"), list):
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_targets"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_TARGETS"
					corpus[i]["rejection_reason"] = "'targets.fill_fields' must be an array."
				elif len(corpus[i]["targets"]["fill_fields"]) == 0:
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "validate_targets"
					corpus[i]["rejection_code"] = "SCHEMA_INVALID_TARGETS"
					corpus[i]["rejection_reason"] = "'targets.fill_fields' must not be empty."
		return corpus

	def check_category_coverage(self,
						corpus: List[Dict]
					) -> Dict[str, Any]:
		category_count_map = { category: 0 for category in self.categories}
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				category = corpus[i]["category"]
				category_count_map[category] += 1

		category_coverage_validation_map = {}
		for category in self.categories:
			actual = category_count_map[category]
			required = self.category_coverage_map[category]
			category_coverage_validation_map[category] = { "actual": actual,
															"required": required,
															"meets_minimum": actual >= required,
															"shortfall": max(0, required - actual),
														}
		return category_coverage_validation_map

	def check_red_flag_coverage(self,
						corpus: List[Dict]
					) -> Dict[str, Any]:
		red_flag_count_map = {field: 0 for field in self.red_flag_fields}
		red_flag_validation_map = {field: True for field in self.red_flag_fields}
		total_fraud = 0

		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				if corpus[i]["category"] == "fraud_consistency_checks":
					total_fraud += 1

					if corpus[i]["question_field"] in self.red_flag_fields:
						red_flag_count_map[corpus[i]["question_field"]] += 1

					# for field in corpus[i]["targets"].get("fill_fields", []):
					# 	if field in self.red_flag_fields:
					# 		red_flag_count_map[field] += 1

		for field in self.red_flag_fields:
			if red_flag_count_map[field] < 1:
				red_flag_validation_map[field] = False

		total_red_flag = sum(1 for count in red_flag_count_map.values() if count > 0)
		percentage = round(total_red_flag / total_fraud * 100, 1) if total_fraud > 0 else 0.0

		return {
			"total_fraud_questions": total_fraud,
			"total_red_flag_hits": total_red_flag,
			"red_flag_percentage": percentage,
			"meets_minimum": all(red_flag_validation_map.values()),
			"red_flag_count_map": red_flag_count_map,
			"red_flag_validation_map": red_flag_validation_map,
		}

	# def generate_report(self,
	# 					corpus: List[Dict],
	# 					out_report_file: str,
	# 				) -> None:

	# 	total = len(corpus)
	# 	passed = [s for s in corpus if s["is_valid"] == True]
	# 	rejected = [s for s in corpus if s["is_valid"] == False]

	# 	category_coverage_validation_map = self.check_category_coverage(corpus)
	# 	red_flag_coverage_validation_map = self.check_red_flag_coverage(corpus)

	# 	# --- Rejection breakdown per stage ----------------------------------
	# 	rejection_breakdown: Dict[str, int] = {}
	# 	rejection_by_stage: Dict[str, int] = {}

	# 	for sample in rejected:
	# 		code = sample.get("rejection_code", "UNKNOWN")
	# 		stage = sample.get("rejection_by", "unknown")
	# 		rejection_breakdown[code] = rejection_breakdown.get(code, 0) + 1
	# 		rejection_by_stage[stage] = rejection_by_stage.get(stage, 0) + 1

	# 	# --- Category distribution of valid questions -----------------------
	# 	category_counts: Dict[str, int] = {}
	# 	for sample in passed:
	# 		cat = sample.get("category", "unknown")
	# 		category_counts[cat] = category_counts.get(cat, 0) + 1

	# 	# --- Incident type distribution of valid questions ------------------
	# 	incident_type_counts: Dict[str, int] = {}
	# 	for sample in passed:
	# 		for t in sample.get("triggers", {}).get("incident_type", []):
	# 			incident_type_counts[t] = incident_type_counts.get(t, 0) + 1

	# 	# --- Sub-dimension gap summary --------------------------------------
	# 	gap_flags = []
	# 	for category, subdimensions in subdimension_coverage.items():
	# 		for subdimension, stats in subdimensions.items():
	# 			if stats["coverage_gap"]:
	# 				gap_flags.append({
	# 					"flag_code": "COVERAGE_GAP",
	# 					"category": category,
	# 					"subdimension": subdimension,
	# 					"message": f"No valid questions found for sub-dimension '{subdimension}' in '{category}'.",
	# 					"action": f"Generate questions targeting: {stats['missing_fields'][:5]}",
	# 				})

	# 	# --- Assemble final report ------------------------------------------
	# 	report = {
	# 		"run_timestamp": datetime.utcnow().isoformat() + "Z",
	# 		"pipeline_summary": {
	# 			"input_total": total,
	# 			"passed": len(passed),
	# 			"rejected": len(rejected),
	# 			"pass_rate": f"{len(passed) / total * 100:.1f}%" if total > 0 else "0%",
	# 		},
	# 		"rejection_by_stage": dict(sorted(rejection_by_stage.items())),
	# 		"rejection_by_code": dict(sorted(rejection_breakdown.items())),
	# 		"category_distribution": dict(sorted(category_counts.items())),
	# 		"incident_type_distribution": dict(sorted(incident_type_counts.items())),
	# 		"coverage_report": {
	# 			"subdimension_gaps": gap_flags,
	# 			"red_flag_coverage": red_flag_coverage_validation_map,
	# 		},
	# 	}

	# 	with io.open(out_report_file, "w", encoding="utf-8") as f_out:
	# 		f_out.write(json.dumps(report, indent=2, ensure_ascii=False))

	# 	print(f"\n{'='*55}")
	# 	print(f"VALIDATION COMPLETE")
	# 	print(f"{'='*55}")
	# 	print(f"Input total : {total}")
	# 	print(f"Passed : {len(passed)}")
	# 	print(f"Rejected : {len(rejected)}")
	# 	print(f"Pass rate : {report['pipeline_summary']['pass_rate']}")
	# 	print(f"\n Rejection breakdown:")
	# 	for code, count in report["rejection_by_code"].items():
	# 		print(f"{code:<45} {count}")
	# 	print(f"\n Sub-dimension gaps: {len(gap_flags)}")
	# 	for gap in gap_flags:
	# 		print(f"[{gap['category']}] {gap['subdimension']}")
	# 	print(f"\n Red flag coverage : {['red_flag_percentage']}% ({red_flag_coverage['red_flag_questions']} questions)")
	# 	print(f"{'='*55}\n")

	def validate_schema(self,
						corpus: List[Dict]
					) -> List[Dict]:
		corpus = self.validate_ids(corpus)
		corpus = self.validate_keys(corpus)
		corpus = self.validate_questions(corpus)
		corpus = self.validate_categories(corpus)
		corpus = self.validate_priorities(corpus)
		corpus = self.validate_text(corpus)
		corpus = self.validate_targets(corpus)
		corpus = self.validate_triggers(corpus)
		return corpus

	def deduplicate_exact(self, 
							corpus: List[Dict]
						) -> List[Dict]:
		unique_text = []
		for i in range(len(corpus)):
			if corpus[i]["is_valid"] == True or corpus[i]["is_valid"] == None:
				text = corpus[i]["text"].lower()
				if text in unique_text:
					corpus[i]["is_valid"] = False
					corpus[i]["rejection_by"] = "dedup_exact"
					corpus[i]["rejection_code"] = "DEDUPLICATE_EXACT"
					corpus[i]["rejection_reason"] = "Exact Match found in corpus"
				else:				
					unique_text.append(text)
		return corpus

	def deduplicate_semantic(self,
							corpus: List[Dict],
							threshold: float = 0.92
						) -> List[Dict]:
		model = SentenceTransformer("all-MiniLM-L6-v2")
		
		texts = [ sample["text"] for sample in corpus ]

		embeddings = model.encode(texts,
									batch_size = 64,
									show_progress_bar = True
								)
		sim_matrix = cosine_similarity(embeddings)

		for i in range(len(corpus)):
			for j in range(i + 1, len(corpus)):
				if corpus[j]["is_valid"] == True or corpus[j]["is_valid"] == None:
					if sim_matrix[i][j] >= threshold:
						corpus[j]["is_valid"] = False
						corpus[j]["rejection_by"] = "dedup_semantic"
						corpus[j]["rejection_code"] = "DEDUPLICATE_SEMANTIC"
						corpus[j]["rejection_reason"] = f"Semantic similarity {sim_matrix[i][j]:.2f} {corpus[i]['id']}: '{corpus[i]['text']}'"
		return corpus

	def process_corpus(self, in_file,
						out_file):
		try:
			corpus = self.load_corpus(in_file)
			corpus = self.add_fields(corpus)
			corpus = self.validate_schema(corpus)
			corpus = self.deduplicate_exact(corpus)
			corpus = self.deduplicate_semantic(corpus)
			
			for i in range(len(corpus)):
				if corpus[i]["is_valid"] == None:
					corpus[i]["is_valid"] = True
			
			self.write_corpus(corpus, out_file)

		except Exception as e:
			print(f"Error during corpus generation: {e}")
			sys.exit()

def main() -> None:
	parser = add_common_args()
	args = parser.parse_args()
	check_args(args)

	corpus_validator = CorpusValidator(llm_provider = args.llm_provider,
										model_name = args.model_name,
										temperature = args.temperature
									)
	corpus_validator.process_corpus(in_file = args.in_data_file,
									out_file = args.out_data_file
								)

if __name__ == "__main__":
	main()
