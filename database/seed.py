# dummy data for database
import asyncio
import random
from faker import Faker
from database.models import Todo
from database.db import AsyncSessionLocal, init_db
from sqlalchemy import select, func, Select

fake = Faker("tr_TR")  # Türkçe veriler için

async def seed_todos(count: int = 500):

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(func.count()).select_from(Todo))
        existing = result.scalar()
        
        if existing > 0:
            print(f"⏭️ Zaten {existing} kayıt var, seed atlandı.")
            return
        todos = []
        for _ in range(count):
            todo = Todo(
                name=fake.sentence(nb_words=4)[:50],          # max 50 char
                description=fake.paragraph() if random.random() > 0.3 else None,
                done=random.choice([True, False]),
            )
            todos.append(todo)
        
        session.add_all(todos)  # bulk insert - tek tek add'den çok daha hızlı
        await session.commit()
        print(f"✅ {count} todo başarıyla eklendi.")


def run():
    asyncio.run(seed_todos(500))

if __name__ == "__main__":
    run()