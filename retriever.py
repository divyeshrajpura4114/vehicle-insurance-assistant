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

from datetime import datetime

from utils import category_subdimensions, category_priority_map

def add_common_args() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(description = "",
									formatter_class = argparse.ArgumentDefaultsHelpFormatter
								)

	parser.add_argument("--in-claim-state-file",
						type = str,
						dest = "in_claim_state_file",
						default = "resources/claim_state_schema.json",
						required = True,
						help = ""
					)

	parser.add_argument("--in-corpus-file",
						type = str,
						dest = "in_corpus_file",
						default = None,
						required = True,
						help = ""
					)

	parser.add_argument("--out-retrieval-file",
						type = str,
						dest = "out_retrieval_file",
						default = "retrieval_output_schema.json",
						required = False,
						help = ""
					)
	return parser

def check_args(args: argparse.Namespace) -> argparse.Namespace:
	dir_list = []
	for dir in dir_list:
		if not os.path.exists(dir):
			raise Exception("This script expects" + " " + dir + " " + "to exist")

	file_list = [ args.in_claim_state_file, args.in_corpus_file ]
	for file in file_list:
		if not os.path.exists(file):
			raise Exception("This script expects" + " " + file + " " + "to exist")

	out_data_dir = os.path.dirname(args.out_retrieval_file)
	if out_data_dir != '' and not os.path.exists(out_data_dir):
		os.makedirs(out_data_dir)
	return args

class Retriever:
	def __init__(self,
				 in_corpus_file: str = None,
				):
		self.in_corpus_file = in_corpus_file

		self.corpus = self.load_corpus(in_corpus_file, is_valid=True)

		self.category_subdimensions = category_subdimensions
		self.category_priority_map = category_priority_map
		
		self.weights = {"priority": 3,
						"relevance": 2,
						"gap_fill": 1
					}

	def load_corpus(self, in_file, is_valid: bool = True) -> List[Dict]:
		corpus = []
		with io.open(in_file, "r", encoding="utf-8") as f_in:
			for line in f_in:
				json_obj = json.loads(line.strip())
				if json_obj.get("is_valid") == is_valid:
					corpus.append(json_obj)
		return corpus

	def load_claim_state(self, in_file) -> Dict:
		with io.open(in_file, "r", encoding="utf-8") as f:
			return json.load(f)

	def filter_incident_type(self,
						claim_state: Dict,
						corpus: List[Dict]
						) -> List[Dict]:
		corpus_filter = []
		category = claim_state.get("category")
		for sample in corpus:
			incident_types = sample.get("triggers", {}).get("incident_type", [])
			if "all" in incident_types:
				corpus_filter.append(sample)
			elif category and category in incident_types:
				corpus_filter.append(sample)
		return corpus_filter

	def filter_answered_ids(self,
						claim_state: Dict,
						corpus: List[Dict]
						) -> List[Dict]:
		corpus_filter = []
		answered_ids = set(claim_state.get("answered_question_ids", []))
		for sample in corpus:
			if sample.get("id") not in answered_ids:
				corpus_filter.append(sample)
		return corpus_filter

	def filter_already_extracted_categories(self,
						claim_state: Dict,
						corpus: List[Dict]
						) -> List[Dict]:
		corpus_filter = []
		already_extracted = set(claim_state.get("already_extracted_categories", []))
		for sample in corpus:
			if sample.get("question_field") not in already_extracted:
				corpus_filter.append(sample)
		return corpus_filter

	def filtering(self,
					claim_state: Dict,
					corpus: List[Dict]
				) -> List[Dict]:
		corpus = self.filter_incident_type(claim_state, corpus)
		corpus = self.filter_answered_ids(claim_state, corpus)
		corpus = self.filter_already_extracted_categories(claim_state, corpus)
		return corpus

	def _get_known_fields(self,
							claim_state: Dict
						) -> set:
		known = set()
		for key, value in claim_state.items():
			if value is None:
				continue
			if isinstance(value, list) and len(value) == 0:
				continue
			if isinstance(value, dict) and all(v is None for v in value.values()):
				continue
			known.add(key)
		return known

	def scoring(self,
			 	claim_state: Dict,
				question: Dict,
			) -> float:
		score_dict = {"priority": 0.0, "relevance": 0.0, "gap_fill": 0.0}

		priority = self.category_priority_map.get(question.get("category"), 5)
		score_dict["priority"] = (6 - priority) / 5.0

		incident_types = question.get("triggers", {}).get("incident_type", [])
		if not incident_types or not claim_state.get("category"):
			score_dict["relevance"] = 0.0
		elif "all" in incident_types:
			score_dict["relevance"] = 0.3
		elif claim_state.get("category") in incident_types:
			if len(incident_types) == 1:
				score_dict["relevance"] = 1.0
			else:
				score_dict["relevance"] = 0.7

		known_fields = self._get_known_fields(claim_state)

		fill_fields = question.get("targets", {}).get("fill_fields", [])
		if fill_fields:
			missing_count = sum(1 for f in fill_fields if f not in known_fields)
			score_dict["gap_fill"] = missing_count / len(fill_fields)

		print(score_dict)
		return score_dict

	def ranking(self,
				claim_state: Dict,
				corpus: List[Dict],
			) -> Tuple[Optional[Dict], List[Dict]]:

		if not corpus:
			return None, []

		corpus_scored = []
		for sample in corpus:
			scores = self.scoring(claim_state, sample)
			scores = {k: round(self.weights[k] * v,2) for k, v in scores.items()}
			total_score = sum(scores.values())
			corpus_scored.append((total_score, scores, sample))

		corpus_scored.sort(key=lambda x: (-x[0], x[2]["id"]))

		best_question = corpus_scored[0][2] if corpus_scored else None
		best_question["score_breakdown"] = corpus_scored[0][1]
		return best_question

	def retrieve(self,
				in_claim_state_file: str
			) -> Dict:
		try:
			claim_state = self.load_claim_state(in_claim_state_file)

			corpus = self.filtering(claim_state, self.corpus)

			selected = self.ranking(claim_state, corpus)

			return selected
		except Exception as e:
			traceback.print_exc()
			return None

def main() -> None:
	parser = add_common_args()
	args = parser.parse_args()
	check_args(args)

	retriever = Retriever(in_corpus_file = args.in_corpus_file)
	output = retriever.retrieve(in_claim_state_file = args.in_claim_state_file)

	with io.open(args.out_retrieval_file, "w", encoding="utf-8") as f_out:
		f_out.write(json.dumps(output, indent=2, ensure_ascii=False))

if __name__ == "__main__":
	main()