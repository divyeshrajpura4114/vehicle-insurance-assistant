#!/usr/bin/env python3

from typing import Dict, List, Optional, Tuple
import json
import io
import re
import os

from schemas.schema_corpus import SchemaCorpus

class TriggerTargetCheckAgent:
	def __init__(self, 
				llm,
				prompt_path: str = "prompts",
				in_file: str = "corpus.jsonl",
				out_file: str = "corpus_validated.jsonl",
			):

		self.llm = llm
		self.prompt_path = prompt_path
		self.in_file = in_file
		self.out_file = out_file

	def load_prompt(self, prompt_path: str) -> str:
		with open(prompt_path, "r", encoding="utf-8") as f_prompt:
			return f_prompt.read()

	def load_corpus(self) -> List[Dict]:
		corpus = []
		with io.open(self.in_file, "r", encoding="utf-8") as f_in:
			for line in f_in:
				corpus.append(json.loads(line.strip()))
		return corpus

	def validate_corpus(self, 
					   temperature: float = 0.7
					) -> Tuple[int, List[str]]:

		self.data = self.load_corpus()

		num_valid_questions = 0
		while num_valid_questions < self.schema_corpus.num_questions:
			try:
				prompt = self.load_prompt(self.prompt_path)
				prompt = prompt.format(num_questions = 10,
										incident_types = ", ".join(self.schema_corpus.domain_vocab.incident_types),
										damage_areas = ", ".join(self.schema_corpus.domain_vocab.damage_areas),
										road_types = ", ".join(self.schema_corpus.domain_vocab.road_types),
										document_types = ", ".join(self.schema_corpus.domain_vocab.document_types),
										coverage_flags = ", ".join(self.schema_corpus.domain_vocab.coverage_flags),
										past_questions = "\n".join(self.schema_corpus.questions),
										past_question_count = len(self.schema_corpus.questions),
									)

				response = self.llm.generate(prompt = prompt,
											temperature = temperature
										)
				
				response = self.clean_json(response)
				response = self.extract_json(response)
				valid_items = self.validate_json(response)
				questions = self.extract_questions(valid_items)
				self.update_schema(questions)
				cur_num_valid_questions = self.write_json(valid_items)
				num_valid_questions += cur_num_valid_questions
				self.schema_corpus.cur_index += cur_num_valid_questions

			except Exception as e:
				print(f"Error generating questions" + str(e))
