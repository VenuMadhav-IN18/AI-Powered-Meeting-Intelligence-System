import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Literal


load_dotenv()


# Pydantic Models

class PriorityUrgency(BaseModel):

    priority: Literal["High", "Medium", "Low"]

    urgency: Literal[
        "Critical",
        "High",
        "Medium",
        "Low"
    ]

    priority_reason: str

    urgency_reason: str


class ClassificationOutput(BaseModel):

    classifications: list[PriorityUrgency]


# Main Component

def run_priority_urgency_classification(deadline_results, meeting_data):

    classification_parser = PydanticOutputParser(
        pydantic_object=ClassificationOutput
    )

    classification_format = (
        classification_parser.get_format_instructions()
    )

    classification_template = ChatPromptTemplate.from_messages([

        ("system", """
        You are an expert AI meeting intelligence assistant.

        Your task is to classify action items based on their
        business importance and time sensitivity.

        PRIORITY CLASSIFICATION:

        High:
        Tasks with significant business, operational,
        security, or customer impact.

        Medium:
        Important tasks with moderate business impact.

        Low:
        Tasks with limited impact and minor consequences.

        URGENCY CLASSIFICATION:

        Critical:
        Requires immediate attention due to an immediate
        operational, security, or business threat.

        High:
        Needs attention soon because of a close deadline
        or significant time pressure.

        Medium:
        Can be completed within a reasonable timeframe.

        Low:
        No immediate time pressure.

        IMPORTANT RULES:

        1. Priority and urgency are different.
        2. Do not assign urgency based only on priority.
        3. Consider the resolved deadline and original deadline.
        4. Consider the business impact of the task.
        5. Consider dependencies and meeting context.
        6. Missing deadlines must not automatically mean Low urgency.
        7. Never invent information.
        8. Provide a clear reason for both classifications.
        9. Return exactly one classification for each action item.
        10. Preserve the original action item order.

        Follow this output schema:

        {format_instructions}
        """),

        ("human", """
        Meeting Context:
        {meeting_context}

        Action Items:
        {action_items}
        """)
    ])

    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite"
    )

    classification_results = {}

    for meeting_name, items in deadline_results.items():

        meeting_context = meeting_data[meeting_name]

        prompt = classification_template.invoke({

            "format_instructions": classification_format,

            "meeting_context": meeting_context,

            "action_items": json.dumps(
                items,
                indent=4
            )
        })

        response = model.invoke(prompt)

        response_text = "".join(
            block["text"]
            for block in response.content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )

        parsed_result = classification_parser.parse(
            response_text
        )

        classifications = parsed_result.model_dump()["classifications"]

        # Validate classification count
        if len(classifications) != len(items):

            raise ValueError(
                f"Classification count mismatch in {meeting_name}"
            )

        classification_results[meeting_name] = []

        for item, classification in zip(items, classifications):

            updated_item = {
                **item,
                **classification
            }

            classification_results[meeting_name].append(
                updated_item
            )

    return classification_results
