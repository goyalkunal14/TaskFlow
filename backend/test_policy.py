from types import SimpleNamespace as S
import pytest
from fastapi import HTTPException
from policy import authorize
class DB:
    def get(self,model,key): return object() if key[1] in (1,2) else None
p=S(id=1,owner_id=1)
def test_owner_only():
    authorize(DB(),S(id=1),'project.delete',p)
    with pytest.raises(HTTPException): authorize(DB(),S(id=2),'project.delete',p)
def test_nonmember():
    with pytest.raises(HTTPException): authorize(DB(),S(id=3),'project.view',p)
def test_task_delete():
    with pytest.raises(HTTPException): authorize(DB(),S(id=1),'task.delete',p,S(status='Completed'))
def test_completion():
    with pytest.raises(HTTPException): authorize(DB(),S(id=2),'task.complete',p,proposed={'title':'x'})
