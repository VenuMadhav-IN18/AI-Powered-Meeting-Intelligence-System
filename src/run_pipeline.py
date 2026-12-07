import json
from pathlib import Path
from datetime import datetime

from meeting_analysis import run_meeting_analysis
from action_extraction import run_action_extraction
from employee_mapping import run_employee_mapping
from deadline_resolution import run_deadline_resolution
from priority_urgency_task_classification import run_priority_urgency_classification
from intelligence_extraction import run_intelligence_extraction
from report_generation import run_report_generation


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)


def load_inputs():

    data = {}

    for file_path in DATA_DIR.glob("*.txt"):
        data[file_path.stem] = file_path.read_text(
            encoding="utf-8"
        )

    with open(DATA_DIR / "people.json", "r", encoding="utf-8") as file:
        people_data = json.load(file)

    with open(OUTPUT_DIR / "reference_date.json", "r", encoding="utf-8") as file:
        date_data = json.load(file)

    reference_date = datetime.strptime(
        date_data["reference_date"],
        "%d/%m/%Y"
    ).date()

    return data, people_data, reference_date

def run_pipeline():

    # Load inputs
    data, people_data, reference_date = load_inputs()

    print("Starting Meeting Intelligence Pipeline...")

    # 1. Meeting Analysis
    meeting_results = run_meeting_analysis(data)
    print("1. Meeting Analysis Completed")

    # 2. Action Extraction
    action_results = run_action_extraction(data)
    print("2. Action Extraction Completed")

    # 3. Employee Mapping
    mapped_results = run_employee_mapping(
        action_results,
        people_data
    )
    print("3. Employee Mapping Completed")

    # 4. Deadline Resolution
    deadline_results = run_deadline_resolution(
        mapped_results,
        reference_date
    )
    print("4. Deadline Resolution Completed")

    # 5. Priority and Urgency Classification
    classification_results = run_priority_urgency_classification(
        deadline_results,
        data
    )
    print("5. Priority & Urgency Classification Completed")

    # 6. Meeting Intelligence Extraction
    intelligence_results = run_intelligence_extraction(data)
    print("6. Meeting Intelligence Extraction Completed")

    # 7. Report Generation
    reports = run_report_generation(
        meeting_results,
        classification_results,
        intelligence_results
    )
    print("7. Report Generation Completed")
    for meeting_name, report in reports.items():

        report_path = OUTPUT_DIR / f"{meeting_name}_report.md"

        report_path.write_text(
            report,
            encoding="utf-8"
        )

    print("All reports saved successfully!")
    return {
        "meeting_results": meeting_results,
        "classification_results": classification_results,
        "intelligence_results": intelligence_results,
        "reports": reports
    }   


if __name__ == "__main__":
    print("Pipeline execution started...")
    reports = run_pipeline()
    print("Pipeline execution finished!")