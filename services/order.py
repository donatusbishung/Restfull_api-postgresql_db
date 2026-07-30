from models.order import Order
from models.category import Category
from models.order_category import OrderCategory
from models.user import User
from fastapi import HTTPException
from sqlmodel import select
from sqlalchemy.orm import joinedload


def create_order_service(create_order_credentials, session, user):
    
    o = create_order_credentials.model_dump()
    new_order = Order()
    new_order.address = o["address"]
    new_order.weight = o["weight"]
    
    new_order.user = session.get(User, user["sub"])
    
    session.add(new_order)
    session.commit()
    session.refresh(new_order)
    
    if len(o["categories_ids"]) > 0:
        new_order.categories = session.exec(Category).where(Category.id.in_(o["categories_ids"])).all()
    
    # for cat_id in o["categories_ids"]:
    #     oc = OrderCategory()
    #     oc.category_id = int(cat_id)
    #     oc.order_id = new_order.id
        
    #     session.add(oc)
    #     session.commit()
    #     session.refresh(oc)
    session.add(new_order)
    session.commit()
    session.refresh(new_order)

    return new_order

def get_user_orders(user, session):
    statement = select(Order).where(Order.user_id == user["sub"]).options(joinedload(Order.user))
    orders = session.exec(statement).all()
    
    return {
        "orders": orders,
    }
    
def create_category(category, session):
    cat = Category()
    cat.name = category
    cat.slug = category.lower().replace(" ", "-", count=-1)
    
    session.add(cat)
    session.commit()
    session.refresh(cat)
    
    return cat

def get_category_list(session):
    statement = select(Category)
    result = session.exec(statement).all()
    
    return result
    
def get_order_category(session):
    res = select(OrderCategory).options(
        joinedload(OrderCategory.category_id),
        joinedload(OrderCategory.order_id)
    )
    
    value = session.exec(res).all()
    
    return value