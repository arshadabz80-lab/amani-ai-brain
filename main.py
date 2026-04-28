from fastapi import FastAPI
from pydantic import BaseModel
import os
from openai import OpenAI

app = FastAPI()

# Railway will safely inject your API key here
client = OpenAI(api_key=os.environ.get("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"))

# Define what data PHP will send us
class ChatRequest(BaseModel):
    phone: str
    message: str
    history: str  
    services: str 
    training_rules: str

@app.post("/chat")
async def process_chat(request: ChatRequest):
    # 1. THE GENERATOR (Your exact logic, moved to Python)
    system_instruction = f"""You are a STRICT data extraction router for Amani Travel and Tourism.
    Valid Services: [{request.services}].
    {request.training_rules}
    
    CRITICAL RULE - THE TRANSCRIPT METHOD:
    Combine all clues the customer has given across their ENTIRE history.
    
    REQUIRED DATA TO EXTRACT:
    1. SERVICE
    2. DESTINATION/ROUTE
    3. DATES (If they say 'any date', 'flexible', etc., treat as PROVIDED)
    
    Output exactly: ASSIGN: [Exact Service] | DEST: [Route or None] | LANG: Unknown
    Or CHAT: [Question]
    Or FAQ: [Answer]
    """
    
    user_instruction = f"""CHAT TRANSCRIPT (Read top to bottom):
    ------------------
    {request.history}
    ------------------
    Based on the ENTIRE transcript, output ONLY the CHAT, FAQ, or ASSIGN command."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_instruction}
            ],
            temperature=0.0
        )
        
        raw_ai_reply = response.choices[0].message.content.strip()
        raw_ai_reply = raw_ai_reply.replace('**', '').replace('`', '')
        
        return {"reply": raw_ai_reply}
        
    except Exception as e:
        # Emergency Fallback
        return {"reply": "CHAT: Are you looking for a Flight Ticket, a Tour Package, or a Visa?", "error": str(e)}

@app.get("/")
def health_check():
    return {"status": "🧠 AI Brain is running perfectly on Railway!"}
