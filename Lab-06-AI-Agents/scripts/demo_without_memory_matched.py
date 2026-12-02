"""Demonstrate independent LLM requests without memory."""

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama


model = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
    client_kwargs={"timeout": 180},
)

system_prompt = (
    "You are a helpful assistant. "
    "Use only the information in the current request. "
    "Do not invent personal information."
)

requests = [
    "My name is Nipuni.",
    "What is my name?",
]

print("=== WITHOUT-MEMORY BASELINE ===")
print("Model: llama3.2:3b")
print("Conversation history: Disabled")
print("SQLite memory: Disabled")

for index, request in enumerate(requests, start=1):
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=request),
    ]

    response = model.invoke(messages)

    print(f"\nRequest {index}")
    print(f"User: {request}")
    print(f"Assistant: {response.content}")

print("\n=== BASELINE EXECUTION COMPLETE ===")

