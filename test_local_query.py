from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.user import User
from urllib.parse import quote_plus

try:
    encoded_pass = quote_plus("Metricvibes@2026")
    engine = create_engine(f"mysql+pymysql://u432718683_Smart_Invoice:{encoded_pass}@194.59.164.121:3306/u432718683_Smart_Invoice")
    Session = sessionmaker(bind=engine)
    session = Session()
    
    user = session.query(User).filter(User.username == 'admin').first()
    if user:
        print(f"User found: {user.username}, Hash: {user.password_hash}")
    else:
        print("User not found!")
except Exception as e:
    print(f"DB Error: {e}")
