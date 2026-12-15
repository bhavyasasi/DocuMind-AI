
from db import get_all_chats

chats = get_all_chats()

print("All Chat Conversations:")

for chat in chats:
    print(dict(chat))
