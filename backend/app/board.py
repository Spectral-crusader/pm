import uuid
from copy import deepcopy


# Seed board for a new user. Mirrors frontend initialData (src/lib/kanban.ts).
SEED_BOARD = {
    "columns": [
        {"id": "col-backlog", "title": "Backlog", "cardIds": ["card-1", "card-2"]},
        {"id": "col-discovery", "title": "Discovery", "cardIds": ["card-3"]},
        {"id": "col-progress", "title": "In Progress", "cardIds": ["card-4", "card-5"]},
        {"id": "col-review", "title": "Review", "cardIds": ["card-6"]},
        {"id": "col-done", "title": "Done", "cardIds": ["card-7", "card-8"]},
    ],
    "cards": {
        "card-1": {
            "id": "card-1",
            "title": "Align roadmap themes",
            "details": "Draft quarterly themes with impact statements and metrics.",
        },
        "card-2": {
            "id": "card-2",
            "title": "Gather customer signals",
            "details": "Review support tags, sales notes, and churn feedback.",
        },
        "card-3": {
            "id": "card-3",
            "title": "Prototype analytics view",
            "details": "Sketch initial dashboard layout and key drill-downs.",
        },
        "card-4": {
            "id": "card-4",
            "title": "Refine status language",
            "details": "Standardize column labels and tone across the board.",
        },
        "card-5": {
            "id": "card-5",
            "title": "Design card layout",
            "details": "Add hierarchy and spacing for scanning dense lists.",
        },
        "card-6": {
            "id": "card-6",
            "title": "QA micro-interactions",
            "details": "Verify hover, focus, and loading states.",
        },
        "card-7": {
            "id": "card-7",
            "title": "Ship marketing page",
            "details": "Final copy approved and asset pack delivered.",
        },
        "card-8": {
            "id": "card-8",
            "title": "Close onboarding sprint",
            "details": "Document release notes and share internally.",
        },
    },
}


def _new_card_id() -> str:
    return f"card-{uuid.uuid4().hex[:8]}"


def apply_operations(board: dict, operations) -> tuple[dict, bool]:
    """Apply card create/edit/move operations to a board.

    Returns the new board and whether anything changed. Operations that reference
    unknown columns or cards are skipped, so a bad operation never corrupts the board.
    Columns are never renamed or added: there is no operation for that.
    """
    board = deepcopy(board)
    columns = board["columns"]
    cards = board["cards"]
    column_ids = {column["id"] for column in columns}
    changed = False

    for op in operations:
        if op.op == "create":
            if not op.column_id or op.column_id not in column_ids or not op.title:
                continue
            card_id = _new_card_id()
            cards[card_id] = {
                "id": card_id,
                "title": op.title,
                "details": op.details or "No details yet.",
            }
            for column in columns:
                if column["id"] == op.column_id:
                    column["cardIds"].append(card_id)
            changed = True

        elif op.op == "edit":
            if not op.card_id or op.card_id not in cards:
                continue
            if op.title is not None:
                cards[op.card_id]["title"] = op.title
            if op.details is not None:
                cards[op.card_id]["details"] = op.details
            changed = True

        elif op.op == "move":
            if not op.card_id or op.card_id not in cards:
                continue
            if not op.column_id or op.column_id not in column_ids:
                continue
            for column in columns:
                if op.card_id in column["cardIds"]:
                    column["cardIds"] = [
                        cid for cid in column["cardIds"] if cid != op.card_id
                    ]
            for column in columns:
                if column["id"] == op.column_id:
                    column["cardIds"].append(op.card_id)
            changed = True

    return board, changed
