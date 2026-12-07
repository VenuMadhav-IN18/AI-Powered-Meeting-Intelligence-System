from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel
from dotenv import load_dotenv


load_dotenv()


# Pydantic Models

class Decision(BaseModel):
    decision: str
    timestamp: str
    evidence: str


class Risk(BaseModel):
    risk: str
    impact: str
    timestamp: str
    evidence: str


class Dependency(BaseModel):
    task: str
    depends_on: str
    timestamp: str
    evidence: str


class OpenQuestion(BaseModel):
    question: str
    timestamp: str
    status: str
    evidence: str


class MeetingIntelligence(BaseModel):
    decisions: list[Decision]
    risks: list[Risk]
    dependencies: list[Dependency]
    open_questions: list[OpenQuestion]


# Main Component

def run_intelligence_extraction(data):

    parser = PydanticOutputParser(
        pydantic_object=MeetingIntelligence
    )

    format_instructions = parser.get_format_instructions()

    template = ChatPromptTemplate.from_messages([

        ("system", """
        You are an AI-powered meeting intelligence assistant.

        Analyze the meeting transcript and extract four categories
        of meeting intelligence.

        1. DECISIONS:
        - Extract final agreements and conclusions.
        - Include only decisions explicitly made during the meeting.
        - Do not include suggestions as final decisions.

        2. RISKS:
        - Identify potential problems that could affect the project.
        - Explain their possible impact.
        - Do not invent risks.

        3. DEPENDENCIES:
        - Identify relationships where one task depends on another.
        - Clearly identify the dependent task and what it depends on.
        - Extract only dependencies supported by the transcript.

        4. OPEN QUESTIONS:
        - Identify questions that remain unanswered or unresolved.
        - Check the entire conversation before marking a question open.
        - Do not include questions that were already answered.
        - Preserve the original question as closely as possible.

        GENERAL RULES:

        - Extract evidence directly from the transcript.
        - Preserve timestamps.
        - Never invent information.
        - Avoid duplicate entries.
        - If a category has no information, return an empty list.
        - Analyze the complete transcript before extracting information.

        Follow the provided Pydantic schema.

        {format_instructions}
        """),

        ("human", """
        Analyze this meeting transcript:

        {transcript}
        """)
    ])

    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite"
    )

    intelligence_results = {}

    for meeting_name, transcript in data.items():

        prompt = template.invoke({

            "format_instructions": format_instructions,

            "transcript": transcript
        })

        response = model.invoke(prompt)

        response_text = "".join(
            block["text"]
            for block in response.content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )

        parsed_result = parser.parse(response_text)

        intelligence_results[meeting_name] = (
            parsed_result.model_dump()
        )

    return intelligence_results
