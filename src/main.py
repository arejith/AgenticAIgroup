# This python file is the entry point
from uuid import uuid4
from pprint import pprint

from langgraph.types import Command
from src.observability import traceable_run

from .agents.coordinator.workflow import coordinator_app as app

from src.memory.memory import (
    initialize_database,
    register_demo_user,
    validate_user
)
from src.memory.management import manage_private_memory,manage_shared_memory,view_research_artifacts


def select_user():

    users = {
        "1": "student_01",
        "2": "student_02"
    }

    while True:

        print("\n========== SELECT USER ==========")

        print("1. Student 01")
        print("2. Student 02")
        print("0. Exit")

        choice = input("\nSelect user: ").strip()

        if choice == "0":
            return None

        if choice not in users:

            print("Invalid selection.")
            continue

        user_id = users[choice]

        try:

            validate_user(user_id)

            print(f"Selected user: {user_id}")

            return user_id

        except Exception as e:

            print(f"User validation failed: {e}")

def display_fact_check_report(report):

    if not isinstance(report, dict) or not report:
        return

    print("\n" + "=" * 60)
    print("CLAIM-LEVEL FACT-CHECKING REPORT")
    print("=" * 60)

    print("Total claims:", report.get("total_claims", 0))
    print("Supported:", report.get("supported", 0))
    print("Contradicted:", report.get("contradicted", 0))
    print("Unverifiable:", report.get("unverifiable", 0))

    print(
        "Coverage complete:",
        report.get("coverage_complete", False)
    )

    print(
        "Decision:",
        "PASSED" if report.get("pass") is True else "FAILED"
    )

    for index, claim in enumerate(
        report.get("claims", []),
        start=1
    ):

        print("\n" + "-" * 60)
        print(f"CLAIM {index}")
        print("-" * 60)

        print("Claim:", claim.get("claim"))

        print("\nExcerpt returned from draft outline:")
        print(claim.get("outline_excerpt", "Unavailable"))

        print("\nVerdict:", claim.get("verdict"))
        print("Reason:", claim.get("reason"))

        sources = claim.get("sources", [])

        if not sources:

            print("No supporting source available.")
            continue

        for source_index, source in enumerate(
            sources,
            start=1
        ):

            print(f"\nSource {source_index}:")

            print("Paper:", source.get("title"))
            print("Paper ID:", source.get("paper_id"))
            print("URL:", source.get("source_url"))

            page = source.get("page_number")

            if page is not None:

                print("PDF page:", page)

            elif source.get("evidence_source") == "abstract_only":

                print("Location: Abstract")

            else:

                print("Location: Unavailable")

            print("\nOriginal source passage:")
            print(source.get("supporting_quote", ""))

    print("\n" + "=" * 60)

def handle_approval(payload, node_name, state):

    print("\n" + "=" * 60)

    if node_name == "shared_memory_approval":

        print("SHARED MEMORY APPROVAL")
        print("=" * 60)

        memory_id = state.get("proposed_memory_id")
        memory_content = state.get("proposed_memory_content")

        if not memory_id or not memory_content:
            raise RuntimeError(
                "Shared memory proposal unavailable"
            )

        print(payload.get("message", ""))

        print(f"\nMemory ID: {memory_id}")

        print("\nProposed shared memory:")
        pprint(memory_content)

        allowed_decisions = {
            "1": "approve",
            "2": "reject"
        }

    elif node_name == "human_approval":

        print("FINAL OUTLINE APPROVAL")
        print("=" * 60)

        draft_outline = state.get("draft_outline")

        if not draft_outline or not draft_outline.strip():
            raise RuntimeError(
                "Research outline unavailable"
            )

        print(payload.get("message", ""))

        print(
            "\nResearch topic:",
            state.get("research_topic", "")
        )

        print("\nResearch outline:")
        print(draft_outline)
        display_fact_check_report(
    state.get("fact_check_report")
)

        allowed_decisions = {
            "1": "approved",
            "2": "rejected"
        }

    else:

        raise ValueError(
            "Unknown approval node"
        )

    while True:

        print("\n1. Approve")
        print("2. Reject")

        choice = input("Your decision: ").strip()

        if choice in allowed_decisions:

            decision = allowed_decisions[choice]

            print(f"Decision: {decision}")

            return decision

        print("Invalid selection. Try again.")

@traceable_run("coordinator_execution", run_type="chain")
def execute_research(user_id, research_topic):

    validate_user(user_id)

    research_topic = research_topic.strip()

    if not research_topic:

        raise ValueError(
            "Research topic cannot be empty"
        )

    task_id = str(uuid4())
    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    initial_state = {
        "user_id": user_id,
        "task_id": task_id,
        "research_topic": research_topic,
        "workflow_status": "running",
        "error": None
    }

    print("\n========== RESEARCH TASK ==========")

    print(f"User ID: {user_id}")
    print(f"Task ID: {task_id}")
    print(f"Thread ID: {thread_id}")
    print(f"Research topic: {research_topic}")

    # Start the workflow

    result = app.invoke(
        initial_state,
        config=config
    )

    # Handle all human approval interruptions

    while result.get("__interrupt__"):

        interruptions = result["__interrupt__"]

        if len(interruptions) != 1:

            raise RuntimeError(
                "Unexpected number of interruptions"
            )

        snapshot = app.get_state(config)

        if len(snapshot.next) != 1:

            raise RuntimeError(
                "Unexpected paused workflow state"
            )

        node_name = snapshot.next[0]

        payload = interruptions[0].value

        decision = handle_approval(
            payload,
            node_name,
            snapshot.values
        )

        # Resume the same workflow thread

        result = app.invoke(
            Command(resume=decision),
            config=config
        )

    return result


def display_result(result):

    print("\n" + "=" * 60)
    print("RESEARCH TASK RESULT")
    print("=" * 60)

    if result.get("error"):

        print("Status: FAILED")
        print(f"Error: {result['error']}")

        if result.get("draft_outline"):

            print("\n========== RESEARCH OUTLINE ==========")

            print(result["draft_outline"])

        display_fact_check_report(
            result.get("fact_check_report")
        )

        return

    print(
        "Research topic:",
        result.get("research_topic")
    )

    print(
        "Retrieved papers:",
        len(result.get("retrieved_papers", []))
    )

    print(
        "Selected papers:",
        len(result.get("selected_papers", []))
    )

    print(
        "Extracted papers:",
        len(result.get("extracted_papers", []))
    )

    print(
        "Shared memory records retrieved:",
        len(result.get("shared_memories", []))
    )

    print(
        "Relevant shared papers:",
        len(result.get("relevant_shared_papers", []))
    )

    print(
        "Sharing approval:",
        result.get("sharing_approval_status")
    )

    print(
        "Handoff ID:",
        result.get("handoff_id")
    )

    print(
        "Final approval:",
        result.get("approval_status")
    )

    print("\n========== EVALUATION SUMMARY ==========")

    deterministic = result.get("deterministic_evaluation") or {}
    fact_check = result.get("fact_check_report") or {}
    assessment = result.get("goal_assessment") or {}

    print(
        "Deterministic evaluation:",
        deterministic.get("pass", "NOT RUN")
    )

    print(
        "Symbolic release gate:",
        result.get("release_gate_decision", "NOT RUN")
    )

    print(
        "Fact checking:",
        fact_check.get("pass", "NOT RUN")
    )

    print(
        "LLM goal evaluation:",
        assessment.get("goal_met", "NOT RUN")
    )

    if result.get("saved_memory_id"):

        print("\nStatus: COMPLETED")

        print(
            "Saved memory ID:",
            result["saved_memory_id"]
        )

    elif result.get("approval_status") == "rejected":

        print("\nStatus: OUTLINE REJECTED")
        print("The outline was not saved.")

    elif not result.get("retrieved_papers"):

        print("\nStatus: NO MATCHING PAPERS")

    elif not result.get("selected_papers"):

        print("\nStatus: NO RELEVANT PAPERS")

    else:

        print("\nStatus: WORKFLOW ENDED")

    if result.get("synthesis_output"):

        print("\n========== LITERATURE SYNTHESIS ==========")

        print(result["synthesis_output"])

    if result.get("draft_outline"):

        print("\n========== RESEARCH OUTLINE ==========")

        print(result["draft_outline"])

    print(
        "Research topic:",
        result.get("research_topic")
    )

    print(
        "Retrieved papers:",
        len(result.get("retrieved_papers", []))
    )

    print(
        "Selected papers:",
        len(result.get("selected_papers", []))
    )

    print(
        "Extracted papers:",
        len(result.get("extracted_papers", []))
    )

    print(
        "Shared memory records retrieved:",
        len(result.get("shared_memories", []))
    )

    print(
        "Relevant shared papers:",
        len(result.get("relevant_shared_papers", []))
    )

    print(
        "Sharing approval:",
        result.get("sharing_approval_status")
    )

    print(
        "Handoff ID:",
        result.get("handoff_id")
    )

    print(
        "Final approval:",
        result.get("approval_status")
    )

    print("\n========== EVALUATION SUMMARY ==========")

    deterministic = result.get("deterministic_evaluation") or {}
    fact_check = result.get("fact_check_report") or {}
    assessment = result.get("goal_assessment") or {}

    print(
        "Deterministic evaluation:",
        deterministic.get("pass", "NOT RUN")
    )

    print(
        "Symbolic release gate:",
        result.get("release_gate_decision", "NOT RUN")
    )

    print(
        "Fact checking:",
        fact_check.get("pass", "NOT RUN")
    )

    print(
        "LLM goal evaluation:",
        assessment.get("goal_met", "NOT RUN")
    )

    if result.get("saved_memory_id"):

        print("\nStatus: COMPLETED")

        print(
            "Saved memory ID:",
            result["saved_memory_id"]
        )

    elif result.get("approval_status") == "rejected":

        print("\nStatus: OUTLINE REJECTED")
        print("The outline was not saved.")

    elif not result.get("retrieved_papers"):

        print("\nStatus: NO MATCHING PAPERS")

    elif not result.get("selected_papers"):

        print("\nStatus: NO RELEVANT PAPERS")

    else:

        print("\nStatus: WORKFLOW ENDED")

    if result.get("synthesis_output"):

        print("\n========== LITERATURE SYNTHESIS ==========")

        print(result["synthesis_output"])

    if result.get("draft_outline"):

        print("\n========== RESEARCH OUTLINE ==========")

        print(result["draft_outline"])



def main():

    initialize_database()
    register_demo_user()

    print("\n" + "=" * 60)
    print("AGENTIC ACADEMIC RESEARCH ASSISTANT")
    print("=" * 60)

    user_id = select_user()

    if user_id is None:
        print("Application closed.")
        return

    while True:

        print("\n========== MAIN MENU ==========")
        print(f"Current user: {user_id}")

        print("1. Start research task")
        print("2. Manage private memory")
        print("3. Manage shared memory")
        print("4. Switch user")
        print("5. View approved research")
        print("0. Exit")

        choice = input("\nSelect an option: ").strip()

        try:

            if choice == "1":

                research_topic = input(
                    "\nEnter your research topic: "
                ).strip()

                if not research_topic:

                    print("Research topic cannot be empty.")
                    continue

                result = execute_research(
                    user_id,
                    research_topic
                )

                display_result(result)

            elif choice == "2":

                manage_private_memory(user_id)

            elif choice == "3":

                manage_shared_memory(user_id)

            elif choice == "4":

                selected_user = select_user()

                if selected_user is None:

                    print("Application closed.")
                    break
                user_id = selected_user

            elif choice == "5":
                view_research_artifacts(user_id)


            elif choice == "0":

                print("Application closed.")
                break

            else:

                print("Invalid selection.")

        except KeyboardInterrupt:

            print("\nOperation interrupted.")
            break

        except Exception as e:

            print(
                f"\nApplication error: "
                f"{type(e).__name__}: {e}"
            )


if __name__ == "__main__":

    main()