from pathlib import Path
import json
from datetime import datetime
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_core.output_parsers import PydanticOutputParser

load_dotenv()

# # Folder Path
# folder=Path(r"C:\AI-Powered-Meeting-Intellegence-System\data")

# data={}

# # Processing of Files 
# for file_path in folder.glob("*.txt"):
#     if file_path.is_file():
#         content=file_path.read_text(encoding='utf-8')
#         data[file_path.stem]=content



# Class that defines stucture of expected data using BaseModel
class MeetingSummary(BaseModel):
    meeting_name:str
    participants : list[str]
    main_topics : list[str]
    summary:str


def run_meeting_analysis(data):
# ChatPromptTemplate
    template = ChatPromptTemplate.from_messages([
        ("system", "Act as an AI meeting assistant. Generate a summary containing the main topics, participants, and important discussion points. Format the data with these structure {format_instruction}"),
        ("human", "Read this meeting transcript:\n\n{transcript}")
    ])

    # Gemini Chat Model
    model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

    # Converts LLM response into structured datathat Pydantic Model Follows
    parser=PydanticOutputParser(pydantic_object=MeetingSummary)

    # Output Format instructions
    format_instructions = parser.get_format_instructions()

    meeting_results = {}

    for key, transcript_text in data.items():

        # invoke 
        prompt = template.invoke({
            "transcript": transcript_text,
            "format_instruction": format_instructions
        })

        response = model.invoke(prompt)

        # Converting to text 
        response_text = "".join(
            block["text"]
            for block in response.content
            if block.get("type") == "text"
        )
        # Parsing the data
        parsed_result = parser.parse(response_text)

        # Adding into dictionary
        meeting_results[key] = parsed_result.model_dump()

    # for key, result in meeting_results.items():
    #     print(f"Meeting: {key}")
    #     print(f"Participants: {result['participants']}")
    #     print(f"Main Topics: {result['main_topics']}")
    #     print(f"Summary: {result['summary']}")
    #     print("-" * 40)

    # output_folder = folder.parent / "outputs"

    # output_folder.mkdir(
    #     parents=True,
    #     exist_ok=True
    # )
    # output_path = output_folder / "meeting_results.json"
    # with open(output_path, "w", encoding="utf-8") as file:
    #     json.dump(
    #         meeting_results,
    #         file,
    #         indent=4,
    #         ensure_ascii=False
    #     )
    # print("\nResults saved successfully!")
    # print("Output file:", output_path)
    return meeting_results