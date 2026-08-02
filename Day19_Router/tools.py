import re


def calculator(question):

    question = question.lower()

    question = question.replace("calculate", "")
    
    question = question.replace("=", "")

    expression = re.sub(
        r"[^0-9+\-*/(). ]",
        "",
        question
    )

    try:
        return eval(expression)

    except:
        return "Invalid Expression"