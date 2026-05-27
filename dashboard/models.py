from .databse import db
from datetime import datetime
from sqlalchemy.sql import func


class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    orders = db.relationship("Order", backref="customer", lazy=True)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    price = db.Column(db.Integer)
    monthly_goal = db.Column(db.Integer)
    orders = db.relationship("Order", backref="product", lazy=True)

    def revenue_this_month(self):
        #first_of_month = datetime(2026, 4, 1)
        first_of_month = datetime.today().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        # return revenue of this product from 1.May.2025
        return db.session.query(func.sum(Order.quantity * self.price)).filter(Order.product_id == self.id, Order.date > first_of_month).scalar()

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quantity = db.Column(db.Integer)
    date = db.Column(db.DateTime)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    #product = db.relationship("Product", back_populates="orders")

    @staticmethod
    def get_monthly_earnings():
        monthly_earnings = db.session.query(
        func.extract('year', Order.date),
        func.extract('month', Order.date), 
        func.sum(Order.quantity * Product.price),
        func.count()
        )\
        .join(Product)\
        .group_by(func.extract('year', Order.date), func.extract('month', Order.date)).all()
        # return a list of [(2024, 9, 75, 1), (2024, 10, 560, 6), (2024, 11, 865, 4), (2024, 12, 1825, 12), 
        # (2025, 1, 1180, 7), (2025, 2, 2110, 8), (2025, 3, 870, 7), (2025, 4, 1285, 5), (2025, 5, 1380, 8), 
        # (2025, 6, 955, 5), (2025, 7, 1070, 5), (2025, 8, 30, 1), (2025, 9, 170, 3), (2025, 10, 380, 3), 
        # (2025, 11, 1600, 11), (2025, 12, 1050, 6), (2026, 1, 1495, 6), (2026, 2, 970, 7), (2026, 3, 50, 1), (2026, 4, 850, 4)]
        return monthly_earnings
    
    @staticmethod
    def revenue_per_product():
        product_revenue = db.session.query(Product.name, func.sum(Order.quantity * Product.price)).join(Product).group_by(Product.id).all()
        return product_revenue