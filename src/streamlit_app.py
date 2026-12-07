import streamlit as st
import json
from pathlib import Path
from run_pipeline import run_pipeline


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# ==========================================
# 2. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Meeting Intelligence",
    page_icon="🤖",
    layout="wide"
)


# ==========================================
# 3. APPLICATION HEADER
# ==========================================

st.title("🤖 AI-Powered Meeting Intelligence System")

st.subheader(
    "Transform Meeting Transcripts into Actionable Insights"
)

st.write(
    """
    Upload your meeting transcripts and let AI automatically
    generate meeting summaries, action items, decisions,
    risks, dependencies and reports.
    """
)

st.divider()


# ==========================================
# 4. PROJECT FEATURES
# ==========================================

st.header("🚀 Project Features")

col1, col2, col3 = st.columns(3)

with col1:
    st.info("📝 Meeting Summarization")

with col2:
    st.info("📌 Action Item Extraction")

with col3:
    st.info("👥 Employee Mapping")

col4, col5, col6 = st.columns(3)

with col4:
    st.info("📅 Deadline Resolution")

with col5:
    st.info("⚡ Priority Classification")

with col6:
    st.info("📊 Meeting Intelligence")

st.divider()


# ==========================================
# 5. FILE UPLOAD SECTION
# ==========================================

st.header("📂 Upload Meeting Files")

transcript_files = st.file_uploader(
    "Upload Meeting Transcripts",
    type=["txt"],
    accept_multiple_files=True
)

people_file = st.file_uploader(
    "Upload Employee Directory (people.json)",
    type=["json"]
)

reference_date = st.date_input(
    "Select Reference Date"
)


# Display uploaded transcripts

if transcript_files:

    st.success(
        f"{len(transcript_files)} transcript(s) uploaded!"
    )

    for file in transcript_files:
        st.write(f"📄 {file.name}")


if people_file:

    st.success(
        f"Employee directory uploaded: {people_file.name}"
    )


st.write("📅 Reference Date:", reference_date)

st.divider()


# ==========================================
# 6. PROCESS UPLOADED FILES
# ==========================================

if st.button(
    "🚀 Process Uploaded Files",
    type="primary",
    use_container_width=True
):

    # Validate uploads

    if not transcript_files:
        st.error("Please upload meeting transcripts.")
        st.stop()

    if not people_file:
        st.error("Please upload people.json.")
        st.stop()


    # Validate required transcript filenames

    required_files = {
        "incident_review.txt",
        "product_sync.txt",
        "sprint_planning.txt"
    }

    uploaded_files = {
        file.name for file in transcript_files
    }

    missing_files = required_files - uploaded_files

    if missing_files:

        st.error(
            f"Missing required files: {', '.join(missing_files)}"
        )

        st.stop()


    try:

        # ==========================================
        # SAVE TRANSCRIPTS
        # ==========================================

        # Remove old transcript files to avoid
        # processing unwanted previous uploads.

        for old_file in DATA_DIR.glob("*.txt"):
            old_file.unlink()


        for file in transcript_files:

            file_path = DATA_DIR / file.name

            content = file.getvalue().decode("utf-8")

            file_path.write_text(
                content,
                encoding="utf-8"
            )


        # ==========================================
        # VALIDATE AND SAVE PEOPLE.JSON
        # ==========================================

        people_data = json.loads(
            people_file.getvalue()
        )

        if not isinstance(people_data, dict):
            st.error("Invalid employee directory format.")
            st.stop()


        people_path = DATA_DIR / "people.json"

        with open(
            people_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                people_data,
                file,
                indent=4
            )


        # ==========================================
        # SAVE REFERENCE DATE
        # ==========================================

        date_config = {
            "reference_date": reference_date.strftime("%d/%m/%Y")
        }

        date_path = OUTPUT_DIR / "reference_date.json"

        with open(
            date_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                date_config,
                file,
                indent=4
            )


        st.success("All files uploaded successfully!")


        # ==========================================
        # RUN AI PIPELINE
        # ==========================================

        with st.spinner(
            "AI is analyzing your meeting transcripts. Please wait..."
        ):

            pipeline_results = run_pipeline()

            st.session_state["pipeline_results"] = pipeline_results

        st.success(
            "🎉 Meeting Intelligence Pipeline Completed Successfully!"
        )


    except json.JSONDecodeError:

        st.error(
            "Invalid people.json file. Please upload valid JSON."
        )


    except Exception as e:

        st.error(
            f"Pipeline execution failed: {str(e)}"
        )


# ==========================================
# 7. RESULTS DASHBOARD
# ==========================================

if "pipeline_results" in st.session_state:

    results = st.session_state["pipeline_results"]

    meeting_results = results["meeting_results"]
    classification_results = results["classification_results"]
    intelligence_results = results["intelligence_results"]
    reports = results["reports"]

    st.divider()

    st.header("📊 Meeting Intelligence Dashboard")

    # ==========================================
    # CALCULATE DASHBOARD METRICS
    # ==========================================

    total_meetings = len(meeting_results)

    total_actions = sum(
        len(items)
        for items in classification_results.values()
    )

    high_priority = sum(
        1
        for items in classification_results.values()
        for item in items
        if item.get("priority") == "High"
    )

    total_risks = sum(
        len(data.get("risks", []))
        for data in intelligence_results.values()
    )

    total_decisions = sum(
        len(data.get("decisions", []))
        for data in intelligence_results.values()
    )

    # ==========================================
    # DISPLAY METRICS
    # ==========================================

    st.subheader("📈 Project Overview")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Meetings", total_meetings)

    col2.metric("Action Items", total_actions)

    col3.metric("High Priority", high_priority)

    col4.metric("Total Risks", total_risks)

    col5.metric("Decisions", total_decisions)

    st.divider()
    # ==========================================
    # ACTION ITEMS DASHBOARD
    # ==========================================

    st.subheader("📌 Action Items")

    # Flatten action items from all meetings

    action_rows = []

    for meeting_name, items in classification_results.items():

        for item in items:

            action_rows.append({
                "Meeting": meeting_name.replace("_", " ").title(),
                "Task": item.get("task"),
                "Owner": item.get("full_name") or item.get("owner"),
                "Email": item.get("email"),
                "Original Deadline": item.get("original_deadline", item.get("deadline")),
                "Resolved Deadline": item.get("resolved_deadline"),
                "Priority": item.get("priority"),
                "Urgency": item.get("urgency"),
                "Assignment Status": item.get("assignment_status")
            })


    # Priority filter

    priority_options = ["All", "High", "Medium", "Low"]

    selected_priority = st.selectbox(
        "Filter by Priority",
        priority_options
    )

    if selected_priority != "All":

        filtered_actions = [
            item for item in action_rows
            if item["Priority"] == selected_priority
        ]

    else:

        filtered_actions = action_rows


    # Display action items

    st.dataframe(
        filtered_actions,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_actions)} of {len(action_rows)} action items."
    )


    # ==========================================
    # MEETING INTELLIGENCE DASHBOARD
    # ==========================================

    st.divider()

    st.header("🧠 Meeting Intelligence")

    # Prepare data from all meetings

    all_decisions = []
    all_risks = []
    all_dependencies = []
    all_questions = []

    for meeting_name, intelligence in intelligence_results.items():

        meeting = meeting_name.replace("_", " ").title()

        # Decisions
        for item in intelligence.get("decisions", []):
            all_decisions.append({
                "Meeting": meeting,
                "Decision": item.get("decision"),
                "Timestamp": item.get("timestamp"),
                "Evidence": item.get("evidence")
            })

        # Risks
        for item in intelligence.get("risks", []):
            all_risks.append({
                "Meeting": meeting,
                "Risk": item.get("risk"),
                "Impact": item.get("impact"),
                "Timestamp": item.get("timestamp"),
                "Evidence": item.get("evidence")
            })

        # Dependencies
        for item in intelligence.get("dependencies", []):
            all_dependencies.append({
                "Meeting": meeting,
                "Task": item.get("task"),
                "Depends On": item.get("depends_on"),
                "Timestamp": item.get("timestamp"),
                "Evidence": item.get("evidence")
            })

        # Open Questions
        for item in intelligence.get("open_questions", []):
            all_questions.append({
                "Meeting": meeting,
                "Question": item.get("question"),
                "Status": item.get("status"),
                "Timestamp": item.get("timestamp"),
                "Evidence": item.get("evidence")
            })


    # ==========================================
    # DISPLAY USING TABS
    # ==========================================

    decision_tab, risk_tab, dependency_tab, question_tab = st.tabs([
        "✅ Decisions",
        "⚠️ Risks",
        "🔗 Dependencies",
        "❓ Open Questions"
    ])


    # ==========================================
    # DECISIONS
    # ==========================================

    with decision_tab:

        st.subheader("Important Decisions")

        if all_decisions:

            st.dataframe(
                all_decisions,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No decisions identified.")


    # ==========================================
    # RISKS
    # ==========================================

    with risk_tab:

        st.subheader("Identified Risks")

        if all_risks:

            st.dataframe(
                all_risks,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No risks identified.")


    # ==========================================
    # DEPENDENCIES
    # ==========================================

    with dependency_tab:

        st.subheader("Task Dependencies")

        if all_dependencies:

            st.dataframe(
                all_dependencies,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No dependencies identified.")


    # ==========================================
    # OPEN QUESTIONS
    # ==========================================

    with question_tab:

        st.subheader("Unresolved Questions")

        if all_questions:

            st.dataframe(
                all_questions,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No open questions identified.")

        # ==========================================
    # JSON DOWNLOAD SECTION
    # ==========================================
    
    st.divider()
    
    st.header("📥 Download Structured Results")
    
    st.write(
        "Download your meeting analysis in JSON format."
    )
    
    # Prepare consolidated results
    
    consolidated_results = {
        "meeting_results": meeting_results,
        "action_items": classification_results,
        "meeting_intelligence": intelligence_results
    }
    
    # Convert Python dictionaries into JSON strings
    
    meeting_json = json.dumps(
        meeting_results,
        indent=4,
        ensure_ascii=False,
        default=str
    )
    
    action_json = json.dumps(
        classification_results,
        indent=4,
        ensure_ascii=False,
        default=str
    )
    
    intelligence_json = json.dumps(
        intelligence_results,
        indent=4,
        ensure_ascii=False,
        default=str
    )
    
    consolidated_json = json.dumps(
        consolidated_results,
        indent=4,
        ensure_ascii=False,
        default=str
    )
    
    # Download buttons
    
    col1, col2 = st.columns(2)
    
    with col1:
    
        st.download_button(
            "⬇️ Download Meeting Results",
            data=meeting_json,
            file_name="meeting_results.json",
            mime="application/json"
        )
    
        st.download_button(
            "⬇️ Download Action Items",
            data=action_json,
            file_name="action_items.json",
            mime="application/json"
        )
    
    with col2:
    
        st.download_button(
            "⬇️ Download Meeting Intelligence",
            data=intelligence_json,
            file_name="intelligence_results.json",
            mime="application/json"
        )
    
        st.download_button(
            "⬇️ Download Complete Results",
            data=consolidated_json,
            file_name="consolidated_results.json",
            mime="application/json"
        )
    # ==========================================
    # MEETING REPORTS
    # ==========================================

    st.subheader("📄 Meeting Reports")

    meeting_tabs = st.tabs(list(reports.keys()))

    for tab, (meeting_name, report) in zip(
        meeting_tabs,
        reports.items()
    ):

        with tab:

            st.markdown(report)

            st.download_button(
                label="⬇️ Download Meeting Report",
                data=report,
                file_name=f"{meeting_name}_report.md",
                mime="text/markdown",
                key=f"download_{meeting_name}"
            )

    st.success(
        "All meeting reports have been generated successfully!"
    )


# ==========================================
# 8. FOOTER
# ==========================================

st.divider()

st.caption(
    "AI-Powered Meeting Intelligence System | "
    "Built with Python, LangChain, Gemini and Streamlit"
)