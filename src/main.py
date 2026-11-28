# This python file is the entry point
from uuid import uuid4
from pprint import pprint

from langgraph.types import Command

from src.workflows.graph import app

from src.memory.memory import (
    initialize_database,
    register_demo_user,
    validate_user
)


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

def handle_approval(payload, node_name):

    print("\n" + "=" * 60)

    if node_name == "shared_memory_approval":

        print("SHARED MEMORY APPROVAL")

        print("=" * 60)

        pprint(payload)

        allowed_decisions = {
            "1": "approve",
            "2": "reject"
        }

    elif node_name == "human_approval":

        print("FINAL OUTLINE APPROVAL")

        print("=" * 60)

        print(
            payload.get(
                "draft_outline",
                "Outline unavailable"
            )
        )

        allowed_decisions = {
            "1": "approved",
            "2": "rejected"
        }

    else:

        raise ValueError(
            f"Unknown approval node: {node_name}"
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
        "input_type": "research_topic",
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
            node_name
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

    while True:

        user_id = select_user()

        if user_id is None:

            print("Application closed.")
            break

        research_topic = input(
            "\nEnter your research topic: "
        ).strip()

        if not research_topic:

            print("Research topic cannot be empty.")
            continue

        try:

            result = execute_research(
                user_id,
                research_topic
            )

            display_result(result)

        except KeyboardInterrupt:

            print("\nResearch execution interrupted.")
            break

        except Exception as e:

            print(
                f"\nApplication error: "
                f"{type(e).__name__}: {e}"
            )

        print("\n" + "=" * 60)
        print("Start another research task?")
        print("1. Yes")
        print("2. Exit")

        while True:

            choice = input("Selection: ").strip()

            if choice in {"1", "2"}:
                break

            print("Invalid selection.")

        if choice == "2":

            print("Application closed.")
            break


if __name__ == "__main__":

    main()