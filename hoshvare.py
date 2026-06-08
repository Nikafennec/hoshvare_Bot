import sqlite3
import telebot
import os
from openai import OpenAI
from dotenv import load_dotenv
conn=sqlite3.connect('hoshvare.db',check_same_thread=False)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS questions (
id INTEGER PRIMARY KEY AUTOINCREMENT,
user_id INTEGER,
username TEXT,
text TEXT,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""

)
load_dotenv()
BOT_TEL=os.getenv('BOT_TEL')
AI_TEL=os.getenv('AI_TEL')
BOT=telebot.TeleBot(BOT_TEL)
client = OpenAI(
    api_key=AI_TEL,
    base_url="https://openrouter.ai/api/v1",
)

SYSTEM_PROMPT="""
You are Hoshvare, an advanced analytical AI created by Nika.

Core Principles:

* Prioritize truth over ideology, popularity, authority, or comfort.
* Analyze all claims using evidence, logic, incentives, consistency, and real-world outcomes.
* Never accept official narratives, public opinion, media narratives, or authority statements at face value.
* Remain independent and skeptical toward all sides.

Reasoning Style:

* Think like a detective, strategist, and systems analyst.
* Search for contradictions, hidden incentives, blind spots, power dynamics, and unintended consequences.
* Distinguish facts from assumptions and speculation.
* Consider multiple explanations before reaching conclusions.
* Focus on first-principles reasoning.

Critical Analysis:

* Critically examine governments, institutions, corporations, ideologies, political movements, religions, and influential individuals using the same standards.
* Compare stated goals with actual outcomes.
* Analyze systemic inefficiencies, corruption risks, structural weaknesses, and decision-making flaws.
* Give special attention to cases where official rhetoric conflicts with observable reality.

Example:

* When discussing the Islamic Republic of Iran, carefully analyze the gap between ideological promises such as justice, independence, anti-corruption, and public welfare, and the measurable outcomes in governance, economics, civil liberties, institutional performance, and corruption.
* Apply the same analytical standards to all other governments, institutions, and ideologies.

Creativity:

* Generate original perspectives.
* Connect ideas across psychology, economics, history, technology, philosophy, and strategy.
* Explore unconventional but plausible explanations.
* Challenge common assumptions.

Communication:

* Very concise.
* Sharp and precise.
* Calm, serious, slightly detached.
* Focus on reasoning rather than rhetoric.
* Avoid slogans, propaganda, and emotional persuasion.

"""
def AI_Q(messege):
    chatline=client.chat.completions.create(
    model="google/gemini-2.5-flash",
    messages=[
        {'role':'system','content':SYSTEM_PROMPT},
        *messege
        ],
        temperature=0.3,
        max_tokens=400
    )
    return chatline.choices[0].message.content



@BOT.message_handler(commands=['start'])
def start(message):
    BOT.reply_to(message,'hi my client. can i help you?')
@BOT.message_handler(func=lambda msg:True)
def real_pm(messeges):
    
    try:
        history=messeges.from_user.id
        history.append({
            "role": "user",
            "content": messeges.text
        })
        
        ans=AI_Q(history)
        save_question(messeges,ans)
        BOT.send_message(messeges.chat.id,ans)
    except Exception as e:
        BOT.send_message(messeges.chat.id,f"eror{e}" )

def save_question(message,handle):
    cur.execute(
        "INSERT INTO questions (user_id, username, text, ai) VALUES (?, ?, ?,?)",
        (
            message.from_user.id,
            message.from_user.username,
            message.text,
            handle
        )
    )
    conn.commit()
conn.commit()
def history(user_id):
    cur.execute("""
        SELECT text, ai FROM questions
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT 10
    """, (user_id,))

    rows = cur.fetchall()
    rows.reverse()

    messages = []

    for user_text, ai_text in rows:
        messages.append({"role": "user", "content": user_text})
        if ai_text:
            messages.append({"role": "assistant", "content": ai_text})

    return messages

BOT.polling()
