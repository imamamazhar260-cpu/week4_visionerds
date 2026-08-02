from config import client, MODEL

from router import route_question
from tools import calculator
from rag_agent import retrieve


history = []


while True:

    question = input("\nYou: ")

    if question.lower() == "exit":
        print("\nGoodbye!")
        break


    history.append(
        {
            "role": "user",
            "content": question
        }
    )


    route = route_question(question)

    print("\n" + "=" * 50)
    print("ROUTER DECISION")
    print("=" * 50)
    print(f"Question : {question}")
    print(f"Route    : {route.upper()}")


    # ===============================
    # TOOL ROUTE
    # ===============================
    if route == "tool":

        answer = calculator(question)

        print("\n" + "=" * 50)
        print("TOOL RESPONSE")
        print("=" * 50)
        print(answer)

        history.append(
            {
                "role": "assistant",
                "content": str(answer)
            }
        )


    # ===============================
    # RAG ROUTE
    # ===============================
    elif route == "rag":

        context = retrieve(question)

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": f"""
Answer ONLY using the context below.

Context:
{context}

If the answer is not present,
reply only:

I don't know.
"""
                },
                {
                    "role": "user",
                    "content": question
                }
            ]
        )

        answer = response.choices[0].message.content

        print("\n" + "=" * 50)
        print("RAG RESPONSE")
        print("=" * 50)
        print(answer)

        history.append(
            {
                "role": "assistant",
                "content": answer
            }
        )


    # ===============================
    # CHAT ROUTE
    # ===============================
    else:

        response = client.chat.completions.create(
            model=MODEL,
            messages=history
        )

        answer = response.choices[0].message.content

        print("\n" + "=" * 50)
        print("CHAT RESPONSE")
        print("=" * 50)
        print(answer)

        history.append(
            {
                "role": "assistant",
                "content": answer
            }
        )