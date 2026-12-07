def generate_report(meeting_name, summary_data, action_data, intelligence_data):

    report = f"""
# Meeting Intelligence Report

## Meeting Overview

**Meeting Name:** {meeting_name}

## Meeting Summary

{summary_data['summary']}

### Participants
"""

    # Participants
    for participant in summary_data["participants"]:
        report += f"- {participant}\n"

    # Main Topics
    report += "\n### Main Topics\n"

    for topic in summary_data["main_topics"]:
        report += f"- {topic}\n"

    # Action Items
    report += """
## Action Items

| Task | Owner | Email | Deadline | Priority | Urgency | Status |
|---|---|---|---|---|---|---|
"""

    if action_data:

        for item in action_data:

            task = item.get("task", "Not specified")
            owner = item.get("full_name") or item.get("owner", "Unassigned")
            email = item.get("email", "N/A")
            deadline = item.get("resolved_deadline") or "Not specified"
            priority = item.get("priority", "Not classified")
            urgency = item.get("urgency", "Not classified")
            status = item.get("assignment_status", "Unknown")

            report += (
                f"| {task} | {owner} | {email} | "
                f"{deadline} | {priority} | {urgency} | {status} |\n"
            )

    else:
        report += "\nNo action items identified.\n"

    # Decisions
    report += "\n## Decisions\n"

    decisions = intelligence_data.get("decisions", [])

    if decisions:

        for decision in decisions:

            report += (
                f"- **{decision['decision']}** "
                f"(Timestamp: {decision['timestamp']})\n"
            )

    else:
        report += "- No decisions identified.\n"

    # Risks
    report += "\n## Risks\n"

    risks = intelligence_data.get("risks", [])

    if risks:

        for risk in risks:

            report += (
                f"- **Risk:** {risk['risk']}\n"
                f"  - Impact: {risk['impact']}\n"
                f"  - Timestamp: {risk['timestamp']}\n"
            )

    else:
        report += "- No risks identified.\n"

    # Dependencies
    report += "\n## Dependencies\n"

    dependencies = intelligence_data.get("dependencies", [])

    if dependencies:

        for dependency in dependencies:

            report += (
                f"- **Task:** {dependency['task']}\n"
                f"  - Depends on: {dependency['depends_on']}\n"
                f"  - Timestamp: {dependency['timestamp']}\n"
            )

    else:
        report += "- No dependencies identified.\n"

    # Open Questions
    report += "\n## Open Questions\n"

    questions = intelligence_data.get("open_questions", [])

    if questions:

        for question in questions:

            report += (
                f"- **Question:** {question['question']}\n"
                f"  - Status: {question['status']}\n"
                f"  - Timestamp: {question['timestamp']}\n"
            )

    else:
        report += "- No open questions identified.\n"

    return report


# Main Component

def run_report_generation(
    meeting_results,
    classification_results,
    intelligence_results
):

    reports = {}

    for meeting_name, summary_data in meeting_results.items():

        action_data = classification_results.get(meeting_name, [])

        intelligence_data = intelligence_results.get(
            meeting_name, {}
        )

        report = generate_report(
            meeting_name,
            summary_data,
            action_data,
            intelligence_data
        )

        reports[meeting_name] = report

    return reports
