from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
# from ..database import Base # This will be created later

# class User(Base):
#     __tablename__ = "users"
#
#     id = Column(Integer, primary_key=True, index=True)
#     email = Column(String, unique=True, index=True)
#     hashed_password = Column(String)
#
#     social_accounts = relationship("SocialAccount", back_populates="owner")
