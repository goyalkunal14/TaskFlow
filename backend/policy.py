from fastapi import HTTPException
from models import Member

def authorize(db,user,action,project,task=None,proposed=None):
    member=db.get(Member,(project.id,user.id)) is not None
    owner=project.owner_id==user.id
    rules={'project.view':member,'project.update':member and owner,'project.delete':member and owner,'project.members':member and owner,'task.create':member,'task.view':member,'task.update':member and task is not None and user.id in (task.creator_id,task.assignee_id),'task.delete':member and owner and task is not None and task.status=='Todo','task.complete':member and proposed is not None and bool(proposed.get('assignee_id') and proposed.get('title','').strip() and proposed.get('description','').strip() and proposed.get('due_date'))}
    if not rules.get(action,False): raise HTTPException(403,'Policy denied: '+action)
