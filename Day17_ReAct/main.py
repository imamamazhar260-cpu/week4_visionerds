import json

from config import client
from prompt import SYSTEM_PROMPT
from tools import calculate, count_words, search_vector


tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a mathematical expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The mathematical expression to evaluate."
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "count_words",
            "description": "Count the number of words in a text."
            ,
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to count words in."
                    }
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_vector",
            "description": "Search the PDF knowledge base and retrieve relevant information from the Week 2 document. Use this tool whenever the user asks questions about the PDF, database concepts, normalization, indexes, views, materialized views, or any information stored in the vector database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query."
                    }
                },
                "required": ["query"]
            }
        }
    }
]

# Conversation history
messages = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]

while True:

    question = input("\nYou: ")

    if question.lower() == "exit":
       print("Goodbye!")
       break

    print("\n========== REACT LOOP ==========")
    print(f"\nUser: {question}")

    messages.append(
        {
            "role": "user",
            "content": question
        }
    )
    
    print("\nReason:")
    print("The model is analysing the user's question and deciding whether a tool is needed.")
    
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    response_message = response.choices[0].message
    print(response_message)

    while response_message.tool_calls:

        tool_call = response_message.tool_calls[0]

        tool_name = tool_call.function.name
        
        tool_args = json.loads(tool_call.function.arguments)

        if tool_name == "calculate":
            result = calculate(tool_args["expression"])

        elif tool_name == "count_words":
            result = count_words(tool_args["text"])

        elif tool_name == "search_vector":
            result = search_vector(tool_args["query"])

        else:
            result = "Unknown tool."
        print("\nReason:")
        print(f"The model decided it needs the '{tool_name}' tool.")

        print("\nAct:")
        print(f"Calling {tool_name}({tool_args})")
        
        print("\nObserve:")
        print("Tool returned:")

        print(result)
        # Save assistant tool request
        messages.append(
    {
        "role": "assistant",
        "content": None,
        "tool_calls": [
            {
                "id": tool_call.id,
                "type": "function",
                "function": {
                    "name": tool_name,
                    "arguments": tool_call.function.arguments
                }
            }
        ]
    }

)

        # Send tool result
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            }
        )

        print("\nReason:")
        print("The model is analysing the tool result and deciding whether another tool is needed.")
        response = client.chat.completions.create(
           model="openai/gpt-oss-120b",
           messages=messages,
           tools=tools,
           tool_choice="auto"
)

        response_message = response.choices[0].message
    print("\n========== FINAL ANSWER ==========")
    print(response_message.content)

    messages.append(
            {
                "role": "assistant",
                "content": response_message.content
            }
        )

    