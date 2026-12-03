from .memory import (
    add_memory,
    get_memory,
    update_memory,
    get_owned_shared_memories,
    revoke_shared_memory,
    correct_shared_memory,
    mark_shared_memory_stale,
    decide_shared_memory,
)
from .artifacts import get_research_artifacts
def view_private_memories(user_id):


    memories = get_memory(user_id=user_id)

    if not memories:
        print("\nNo active private memories found.")
        return

    print("\n===== PRIVATE MEMORIES =====")

    for index, memory in enumerate(memories, start=1):

        print(f"\nMemory {index}")
        print(f"ID: {memory['memory_id']}")
        print(f"Category: {memory['category']}")
        print(f"Text: {memory['text']}")
        print(f"Status: {memory['status']}")


def manage_private_memory(user_id):

    while True:

        print("\n===== PRIVATE MEMORY MANAGEMENT =====")
        print("1. View private memories")
        print("2. Add private memory")
        print("3. Update private memory")
        print("0. Back")

        choice = input("Select an option: ").strip()

        try:

            if choice == "1":

                view_private_memories(user_id)

            elif choice == "2":

                category = input("Category: ").strip()
                text = input("Memory content: ").strip()

                if not category or not text:
                    print("Category and content cannot be empty.")
                    continue

                memory_id = add_memory(
                    user_id=user_id,
                    category=category,
                    text=text
                )

                print(f"[MEMORY] Private memory added: {memory_id}")

            elif choice == "3":

                view_private_memories(user_id)

                category = input(
                    "Category to update: "
                ).strip()

                new_text = input(
                    "Updated content: "
                ).strip()

                if not category or not new_text:
                    print("Category and content cannot be empty.")
                    continue

                if category == "approved research paper":
                    print("Research outlines cannot be updated by category.")
                    continue

                confirmation = input(
                    "Supersede active memories in this category? (y/n): "
                ).strip().lower()

                if confirmation != "y":
                    print("Update cancelled.")
                    continue

                memory_id = update_memory(
                    user_id=user_id,
                    category=category,
                    new_text=new_text
                )

                print(f"[MEMORY] Private memory updated: {memory_id}")

            elif choice == "0":

                return

            else:

                print("Invalid option.")

        except (ValueError, PermissionError) as exc:

            print(f"[MEMORY ERROR] {exc}")


def view_shared_memories(user_id):

    memories = get_owned_shared_memories(user_id)

    if not memories:
        print("\nNo owned shared memories found.")
        return []

    print("\n===== OWNED SHARED MEMORIES =====")

    for index, memory in enumerate(memories, start=1):

        print(f"\nMemory {index}")
        print(f"ID: {memory['memory_id']}")
        print(f"Category: {memory['category']}")
        print(f"Text: {memory['text']}")
        print(f"Status: {memory['status']}")
        print(f"Created by: {memory['created_by']}")
        print(f"Approved by: {memory['approved_by']}")
        print(f"Superseded by: {memory['superseded_by']}")

    return memories

def select_shared_memory(user_id, allowed_statuses):

    memories = view_shared_memories(user_id)

    if not memories:
        return None

    choice = input(
        "\nSelect memory number (0 to cancel): "
    ).strip()

    if choice == "0":
        return None

    if not choice.isdigit():
        print("Invalid memory number.")
        return None

    index = int(choice) - 1

    if not 0 <= index < len(memories):
        print("Invalid memory number.")
        return None

    selected = memories[index]

    if selected["status"] not in allowed_statuses:
        print(
            f"Operation not permitted for "
            f"status: {selected['status']}"
        )
        return None

    return selected["memory_id"]

def manage_shared_memory(user_id):

    while True:

        print("\n===== SHARED MEMORY MANAGEMENT =====")
        print("1. View owned shared memories")
        print("2. Revoke shared memory")
        print("3. Correct shared memory")
        print("4. Mark shared memory as stale")
        print("5. Approve or reject pending memory")
        print("0. Back")

        choice = input("Select an option: ").strip()

        try:

            if choice == "1":

                view_shared_memories(user_id)

            elif choice == "2":

                memory_id = select_shared_memory(
                    user_id,
                    allowed_statuses={"active"}
                )

                if memory_id is None:
                    continue

                confirmation = input(
                    "Revoke sharing? (y/n): "
                ).strip().lower()

                if confirmation != "y":
                    print("Revocation cancelled.")
                    continue

                status = revoke_shared_memory(
                    user_id=user_id,
                    memory_id=memory_id
                )

                print(f"[MEMORY] {memory_id}: {status}")

            elif choice == "3":

                memory_id = select_shared_memory(
                    user_id,
                    allowed_statuses={"active", "stale"}
                )

                if memory_id is None:
                    continue

                new_text = input(
                    "Corrected memory content: "
                ).strip()

                if not new_text:
                    print("Memory cannot be empty.")
                    continue

                confirmation = input(
                    "Supersede original memory? (y/n): "
                ).strip().lower()

                if confirmation != "y":
                    print("Correction cancelled.")
                    continue

                new_memory_id = correct_shared_memory(
                    user_id=user_id,
                    memory_id=memory_id,
                    new_text=new_text
                )

                print(f"[MEMORY] Superseded: {memory_id}")
                print(f"[MEMORY] Corrected: {new_memory_id}")
                print("[MEMORY] Status: pending")
                print("Fresh sharing approval is required.")

            elif choice == "4":

                memory_id = select_shared_memory(
                    user_id,
                    allowed_statuses={"active"}
                )

                if memory_id is None:
                    continue

                confirmation = input(
                    "Mark memory as stale? (y/n): "
                ).strip().lower()

                if confirmation != "y":
                    print("Operation cancelled.")
                    continue

                status = mark_shared_memory_stale(
                    user_id=user_id,
                    memory_id=memory_id
                )

                print(f"[MEMORY] {memory_id}: {status}")

            elif choice == "5":

                memory_id = select_shared_memory(
                    user_id,
                    allowed_statuses={"pending"}
                )

                if memory_id is None:
                    continue

                decision = input(
                    "Approve or reject? "
                    "(approved/rejected): "
                ).strip().lower()

                if decision not in {"approved", "rejected"}:
                    print("Invalid decision.")
                    continue

                status = decide_shared_memory(
                    user_id=user_id,
                    memory_id=memory_id,
                    decision=decision
                )

                print(f"[APPROVAL] Decision: {decision}")
                print(f"[MEMORY] {memory_id}: {status}")

            elif choice == "0":

                return

            else:

                print("Invalid option.")

        except (ValueError, PermissionError) as exc:

            print(f"[MEMORY ERROR] {exc}")

def view_research_artifacts(user_id):

    artifacts = get_research_artifacts(
        user_id=user_id,
        actor="human"
    )

    if not artifacts:

        print("\nNo approved research outlines found.")
        return

    while True:

        print("\n===== APPROVED RESEARCH =====")

        for index, artifact in enumerate(artifacts, start=1):

            print(
                f"{index}. {artifact['research_topic']}"
            )

            print(
                f"   Approved at: {artifact['approved_at']}"
            )

        print("0. Back")

        choice = input(
            "Select a research outline: "
        ).strip()

        if choice == "0":
            return

        if not choice.isdigit():

            print("Invalid selection.")
            continue

        index = int(choice) - 1

        if not 0 <= index < len(artifacts):

            print("Invalid selection.")
            continue

        artifact = artifacts[index]

        print("\n===== RESEARCH OUTLINE =====")

        print(f"Artifact ID: {artifact['artifact_id']}")
        print(f"Topic: {artifact['research_topic']}")
        print(f"Owner: {artifact['user_id']}")
        print(f"Approved by: {artifact['approved_by']}")
        print(f"Approved at: {artifact['approved_at']}")

        print("\n===== CONTENT =====\n")

        print(artifact["content"])

        input("\nPress Enter to continue...")
