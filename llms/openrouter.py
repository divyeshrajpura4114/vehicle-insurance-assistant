from langchain_openai import ChatOpenAI

class OpenRouterLLM:
	def __init__(self,
				model: str, 
				api_key: str
			):
		self.model_name = model
		self.api_key = api_key
		
		self.llm = ChatOpenAI(
			model=model,
			openai_api_key=api_key,
			openai_api_base="https://openrouter.ai/api/v1"
		)

	def generate(self, 
				prompt: str,
				temperature: float = 0.7
			) -> str:
		try:
			self.llm.temperature = temperature
			
			response = self.llm.invoke(prompt)
			
			return response.content.strip()
		except Exception as e:
			print(f"Error calling OpenRouter API: {e}")
			return ""
