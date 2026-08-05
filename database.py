from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# SQLALCHEMY_DATABASE_URL = 'sqlite:///./todosapp.db'
#SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:3june2010@localhost/TodoAppDatabase'  # Update with your PostgreSQL connection details
#SQLALCHEMY_DATABASE_URL = 'mysql+pymysql://root:3june2010@127.0.0.1:3306/TodoAppDatabase'  # Update with your MySQL connection details
SQLALCHEMY_DATABASE_URL = 'postgresql://postgres.mpzdhvwoihcahkjcevus:3June2919sitakund@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres'

engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


