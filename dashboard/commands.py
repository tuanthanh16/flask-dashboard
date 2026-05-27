import click
from random import randint, choice
from flask.cli import with_appcontext
from .databse import db
from .models import Customer, Product, Order
from faker import Faker
from sqlalchemy.sql import func
from datetime import datetime


fake = Faker()

@click.command(name='create_tables')
@with_appcontext
def create_tables():
    db.create_all()

@click.command(name='create_products')
@with_appcontext
def create_products():
    product1 = Product(name='First Product', price=10, monthly_goal=1000)
    product2 = Product(name='Second Product', price=25, monthly_goal=4000)
    product3 = Product(name='Third Product', price=90, monthly_goal=3000)

    db.session.add_all([product1, product2, product3])
    db.session.commit()

@click.command(name='create_orders')
@with_appcontext
def create_orders():
    products = Product.query.all()

    for _ in range(100):
        # generate a fake customer
        #customer = Customer(name=fake.name())
        #db.session.add(customer)
        # When session.flush() is called, the transactions are taking place but, however, are not written to disk
        # call flush to update customer. At this point, customer.id is ready
        #db.session.flush()

        # generate order
        customers = Customer.query.count() # count number of customers in the database
        customer_id = randint(1, customers) # pick a random one
        quantity = randint(1, 7)
        product = choice(products)
        date = fake.date_time_between(start_date='-600d', end_date='now')

        order = Order(quantity=quantity, date=date, customer_id=customer_id, product_id=product.id)
        db.session.add(order)
    db.session.commit()

@click.command(name='test_query')
@with_appcontext
def test_query():
    # select all order, groupby year -> then sum the quantity of that grouped orders
    # result = [(2024, 73), (2025, 266), (2026, 80)] -> 73 = sum of quantity of all orders in 2024
    # results = db.session.query(func.extract('year', Order.date), func.sum(Order.quantity)).group_by(func.extract('year', Order.date)).all()
    # below query: select all order, groupby year -> month, then sum the quantity of that grouped orders, group by year and month
    
    
    first_product = Product.query.get(1)   
    begin_of_month = datetime(2026, 5, 1)
    order_of_month = Order.query.filter(Order.date > begin_of_month).count()
    print(Order.get_monthly_earnings())
    print(Order.revenue_per_product())
    print(first_product.revenue_this_month())
    print(order_of_month)

    testdate = datetime(2026, 5, 1) # from 1.April.2026
    orders = Order.query.filter(Order.date > testdate)
    for o in orders:
        price = Product.query.get(o.product_id).price
        value = o.quantity * price
        print(f'Order date {o.date} - value = {value}')
    
    products = Product.query.all()
    products_revenue = 0
    for product in products:
        products_revenue += product.revenue_this_month()
    print(f'Sum of all products revenue: {products_revenue}')

    # query total revenue of all orders
    total_revenue = 0
    orders = Order.query.all()
    for o in orders:
        price = Product.query.get(o.product_id).price
        value = o.quantity * price
        total_revenue += value
    
    print(f'Total revenue of all orders: {total_revenue}')

    # query total revenue of this year
    testdate = datetime(2026, 1, 1)
    total_revenue = 0
    orders = Order.query.filter(Order.date > testdate).all()
    for o in orders:
        price = Product.query.get(o.product_id).price
        value = o.quantity * price
        total_revenue += value
    
    print(f'Total revenue from {testdate}: {total_revenue}')

    #count number of customers
    customers = Customer.query.count()
    print(f'Number of customers {customers}')

    # check Customer->orders relationship
    customer = Customer.query.get(randint(1,10))
    print(f'Customer ID: {customer.id}')
    for order in customer.orders:
        print(f'Order ID: {order.id}, quantity: {order.quantity}, product: {order.product.name}')

    # check Order->customer
    order = Order.query.get(randint(1, 100))
    print(order.customer.name)