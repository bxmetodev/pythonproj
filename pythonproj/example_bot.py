# This example requires the 'message_content' intent.

import discord
import os
import csv
from dotenv import load_dotenv

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

def read_spending_csv(filename='spending.csv'):
    """Read spending data from CSV file and return formatted report."""
    try:
        with open(filename, 'r') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header (,,)
            
            report = "**2025 Spending Summary:**\n"
            for row in reader:
                if len(row) >= 3 and row[0]:  # Check if row has data
                    # Parse category (remove "Show details")
                    category = row[0].replace('Show details', '').strip()
                    amount = row[1].strip()
                    percentage = row[2].strip()
                    
                    if category and amount and percentage:
                        report += f"• {category}: {amount} ({percentage})\n"
            
            return report
    except FileNotFoundError:
        return "Error: spending.csv file not found."
    except Exception as e:
        return f"Error reading file: {str(e)}"

@client.event
async def on_ready():
    print(f'We have logged in as {client.user}')

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.content.startswith('$hello'):
        await message.channel.send('Hello!')
    
    if message.content.startswith('$spending'):
        spending_report = read_spending_csv()
        # Split into chunks of 1900 characters (Discord limit is 2000)
        chunks = [spending_report[i:i+1900] for i in range(0, len(spending_report), 1900)]
        for chunk in chunks:
            await message.channel.send(chunk)

token = os.getenv('DISCORD_TOKEN')
if not token:
    raise ValueError('DISCORD_TOKEN not found in .env file')

client.run(token)