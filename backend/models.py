import os
from sqlalchemy import create_engine, ForeignKey, String, Text, DateTime, Date, CheckConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
engine = create_engine(os.getenv('DATABASE_URL','sqlite:///./taskflow.db'))
Session = sessionmaker(engine, expire_on_commit=False)
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__='users'
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(100))
    email: Mapped[str]=mapped_column(String(254),unique=True)
    password: Mapped[str]=mapped_column(String(255))
class Project(Base):
    __tablename__='projects'
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(120))
    description: Mapped[str]=mapped_column(Text,default='')
    owner_id: Mapped[int]=mapped_column(ForeignKey('users.id'))
    active: Mapped[bool]=mapped_column(default=True)
class Member(Base):
    __tablename__='members'
    project_id: Mapped[int]=mapped_column(ForeignKey('projects.id',ondelete='CASCADE'),primary_key=True)
    user_id: Mapped[int]=mapped_column(ForeignKey('users.id'),primary_key=True)
class Task(Base):
    __tablename__='tasks'
    __table_args__=(CheckConstraint("status in ('Todo','In Progress','Completed')"),CheckConstraint("priority in ('Low','Medium','High')"))
    id: Mapped[int]=mapped_column(primary_key=True)
    project_id: Mapped[int]=mapped_column(ForeignKey('projects.id',ondelete='CASCADE'),index=True)
    title: Mapped[str]=mapped_column(String(160))
    description: Mapped[str]=mapped_column(Text,default='')
    creator_id: Mapped[int]=mapped_column(ForeignKey('users.id'))
    assignee_id: Mapped[int|None]=mapped_column(ForeignKey('users.id'),nullable=True)
    status: Mapped[str]=mapped_column(String(20),default='Todo')
    priority: Mapped[str]=mapped_column(String(10),default='Medium')
    due_date: Mapped[object|None]=mapped_column(Date,nullable=True)
    created_at: Mapped[object]=mapped_column(DateTime(timezone=True),server_default=func.now())
    updated_at: Mapped[object]=mapped_column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now())
class Revoked(Base):
    __tablename__='revoked_tokens'
    jti: Mapped[str]=mapped_column(String(36),primary_key=True)
