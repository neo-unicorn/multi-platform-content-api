from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
# from ..database import Base

# class SocialAccount(Base):
#     __tablename__ = "social_accounts"
#
#     id = Column(Integer, primary_key=True, index=True)
#     platform = Column(String, index=True)
#     username = Column(String)
#     access_token = Column(String) # Encrypted
#     refresh_token = Column(String) # Encrypted
#     owner_id = Column(Integer, ForeignKey("users.id"))
#
#     owner = relationship("User", back_populates="social_accounts")
