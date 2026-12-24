"""SQLAlchemy 2 style, and the N+1 problem measured."""

from sqlalchemy import ForeignKey, create_engine, event, func, select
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
    nickname: Mapped[str | None]  # "| None" makes the column nullable
    orders: Mapped[list["Order"]] = relationship(back_populates="user")


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    amount: Mapped[int]
    user: Mapped[User] = relationship(back_populates="orders")


engine = create_engine("sqlite://")
Base.metadata.create_all(engine)  # fine for learning; use Alembic in real projects

query_count = 0


@event.listens_for(engine, "before_cursor_execute")
def count_queries(*_args) -> None:
    global query_count
    query_count += 1


with Session(engine) as session:
    for number in range(1, 21):
        user = User(email=f"user{number}@x.com")
        user.orders = [Order(amount=100 * number), Order(amount=50)]
        session.add(user)
    session.commit()

with Session(engine) as session:
    query_count = 0
    for user in session.scalars(select(User)):
        len(user.orders)  # looks innocent, runs a query every time
    slow = query_count

with Session(engine) as session:
    query_count = 0
    for user in session.scalars(select(User).options(selectinload(User.orders))):
        len(user.orders)
    fast = query_count

print(f"20 users -> without loading: {slow} queries, with selectinload: {fast} queries")
assert slow == 21 and fast == 2

with Session(engine) as session:
    best = session.execute(
        select(User.email, func.sum(Order.amount).label("total"))
        .join(User.orders)
        .group_by(User.id)
        .order_by(func.sum(Order.amount).desc())
        .limit(3)
    ).all()
    print("best customers:", [tuple(row) for row in best])
    assert best[0].total == 2050
