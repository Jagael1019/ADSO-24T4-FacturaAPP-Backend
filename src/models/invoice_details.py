from sqlalchemy import Column, Integer, Float, ForeignKey, func
from src.models import Base, session
class InvoiceDetails(Base):
    __tablename__='invoice_details'
    id=Column(Integer,primary_key=True)
    invoice_id=Column(Integer,ForeignKey('invoices.id'),nullable=False)
    product_id=Column(Integer,ForeignKey('products.id'),nullable=False)
    quantity=Column(Float,nullable=False)
    unit_price=Column(Float,nullable=False)
    subtotal=Column(Float,nullable=False)
    def __init__(self,invoice_id,product_id,quantity,unit_price):
        self.invoice_id=invoice_id; self.product_id=product_id; self.quantity=quantity; self.unit_price=unit_price; self.subtotal=round(quantity*unit_price,2)
    def __repr__(self): return f'<InvoiceDetail(id={self.id}, invoice_id={self.invoice_id}, product_id={self.product_id})>'
    def get_paginated(page,per_page):
        total=session.query(func.count(InvoiceDetails.id)).scalar()
        return session.query(InvoiceDetails).offset((page-1)*per_page).limit(per_page).all(),total
    def get_by_id(detail_id): return session.query(InvoiceDetails).filter_by(id=detail_id).first()
    def get_by_invoice(invoice_id): return session.query(InvoiceDetails).filter_by(invoice_id=invoice_id).order_by(InvoiceDetails.id).all()
    def get_by_invoice_product(invoice_id,product_id): return session.query(InvoiceDetails).filter_by(invoice_id=invoice_id,product_id=product_id).first()
    def save(self): session.add(self); session.commit()
    def update(self): session.commit()
    def delete(self): session.delete(self); session.commit()
