from sqlalchemy import Column, Integer, Float, Boolean, DateTime, ForeignKey, func
from datetime import datetime
from src.models import Base, session
class Invoices(Base):
    __tablename__='invoices'
    id=Column(Integer,primary_key=True)
    client_id=Column(Integer,ForeignKey('clients.id'),nullable=False)
    user_id=Column(Integer,ForeignKey('users.id'),nullable=False)
    date=Column(DateTime,nullable=False,default=datetime.now)
    total=Column(Float,nullable=False,default=0)
    completed=Column(Boolean,nullable=False,default=False)
    active=Column(Integer,nullable=False,default=1)
    def __init__(self,client_id,user_id): self.client_id=client_id; self.user_id=user_id; self.date=datetime.now(); self.total=0; self.completed=False; self.active=1
    def __repr__(self): return f'<Invoice(id={self.id}, client_id={self.client_id}, total={self.total})>'
    def get_paginated(page,per_page):
        total=session.query(func.count(Invoices.id)).scalar()
        return session.query(Invoices).order_by(Invoices.id).offset((page-1)*per_page).limit(per_page).all(),total
    def get_by_id(invoice_id): return session.query(Invoices).filter_by(id=invoice_id).first()
    def save(self): session.add(self); session.commit()
    def update(self): session.commit()
