from flask import Blueprint, render_template, redirect, url_for, request
from dashboard.models import Customer, Product, Order
from datetime import datetime, timedelta
from ..databse import db
import random
import calendar

main = Blueprint('main', __name__)

@main.route('/')
def index():
    # let assume today = 2026.4.1
    begin_of_month = datetime.today().replace(day=1, hour=0, minute=0, second=0)
    order_of_month = Order.query.filter(Order.date > begin_of_month).count()
    # this month revenue from all products
    all_month_revenue = Order.get_monthly_earnings()    # return everymonth from the database in a form (year=2024, month=11, revenue=1505, order=7)
    this_month_revenue = all_month_revenue[-1][2]
    # loop through months to calculate yearly
    this_year = begin_of_month.year
    # this_year = "2026"
    this_year_revenue = 0
    for month in all_month_revenue:
        if month[0] == this_year:
            this_year_revenue += month[2]

    # calculate product revenue goal MONTHLY
    products = Product.query.all()
    this_month_products_revenue = 0
    this_month_products_goal = 0
    product_data = []
    for product in products:
        name = product.name
        goal = product.monthly_goal
        this_month_products_goal += goal
        revenue = product.revenue_this_month()
        this_month_products_revenue += revenue
        percentage = revenue*100/goal
        # note that revenue_this_month function is calculated by fake date of 2025,5,17
        # this data is used for Revenue Gaols Per Product bar chart
        data = {
            'name': name,
            'percentage' : percentage
        }
        product_data.append(data)
    # calculate MONTHLY REVENUE GOAL = sum(monthly revuenue of all products/ sum of product goals)
    monthly_revenue_percentage = this_month_products_revenue * 100 / this_month_products_goal 

    # draw line chart
    line_chart_data = []
    line_chart_label_number = []
    last_12_months_revenue = all_month_revenue[-12:]
    for m in last_12_months_revenue:
        line_chart_data.append(m[2])
        line_chart_label_number.append(m[1])
    
    line_chart_label = []
    for mn in line_chart_label_number:
        #print(calendar.month_abbr[mn])
        line_chart_label.append(calendar.month_abbr[mn])
    #print(line_chart_label)
    # handle pie chart
    # data {
    #   'label' : ['product 1', 'product 2'],
    #   'percentage' : [45, 55]
    #}
    # total revenue from all orders in system
    total_revenue = 0
    revenue_per_product = Order.revenue_per_product()
    for product in revenue_per_product:
        total_revenue += product[1]
    
    pie_pct = []
    pie_label = []
    for product in revenue_per_product:
        product_sale_pct = round(product[1] * 100 /total_revenue, 2)
        pie_pct.append(product_sale_pct)
        pie_label.append(product[0])
    
    pie_data = {
        'label' : pie_label,
        'data' : pie_pct
    }
    

    # handle Orders Per Month chart
    n_orders = []
    bar_labels = []
    for m in last_12_months_revenue:
        n_orders.append(m[3])
        bar_labels.append(calendar.month_abbr[m[1]])

    bar_data = {
        'orders' : n_orders,
        'labels' : bar_labels,
    }
    #print(bar_data)

    context = {
        "order_of_month" : order_of_month,
        "this_month_revenue": this_month_revenue,
        "this_year_revenue" : this_year_revenue,
        "product_data" : product_data,
        "monthly_revenue_percentage" : monthly_revenue_percentage,
        "line_chart_data" : line_chart_data,
        "line_chart_label" : line_chart_label,
        'pie_data' : pie_data,
        'bar_data' : bar_data,
    }
    return render_template('index.html', **context)

@main.route('/orders/')
def orders():
    all_orders = Order.query.all()
    context = {
        "orders" : all_orders,
    }
    return render_template('tables.html', **context)


@main.route('/add/')
def add():
    start_date = datetime(2026, 4, 1)
    end_date = datetime(2026, 4, 30)
    delta = end_date - start_date
    random_seconds = random.randint(0, int(delta.total_seconds()))
    random_date = start_date + timedelta(seconds=random_seconds)
    order = Order(
        quantity = random.randint(1, 50),
        date = random_date,
        customer_id = random.randint(1, 110),
        product_id = random.randint(1, 3)
    )
    product = Product.query.get(order.product_id)
    print(f'product: {product.name} - quantity: {order.quantity} value: {order.quantity * product.price}')
    db.session.add(order)
    db.session.commit()
    return redirect(url_for('main.index'))

@main.route('/api/data/', methods=['GET','POST'])
def getjson():
    if request.method == 'POST':
        data = request.json 
        # check if data is correct
        order = Order(
            quantity = data['quantity'],
            date = datetime.strptime(data['date'], "%Y-%m-%d"),
            customer_id = data['customer_id'],
            product_id = data['product_id']
        )
        print('Received JSON data:', data, order.date, type(order.date))
        print('JSON data received successfully!')
        db.session.add(order)
        db.session.commit()
        new_context = update()
        #print(new_context['this_month_revenue'])
        return redirect(url_for('main.index'))
    else:
        return redirect(url_for('main.index'))
    
@main.route('/temp/')
def temp():
    context = update()
    print(f'Order of today: {context['order_of_today']}')
    return context

def update():
# let assume today = 2026.4.1
    begin_of_today = datetime(2026, 4, 1)
    order_of_today = Order.query.filter(Order.date > begin_of_today).count()
    # this month revenue from all products
    all_month_revenue = Order.get_monthly_earnings()
    this_month_revenue = all_month_revenue[-1][2]
    # loop through months to calculate yearly
    this_year = begin_of_today.year
    # this_year = "2026"
    this_year_revenue = 0
    for month in all_month_revenue:
        if month[0] == this_year:
            this_year_revenue += month[2]

    # calculate product revenue goal MONTHLY
    products = Product.query.all()
    this_month_products_revenue = 0
    this_month_products_goal = 0
    product_data = []
    for product in products:
        name = product.name
        goal = product.monthly_goal
        this_month_products_goal += goal
        revenue = product.revenue_this_month()
        this_month_products_revenue += revenue
        percentage = revenue*100/goal
        # note that revenue_this_month function is calculated by fake date of 2025,5,17
        data = {
            'name': name,
            'percentage' : percentage
        }
        product_data.append(data)
    # calculate MONTHLY REVENUE GOAL = sum(monthly revuenue of all products/ sum of product goals)
    monthly_revenue_percentage = this_month_products_revenue * 100 / this_month_products_goal 

    # draw line chart
    line_chart_data = []
    line_chart_label_number = []
    last_12_months_revenue = all_month_revenue[-12:]
    for m in last_12_months_revenue:
        line_chart_data.append(m[2])
        line_chart_label_number.append(m[1])
    
    line_chart_label = []
    for mn in line_chart_label_number:
        #print(calendar.month_abbr[mn])
        line_chart_label.append(calendar.month_abbr[mn])
    #print(line_chart_label)

    # handle pie chart
    # data {
    #   'label' : ['product 1', 'product 2'],
    #   'percentage' : [45, 55]
    #}

    revenue_per_product = Order.revenue_per_product
    print(revenue_per_product)
    context = {
        "order_of_today" : order_of_today,
        "this_month_revenue": this_month_revenue,
        "this_year_revenue" : this_year_revenue,
        "product_data" : product_data,
        "monthly_revenue_percentage" : monthly_revenue_percentage,
        "line_chart_data" : line_chart_data,
        "line_chart_label" : line_chart_label,
    }

    return context