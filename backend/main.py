import os, uuid, logging
from datetime import datetime, timedelta, timezone, date
from typing import Literal
import jwt
from pwdlib import PasswordHash
from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.security import HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import select, delete, func, or_
from sqlalchemy.exc import IntegrityError
from models import *
from policy import authorize
logging.basicConfig(level=logging.INFO)
app=FastAPI(title='TaskFlow API',version='1.0')
app.add_middleware(CORSMiddleware,allow_origins=os.getenv('CORS_ORIGINS','http://localhost:5173').split(','),allow_methods=['*'],allow_headers=['*'])
secret=os.getenv('JWT_SECRET','development-only-change-this-secret')
hash=PasswordHash.recommended(); bearer=HTTPBearer()
def db_session():
    with Session() as db: yield db
@app.exception_handler(IntegrityError)
async def conflict(request,exc): return JSONResponse(status_code=409,content={'detail':'Conflicting database record'})
@app.exception_handler(Exception)
async def unexpected(request,exc):
    logging.exception('Unhandled request error'); return JSONResponse(status_code=500,content={'detail':'Internal server error'})
def claims(token=Depends(bearer),db=Depends(db_session)):
    try:
        c=jwt.decode(token.credentials,secret,algorithms=['HS256'],options={'require':['exp','sub','jti']})
        if db.get(Revoked,c['jti']): raise ValueError()
        return c
    except (jwt.PyJWTError,ValueError): raise HTTPException(401,'Invalid or expired token')
def current(c=Depends(claims),db=Depends(db_session)):
    u=db.get(User,int(c['sub']))
    if not u: raise HTTPException(401,'Unknown user')
    return u
def data(obj): return {c.name:getattr(obj,c.name) for c in obj.__table__.columns if c.name!='password'}
def project(db,u,pid,action='project.view'):
    p=db.get(Project,pid)
    if not p: raise HTTPException(404,'Project not found')
    authorize(db,u,action,p); return p
def task(db,p,tid):
    t=db.get(Task,tid)
    if not t or t.project_id!=p.id: raise HTTPException(404,'Task not found')
    return t
class Credentials(BaseModel):
    email:str=Field(min_length=3,max_length=254,pattern=r'^[^\s@]+@[^\s@]+\.[^\s@]+$')
    password:str=Field(min_length=8,max_length=128)
class Register(Credentials): name:str=Field(min_length=1,max_length=100)
class ProjectInput(BaseModel):
    name:str=Field(min_length=1,max_length=120)
    description:str=''
    active:bool=True
class TaskInput(BaseModel):
    title:str=Field(min_length=1,max_length=160)
    description:str=''
    assignee_id:int|None=None
    status:Literal['Todo','In Progress','Completed']='Todo'
    priority:Literal['Low','Medium','High']='Medium'
    due_date:date|None=None
class MemberInput(BaseModel): email:str
@app.post('/api/register',status_code=201)
def register(x:Register,db=Depends(db_session)):
    u=User(name=x.name,email=x.email.lower(),password=hash.hash(x.password)); db.add(u); db.commit(); return data(u)
@app.post('/api/login')
def login(x:Credentials,db=Depends(db_session)):
    u=db.scalar(select(User).where(User.email==x.email.lower()))
    if not u or not hash.verify(x.password,u.password): raise HTTPException(401,'Invalid credentials')
    return {'token':jwt.encode({'sub':str(u.id),'jti':str(uuid.uuid4()),'exp':datetime.now(timezone.utc)+timedelta(hours=8)},secret,algorithm='HS256'),'user':data(u)}
@app.post('/api/logout')
def logout(c=Depends(claims),db=Depends(db_session)):
    db.add(Revoked(jti=c['jti'])); db.commit(); return {'ok':True}
@app.get('/api/me')
def me(u=Depends(current)): return data(u)
@app.get('/api/projects')
def projects(u=Depends(current),db=Depends(db_session)):
    return [data(p) for p in db.scalars(select(Project).join(Member).where(Member.user_id==u.id))]
@app.post('/api/projects',status_code=201)
def create_project(x:ProjectInput,u=Depends(current),db=Depends(db_session)):
    p=Project(**x.model_dump(),owner_id=u.id); db.add(p); db.flush(); db.add(Member(project_id=p.id,user_id=u.id)); db.commit(); return data(p)
@app.get('/api/projects/{pid}')
def get_project(pid:int,u=Depends(current),db=Depends(db_session)): return data(project(db,u,pid))
@app.put('/api/projects/{pid}')
def update_project(pid:int,x:ProjectInput,u=Depends(current),db=Depends(db_session)):
    p=project(db,u,pid,'project.update'); [setattr(p,k,v) for k,v in x.model_dump().items()]; db.commit(); return data(p)
@app.delete('/api/projects/{pid}')
def delete_project(pid:int,u=Depends(current),db=Depends(db_session)):
    p=project(db,u,pid,'project.delete'); db.execute(delete(Task).where(Task.project_id==pid)); db.execute(delete(Member).where(Member.project_id==pid)); db.delete(p); db.commit(); return {'ok':True}
@app.get('/api/projects/{pid}/members')
def members(pid:int,u=Depends(current),db=Depends(db_session)):
    project(db,u,pid); return [data(v) for v in db.scalars(select(User).join(Member).where(Member.project_id==pid))]
@app.post('/api/projects/{pid}/members',status_code=201)
def add_member(pid:int,x:MemberInput,u=Depends(current),db=Depends(db_session)):
    project(db,u,pid,'project.members'); v=db.scalar(select(User).where(User.email==x.email.lower()))
    if not v: raise HTTPException(404,'Register this user first')
    db.add(Member(project_id=pid,user_id=v.id)); db.commit(); return data(v)
@app.delete('/api/projects/{pid}/members/{uid}')
def remove_member(pid:int,uid:int,u=Depends(current),db=Depends(db_session)):
    p=project(db,u,pid,'project.members')
    if uid==p.owner_id: raise HTTPException(400,'Cannot remove owner')
    if db.scalar(select(Task.id).where(Task.project_id==pid,Task.assignee_id==uid).limit(1)): raise HTTPException(409,'Reassign tasks before removing member')
    m=db.get(Member,(pid,uid))
    if not m: raise HTTPException(404,'Member not found')
    db.delete(m); db.commit(); return {'ok':True}
def validate_task(db,u,p,x):
    if x.assignee_id and not db.get(Member,(p.id,x.assignee_id)): raise HTTPException(422,'Assignee must be a project member')
    if x.status=='Completed': authorize(db,u,'task.complete',p,proposed=x.model_dump())
@app.get('/api/projects/{pid}/tasks')
def tasks(pid:int,q:str='',status:str='',priority:str='',page:int=Query(1,ge=1),size:int=Query(20,ge=1,le=100),u=Depends(current),db=Depends(db_session)):
    project(db,u,pid); s=select(Task).where(Task.project_id==pid)
    if q: s=s.where(or_(Task.title.ilike('%'+q+'%'),Task.description.ilike('%'+q+'%')))
    if status: s=s.where(Task.status==status)
    if priority: s=s.where(Task.priority==priority)
    total=db.scalar(select(func.count()).select_from(s.subquery())); return {'items':[data(t) for t in db.scalars(s.order_by(Task.id.desc()).offset((page-1)*size).limit(size))],'total':total,'page':page,'size':size}
@app.post('/api/projects/{pid}/tasks',status_code=201)
def create_task(pid:int,x:TaskInput,u=Depends(current),db=Depends(db_session)):
    p=project(db,u,pid,'task.create'); validate_task(db,u,p,x); t=Task(**x.model_dump(),project_id=pid,creator_id=u.id); db.add(t); db.commit(); return data(t)
@app.get('/api/projects/{pid}/tasks/{tid}')
def get_task(pid:int,tid:int,u=Depends(current),db=Depends(db_session)): return data(task(db,project(db,u,pid),tid))
@app.put('/api/projects/{pid}/tasks/{tid}')
def update_task(pid:int,tid:int,x:TaskInput,u=Depends(current),db=Depends(db_session)):
    p=project(db,u,pid); t=task(db,p,tid); authorize(db,u,'task.update',p,t); validate_task(db,u,p,x); [setattr(t,k,v) for k,v in x.model_dump().items()]; db.commit(); return data(t)
@app.delete('/api/projects/{pid}/tasks/{tid}')
def delete_task(pid:int,tid:int,u=Depends(current),db=Depends(db_session)):
    p=project(db,u,pid); t=task(db,p,tid); authorize(db,u,'task.delete',p,t); db.delete(t); db.commit(); return {'ok':True}
@app.get('/api/dashboard')
def dashboard(u=Depends(current),db=Depends(db_session)):
    ps=select(Project.id).join(Member).where(Member.user_id==u.id); ids=list(db.scalars(ps)); ts=list(db.scalars(select(Task).where(Task.project_id.in_(ids)))); done=sum(t.status=='Completed' for t in ts)
    return {'projects':len(ids),'active':db.scalar(select(func.count()).select_from(Project).where(Project.id.in_(ids),Project.active==True)),'tasks':len(ts),'completed':done,'pending':len(ts)-done}
