from app.core.database import engine
from sqlalchemy import inspect, text

inspector = inspect(engine)
columns = [c['name'] for c in inspector.get_columns('users')]
print('Users表字段:', columns)

conn = engine.connect()
result = conn.execute(text('DESCRIBE users'))
print('\nUsers表结构:')
for row in result:
    print(f'  {row[0]:20} {row[1]:20} {row[2]:5} {row[3]:5} {row[4]:20} {row[5]:20}')
