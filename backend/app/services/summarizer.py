from openai import OpenAI
import os
from dotenv import load_dotenv
from ..models import SummaryType

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MODEL = "gpt-4o-mini" # Cost effective

PROMPTS = {
    SummaryType.SHORT: "Summarize the following text in 2-3 concise sentences.",
    SummaryType.MEDIUM: "Provide a structured summary of the following text with key points and a brief conclusion.",
    SummaryType.LONG: "Provide a detailed comprehensive summary of the following text, including all major arguments, examples, and a conclusion. Use markdown formatting."
}

def summarize_text(text: str, summary_type: SummaryType = SummaryType.SHORT) -> str:
    """
    Summarizes text using OpenAI LLM.
    """
    system_prompt = "You are a helpful assistant that summarizes content accurately."
    user_prompt = f"{PROMPTS[summary_type]}\n\nText:\n{text}"
    
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.5
    )
    
    return response.choices[0].message.content

def summarize_chunks(chunks: list[str], summary_type: SummaryType) -> str:
    """
    Summarizes a list of chunks. For now, we'll just concatenate and summarize if it fits context.
    If too large, we might need map-reduce (not implemented for MVP).
    """
    # Simple concatenation for MVP. 
    # TODO: Implement map-reduce for very long content.
    full_text = "\n".join(chunks)
    
    # Truncate if too long (rough check)
    # GPT-4o-mini has 128k context, so we are likely fine for most videos.
    return summarize_text(full_text, summary_type)
