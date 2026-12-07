from datetime import timedelta
import re


def resolve_deadline(deadline, reference_date):

    deadline = deadline.strip().lower()

    # Missing deadline
    if deadline in ["", "not specified", "none"]:
        return None

    # Today
    elif deadline == "today":
        return reference_date

    # Tomorrow
    elif deadline in ["tomorrow", "tomorrow eod"]:
        return reference_date + timedelta(days=1)

    # Yesterday
    elif deadline == "yesterday":
        return reference_date - timedelta(days=1)

    # In N days
    match = re.fullmatch(r"in (\d+) days?", deadline)

    if match:
        days = int(match.group(1))
        return reference_date + timedelta(days=days)

    # Weekday mapping
    weekdays = {
        "monday": 0,
        "tuesday": 1,
        "wednesday": 2,
        "thursday": 3,
        "friday": 4,
        "saturday": 5,
        "sunday": 6
    }

    is_next = deadline.startswith("next ")

    day_name = deadline.removeprefix("next ").strip()

    if day_name in weekdays:

        target_day = weekdays[day_name]
        current_day = reference_date.weekday()

        days_difference = (
            target_day - current_day
        ) % 7

        if is_next:
            days_difference += 7

        elif days_difference == 0:
            days_difference = 7

        return reference_date + timedelta(
            days=days_difference
        )

    # By the 15th, by the 20th, etc.
    match = re.search(
        r"\bby the (\d{1,2})(?:st|nd|rd|th)?\b",
        deadline
    )

    if match:

        day = int(match.group(1))

        try:

            resolved_date = reference_date.replace(
                day=day
            )

            if resolved_date < reference_date:
                return "Needs Review"

            return resolved_date

        except ValueError:
            return "Needs Review"

    # Unsupported or ambiguous expressions
    return "Needs Review"


def run_deadline_resolution(mapped_results, reference_date):

    deadline_results = {}

    for meeting_name, items in mapped_results.items():

        deadline_results[meeting_name] = []

        for item in items:

            original_deadline = item["deadline"]

            resolved = resolve_deadline(
                original_deadline,
                reference_date
            )

            if resolved is None:

                resolution_status = "Not specified"
                resolved_date = None

            elif resolved == "Needs Review":

                resolution_status = "Needs Review"
                resolved_date = None

            else:

                resolution_status = "Resolved"
                resolved_date = resolved.isoformat()

            updated_item = {
                **item,
                "original_deadline": original_deadline,
                "resolved_deadline": resolved_date,
                "deadline_status": resolution_status
            }

            deadline_results[meeting_name].append(
                updated_item
            )

    return deadline_results
