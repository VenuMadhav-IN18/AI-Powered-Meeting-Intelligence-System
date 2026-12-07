def run_employee_mapping(action_results, people_data):

    mapped_results = {}

    for meeting_name, result in action_results.items():

        mapped_results[meeting_name] = []

        for item in result["action_items"]:

            owner = item["owner"].strip()

            employee_match = None

            # Skip lookup for unassigned tasks
            if owner.lower() != "unassigned":

                for employee_name, employee_details in people_data.items():

                    if owner.lower() == employee_name.split()[0].lower():

                        employee_match = {
                            "full_name": employee_name,
                            "email": employee_details["email"],
                            "role": employee_details["role"],
                            "mapping_status": "Matched"
                        }
                        break

            # Handle unknown or unassigned employees
            if employee_match is None:

                if owner.lower() == "unassigned":
                    employee_match = {
                        "full_name": None,
                        "email": None,
                        "role": None,
                        "mapping_status": "Unassigned"
                    }

                else:
                    employee_match = {
                        "full_name": None,
                        "email": None,
                        "role": None,
                        "mapping_status": "Unknown Employee"
                    }

            mapped_item = {
                **item,
                **employee_match
            }

            mapped_results[meeting_name].append(mapped_item)

    return mapped_results