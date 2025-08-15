from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, DateTime, Text, ForeignKey, UniqueConstraint, func
from .db import Base

class Subscriber(Base):
    __tablename__ = "subscribers"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    confirmed: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped = mapped_column(DateTime(timezone=True), server_default=func.now())
    last_sent_at: Mapped[str] = mapped_column(String(50), default="")
    topics = relationship("SubscriberTopic", back_populates="subscriber", cascade="all, delete-orphan")

class SubscriberTopic(Base):
    __tablename__ = "subscriber_topics"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    subscriber_id: Mapped[int] = mapped_column(ForeignKey("subscribers.id", ondelete="CASCADE"), index=True)
    topic_name: Mapped[str] = mapped_column(String(200), index=True)
    subscriber = relationship("Subscriber", back_populates="topics")
    __table_args__ = (UniqueConstraint("subscriber_id","topic_name",name="uq_sub_topic"),)

class Topic(Base):
    __tablename__ = "topics"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, index=True)

class Article(Base):
    __tablename__ = "articles"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(500))
    description: Mapped[str] = mapped_column(Text, default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    url: Mapped[str] = mapped_column(String(1000))
    source: Mapped[str] = mapped_column(String(200), default="")
    published_at: Mapped[str] = mapped_column(String(50), default="")

class Delivery(Base):
    __tablename__ = "deliveries"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    subscriber_id: Mapped[int] = mapped_column(ForeignKey("subscribers.id", ondelete="CASCADE"), index=True)
    sent_at: Mapped[str] = mapped_column(String(50), index=True)
    topics_csv: Mapped[str] = mapped_column(String(1000), default="")

class DeliveryItem(Base):
    __tablename__ = "delivery_items"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    delivery_id: Mapped[int] = mapped_column(ForeignKey("deliveries.id", ondelete="CASCADE"), index=True)
    topic: Mapped[str] = mapped_column(String(200))
    title: Mapped[str] = mapped_column(String(500))
    url: Mapped[str] = mapped_column(String(1000))

class Event(Base):
    __tablename__ = "events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    delivery_id: Mapped[int] = mapped_column(ForeignKey("deliveries.id", ondelete="CASCADE"), index=True)
    type: Mapped[str] = mapped_column(String(20))  # 'open' | 'click'
    created_at: Mapped = mapped_column(DateTime(timezone=True), server_default=func.now())
    target_url: Mapped[str] = mapped_column(String(1000), default="")

class Suppression(Base):
    __tablename__ = "suppressions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    provider: Mapped[str] = mapped_column(String(40), default="")
    reason: Mapped[str] = mapped_column(String(200), default="")
    detail: Mapped[str] = mapped_column(Text, default="")
    event_time: Mapped[str] = mapped_column(String(50), default="")
