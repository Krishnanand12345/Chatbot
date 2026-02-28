import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.prompts import MessagesPlaceholder
from pymongo import MongoClient 
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")
mongo_uri = os.getenv("MONGODB_URI")
client=MongoClient(mongo_uri)
db=client['chatbot_db']
collection=db['users']

app=FastAPI()
class ChatRequest(BaseModel):
    user_id: str
    question: str
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True
)
llm = ChatGroq(
    api_key=groq_api_key,
    model="openai/gpt-oss-20b"   # Recommended model
)

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant.Give me the output accordingly."),
        ("placeholder", "{history}"),
        ("user", "{question}")
    ]
)

chain = prompt | llm

def get_chat_history(user_id):
    chat=collection.find({"user_id": user_id}).sort("timestamp", 1)
    history=[]
    for chat in chat:
        history.append((chat['role'], chat['message']))
        return history
@app.get('/')
def home():
    return {"message": "Welcome to the chatbot API"}    
@app.post('/chat')
def chat(chat_request: ChatRequest):
    history=get_chat_history(request.user_id)
    response = chain.invoke({"history":history,"question":request.question})
    collection.insert_one({
                           "user_id": request.user_id,
                           "role":"user",
                            "message": requestquestion, 
                            "timestamp": datetime.utcnow()
                            })
    collection.insert_one({"user_id": request.user_id,
                           "role":"assistant",
                            "message": response.content, 
                            "timestamp": datetime.utcnow()
                            })
    return {"response": response.content}
