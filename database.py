

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f44311c530ad4975ab4e70f589890af8-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAyMjg2ODMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU3ZGU1LWVlMDEtNzk4ZS1hYmE3LTI4YjZjYTk1NDYyMCJdfSwicnciOnsibnMiOlsiMDE5ZTdkZTUtZWUwMS03OThlLWFiYTctMjhiNmNhOTU0NjIwIl19fSwicmlkIjoiZWQ3ZTMzZjAtNTM2MC00NDRhLWFiM2EtODEzZmY0MDU2ZmIwIn0.VAYddbTtCUjyQu0yGy3_o_2wZLHdFtYQzh21r1sXzudozASpAaqB4xmWNkc0wffkVoNNorXxadcdqPBTwUBFDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

