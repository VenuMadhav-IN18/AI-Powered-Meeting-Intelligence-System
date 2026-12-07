from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Literal

load_dotenv()


class ActionItem(BaseModel):
    task: str
    owner: str
    deadline: str
    timestamp: str
    evidence: str
    assignment_status: Literal["Confirmed", "Tentative", "Unassigned"]


class ActionExtraction(BaseModel):
    action_items: list[ActionItem]
    
def run_action_extraction(data):
    parser=PydanticOutputParser(pydantic_object=ActionExtraction)

    format_instructions = parser.get_format_instructions()

    template = ChatPromptTemplate.from_messages([
        ("system", """
        You are an AI-powered meeting intelligence assistant specializing in action item extraction.

        Analyze the provided meeting transcript and extract all explicit actionable tasks.

        Follow these rules strictly:

        1. Task: Extract a clear description of each action item.
        2. Owner: Identify the employee explicitly responsible. Never invent an owner. If no owner is identified, use "Unassigned".
        3. Deadline: Preserve the original deadline expression exactly as stated. If no deadline is mentioned, use "Not specified".
        4. Timestamp: Extract the timestamp associated with the action item. Never invent or estimate timestamps. If unavailable, use "Not specified".
        5. Evidence: Include the exact statement from the transcript supporting the action item.
        6. Assignment Status:
           - Confirmed: The person explicitly accepts or commits to the task.
           - Tentative: The assignment is conditional or awaiting confirmation.
           - Unassigned: No responsible person is identified.

        Additional instructions:
        - Extract only actionable tasks.
        - Do not convert general discussions, decisions, risks, or questions into action items.
        - Extract multiple action items separately.
        - Do not duplicate action items.
        - Never infer missing information.
        - If no action items are found, return an empty action_items list.
        - Follow the provided Pydantic schema exactly.

        {format_instructions}
        """),

        ("human", "Analyze this meeting transcript:\n\n{transcript}")
    ])

    model=ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


    action_results={}
    for key,transcript_text in data.items():

        prompt=template.invoke({
            "format_instructions":format_instructions,
            "transcript":transcript_text
        })

        response=model.invoke(prompt)

        response_text = "".join(
                block["text"]
                for block in response.content
                if block.get("type") == "text"
            )

        parse_data=parser.parse(response_text)

        action_results[key]=parse_data.model_dump()
    return action_results



