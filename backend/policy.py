from fastapi import HTTPException
from models import Member


def authorize(db, user, action, project, task=None, proposed=None):
    member = db.get(Member, (project.id, user.id)) is not None
    owner = project.owner_id == user.id

    rules = {
        "project.view": lambda: member,

        "project.update": lambda: member and owner,

        "project.delete": lambda: member and owner,

        "project.members": lambda: member and owner,

        "task.create": lambda: member,

        "task.view": lambda: member,

        "task.update": lambda: (
            member
            and task is not None
            and user.id in (task.creator_id, task.assignee_id)
        ),

        "task.delete": lambda: (
            member
            and owner
            and task is not None
            and task.status == "Todo"
        ),

        "task.complete": lambda: (
            member
            and proposed is not None
            and bool(
                proposed.get("assignee_id")
                and proposed.get("title", "").strip()
                and proposed.get("description", "").strip()
                and proposed.get("due_date")
            )
        ),
    }

    rule = rules.get(action)

    if rule is None or not rule():
        raise HTTPException(
            status_code=403,
            detail="Permission denied"
        )

