#!/usr/bin/env python3

from typing import Dict, List, Optional, Tuple
import json
import io
import re
import os

from schemas.schema_corpus import SchemaCorpus

class CorpusBuilderAgent:
	def __init__(self, 
				llm,
				schema_corpus: SchemaCorpus,
				prompt_path: str = "prompts",
				output_path: str = "corpus.jsonl",
			):

		self.llm = llm
		self.schema_corpus = schema_corpus
		self.prompt_path = prompt_path
		self.output_path = output_path

	def load_prompt(self, prompt_path: str) -> str:
		with open(prompt_path, "r", encoding="utf-8") as f_prompt:
			return f_prompt.read()

	def clean_json(self, response: str) -> str:
		return response.strip().replace('\u00a0', ' ').replace('&quot;', '"').replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')

	def extract_json(self, response: str) -> str:
		match = re.search(r'```json\s*(\[.*?\])\s*```', response, re.DOTALL)
		if match:
			return match.group(1)
		match = re.search(r'(\[.*\])', response, re.DOTALL)
		if match:
			return match.group(1)
		match = re.search(r'(\{.*\})', response, re.DOTALL)
		if match:
			return "[" + match.group(1) + "]"
		return "[]"

	def validate_json(self, response: str) -> List[Dict]:
		try:
			json_array = json.loads(response)
			if not isinstance(json_array, list):
				json_array = [json_array]
			
			valid_items = []
			for item in json_array:
				required_fields = ["text", "question_field", "category", "triggers", "targets"]
				if all(field in item for field in required_fields):
					valid_items.append(item)
			return valid_items
		except:
			return []

	def write_json(self, json_array: List[Dict]) -> int:
		key_order = ["id", "priority", "text", "question_field", "category", "triggers", "targets"]
		num_written = 0
		for json_obj in json_array:
			json_obj["id"] = f"Q{self.schema_corpus.cur_index + num_written + 1:04d}"
			json_obj["priority"] = self.schema_corpus.priority
			json_obj = {key: json_obj[key] for key in key_order}
			with io.open(self.output_path, "a", encoding="utf-8") as f_out:
				f_out.write(json.dumps(json_obj) + "\n")
			num_written += 1
		return num_written

	def extract_questions(self, json_array: List[Dict]) -> List[str]:
		questions = []
		for item in json_array:
			questions.append(item["text"])
		return questions

	def update_schema(self, questions: List[str]) -> None:
		self.schema_corpus.questions.extend(questions)

	def generate_corpus(self, 
					   temperature: float = 0.7
					) -> Tuple[int, List[str]]:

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
