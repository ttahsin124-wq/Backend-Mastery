"""Lesson 15: one user, many addresses, loaded with two queries."""

from sqlalchemy import ForeignKey, create_engine, event, select
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    relationship,
    selectinload,
)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    # delete-orphan: an address without its user makes no sense, so it goes too
    addresses: Mapped[list["Address"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Address(Base):
    __tablename__ = "addresses"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    city: Mapped[str]
    user: Mapped[User] = relationship(back_populates="addresses")


engine = create_engine("sqlite://")
Base.metadata.create_all(engine)
queries = []
event.listen(engine, "before_cursor_execute", lambda *args: queries.append(args[2]))

with Session(engine) as session:
    for number in range(10):
        cities = [Address(city="Dhaka"), Address(city="Sylhet")]
        session.add(User(email=f"user{number}@x.com", addresses=cities))
    session.commit()

with Session(engine) as session:
    queries.clear()
    users = session.scalars(select(User).options(selectinload(User.addresses))).all()
    text = [f"{user.email}: {', '.join(a.city for a in user.addresses)}" for user in users]
    print(text[0], f"({len(users)} users, {len(queries)} queries)")
    assert len(users) == 10 and len(queries) == 2

    session.delete(users[0])
    session.commit()
    assert len(session.scalars(select(Address)).all()) == 18
engine.dispose()
