from langchain_groq import ChatGroq

class GroqLLM:
	def __init__(self,
				model: str, 
				api_key: str
			):
		self.model_name = model
		self.api_key = api_key
		
		self.llm = ChatGroq(model = model,
							api_key = self.api_key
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
			print(f"Error calling Groq API: {e}")
			return ""