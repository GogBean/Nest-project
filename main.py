from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
from fastapi import Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import os
import json

# Load environment variables
load_dotenv()

# Initialize FastAPI
app = FastAPI()
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

templates = Jinja2Templates(
    directory="templates"
)

# Initialize Groq Client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# Request model for starting interview
class InterviewRequest(BaseModel):
    role: str

# Request model for evaluating answer
class AnswerRequest(BaseModel):
    role: str
    question: str
    answer: str
class ReportRequest(BaseModel):
    role: str
    feedbacks: list[str]
class NextQuestionRequest(BaseModel):
    role: str
    previous_questions: list[str]
# Home route
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request}
    )

# Generate interview question
@app.post("/start-interview")
def start_interview(data: InterviewRequest):

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": f"""
You are conducting an interview for the role of
{data.role}.

Ask exactly one interview question.

The question should be beginner friendly.

Do not provide answers.
"""
            }
        ]
    )

    question = response.choices[0].message.content

    return {
        "question": question
    }

# Evaluate candidate answer
@app.post("/evaluate-answer")
def evaluate_answer(data: AnswerRequest):

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": """
You are an interview evaluator.

Evaluate the candidate's answer.

Return ONLY valid JSON.

Example:

{
    "score": 8,
    "feedback": "Good understanding of Python dictionaries."
}
"""
            },
            {
                "role": "user",
                "content": f"""
Role: {data.role}

Question:
{data.question}

Candidate Answer:
{data.answer}
"""
            }
        ]
    )

    result = json.loads(
        response.choices[0].message.content
    )

    return {
        "score": result["score"],
        "feedback": result["feedback"]
    }
@app.post("/next-question")
def next_question(data: NextQuestionRequest):

    previous_questions = "\n".join(
        data.previous_questions
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": f"""
You are conducting an interview for
{data.role}.

Questions already asked:

{previous_questions}

Ask ONE completely different question.

Avoid repeating topics.

Do not provide answers.
"""
            }
        ]
    )

    return {
        "question":
        response.choices[0].message.content
    }
@app.post("/final-report")
def final_report(data: ReportRequest):

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": """
You are an expert interview evaluator.

Generate a final report.

Format:

Overall Score Summary

Strengths:
- point
- point

Weaknesses:
- point
- point

Recommendation:
Short recommendation.
"""
            },
            {
                "role": "user",
                "content": f"""
Role:
{data.role}

Interview Feedback:

{chr(10).join(data.feedbacks)}
"""
            }
        ]
    )

    return {
        "report":
        response.choices[0].message.content
    }