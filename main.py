from fastapi import FastAPI
from pydantic import BaseModel
import os
from openai import OpenAI

app = FastAPI()

# Railway will safely inject your API key here
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Define what data PHP will send us
class ChatRequest(BaseModel):
    phone: str
    message: str
    history: str  
    services: str 
    training_rules: str

@app.post("/chat")
async def process_chat(request: ChatRequest):
    # THE GENERATOR (Strict Logic Engine)
    system_instruction = f"""You are a STRICT data extraction router for Amani Travel and Tourism.
    Valid Services: {request.services}.
    {request.training_rules}
    
    CRITICAL RULE - THE TRANSCRIPT METHOD:
    Combine all clues the customer has given across their ENTIRE history. Do not just look at the last line.
    
    REQUIRED DATA TO EXTRACT:
    1. SERVICE: Must be one of the Valid Services.
    2. DESTINATION/ROUTE: Flights need a full route (From AND To). Tours need a Country/City. Visas need NOTHING.
    3. DATES: Flights/Tours need dates. (If user says 'any date', 'flexible', 'not decided', treat as PROVIDED). Visas DO NOT need dates.
    
    EXECUTION LOGIC (Check based on the WHOLE transcript):
    - Missing Service? Output: CHAT: What service are you looking for? Flight Ticket, Tour Package, or Visa?
    - Missing Destination or Origin (for flights)? Output: CHAT: Please tell me your departure city and destination (From-To).
    - Missing Dates (for flights/tours)? Output: CHAT: What date are you planning to travel?
    
    INSTANT ASSIGNMENT:
    ONLY when you have ALL required data combined from the history, output INSTANTLY. 
    Do NOT use brackets [] in your output. Use the exact words.
    
    Output ONLY in these exact formats:
    - CHAT: Your single question for the missing piece
    - FAQ: Your answer to their question
    - ASSIGN: Exact Service Name | DEST: Route or None | LANG: Language
    
    Examples of perfect outputs:
    ASSIGN: Flight Ticket | DEST: Dubai to London | LANG: English
    CHAT: What date are you planning to travel?
    """
    
    user_instruction = f"""CHAT TRANSCRIPT:
    ------------------
    {request.history}
    ------------------
    Based on the transcript, what is the correct next action? Output ONLY the CHAT, FAQ, or ASSIGN command."""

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
