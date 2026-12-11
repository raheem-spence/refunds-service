from app.db import Base, engine
from app import models

Base.metadata.create_all(engine)
print("tables created")