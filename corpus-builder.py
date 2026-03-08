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

from dotenv import load_dotenv
from datetime import datetime
from langchain_groq import ChatGroq

from llms.groq import GroqLLM
from agents.agent_corpus_builder import CorpusBuilderAgent
from schemas.schema_corpus import SchemaCorpus, DomainVocab

load_dotenv()

def add_common_args() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(description = "",
									formatter_class = argparse.ArgumentDefaultsHelpFormatter
								)

	parser.add_argument("--in-domain-vocab-file",
						type = str,
						dest = "in_domain_vocab_file",
						default = "resources/domain_vocabulary.json",
						required = False,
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

	parser.add_argument("--num-questions",
						type = int,
						dest = "num_questions",
						default = 1200,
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

	file_list = [ args.in_domain_vocab_file ]
	for file in file_list:
		if not os.path.exists(file):
			raise Exception("This script expects" + " " + file + " " + "to exist")

	out_data_dir = os.path.dirname(args.out_data_file)
	if out_data_dir != '' and not os.path.exists(out_data_dir):
		os.makedirs(out_data_dir)
	return args

def main() -> None:
	parser = add_common_args()
	args = parser.parse_args()
	check_args(args)

	try:
		num_questions_generated = 0
		categories2priority = {"safety_legal_blockers": 1,
								"fraud_consistency_checks": 2,
								"core_incident_facts": 3,
								"documentation_evidence": 4,
								"settlement_logistics": 5
							}
		categories = list(categories2priority.keys())
		num_samples_per_category = args.num_questions // len(categories)

		llm = GroqLLM(model = args.model_name,
							api_key = os.environ.get("GROQ_API_KEY"),
						)
		
		domain_vocab_dict = json.load(open(args.in_domain_vocab_file, "r"))
		domain_vocab = DomainVocab(incident_types = domain_vocab_dict.get("incident_types", []),
									damage_areas = domain_vocab_dict.get("damage_areas", []),
									road_types = domain_vocab_dict.get("damage_areas", []),
									document_types = domain_vocab_dict.get("damage_areas", []),
									coverage_flags = domain_vocab_dict.get("damage_areas", []),
								)
		
		
		for category in categories:
			schema_corpus = SchemaCorpus(num_questions = num_samples_per_category,
											domain_vocab = domain_vocab,
											questions = [],
											priority = categories2priority[category],
											start_index = num_questions_generated,
											cur_index = num_questions_generated
										)

			agent = CorpusBuilderAgent(llm = llm,
							  			schema_corpus = schema_corpus,
							  			prompt_path = os.path.join("prompts", f"prompt_{category}.md"),
										output_path = args.out_data_file,
									)
		
			agent.generate_corpus(temperature= args.temperature)
			num_questions_generated = schema_corpus.cur_index
 
	except Exception as e:
		print(f"Error during corpus generation: {e}")
		sys.exit()

if __name__ == "__main__":
	main()
