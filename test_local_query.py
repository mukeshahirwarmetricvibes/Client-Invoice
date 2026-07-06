from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.user import User

try:
    engine = create_engine("mysql+pymysql://u432718683_Smart_Invoice:Metricvibes@2026@194.59.164.121/u432718683_Smart_Invoice")
    Session = sessionmaker(bind=engine)
    session = Session()
    
    user = session.query(User).filter(User.username == 'admin').first()
    if user:
        print(f"User found: {user.username}, Hash: {user.password_hash}")
    else:
        print("User not found!")
except Exception as e:
    print(f"DB Error: {e}")
