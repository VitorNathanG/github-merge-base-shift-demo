# Uso da função `find_user`

```python
from app import find_user, init_db

conn = init_db()
users = find_user(conn, "bob")
```
