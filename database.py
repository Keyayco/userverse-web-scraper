from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///scraped_data.db")
Session = sessionmaker(bind=engine)
session = Session()