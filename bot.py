import discord
import sqlite3
import re
import os
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

from datetime import datetime


intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

# Database setup
conn = sqlite3.connect("buddybudget.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT,
    item TEXT,
    price REAL,
    date TEXT
)
""")
conn.commit()

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    content = message.content.lower()

    # Detect "I bought"
    if content.startswith("i bought"):
        match = re.match(r"i bought (.+) (\d+)", content)
        if match:
            item = match.group(1)
            price = float(match.group(2))
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute(
                "INSERT INTO expenses (user, item, price, date) VALUES (?, ?, ?, ?)",
                (str(message.author), item, price, date)
            )
            conn.commit()

            await message.channel.send(f"✅ Saved: {item} - {price}")

    # Show expenses
    if content == "!expenses":
        cursor.execute("SELECT item, price, date FROM expenses WHERE user = ?", (str(message.author),))
        rows = cursor.fetchall()

        if not rows: 
            await message.channel.send("No expenses found.")
        else:
            response = "\n".join([f"{item} - {price} ({date})" for item, price, date in rows])
            await message.channel.send(f"📋 Your expenses:\n{response}")

client.run(TOKEN)