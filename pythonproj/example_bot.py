# This example requires the 'message_content' intent.

import discord
import os
import csv
import requests
from dotenv import load_dotenv
from strava_oauth import get_authorization_url, make_strava_request
from supabase import create_client

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)
thoughts_list = []

supabase_url = os.getenv('SUPABASE_URL')
supabase_key = os.getenv('SUPABASE_KEY')
supabase = None

if supabase_url and supabase_key:
    try:
        supabase = create_client(supabase_url, supabase_key)
    except Exception:
        supabase = None


def add_thought(thought, author):
    """Store a thought in Supabase when configured, otherwise fallback to memory."""
    if supabase:
        try:
            supabase.table('thoughts').insert({
                'content': thought,
                'author': author
            }).execute()
            return True, "Thought saved to Supabase."
        except Exception as e:
            return False, f"Failed to save to Supabase: {str(e)}"

    thoughts_list.append(thought)
    return True, f"Saved thought #{len(thoughts_list)}"


def list_thoughts():
    """List thoughts from Supabase when configured, otherwise from memory."""
    if supabase:
        try:
            response = (
                supabase
                .table('thoughts')
                .select('content,author,created_at')
                .order('created_at', desc=False)
                .execute()
            )
            return response.data or []
        except Exception:
            return []

    return [{'content': thought, 'author': 'local'} for thought in thoughts_list]


def clear_thoughts():
    """Clear thoughts in Supabase when configured, otherwise from memory."""
    if supabase:
        try:
            supabase.table('thoughts').delete().neq('id', 0).execute()
            return True
        except Exception:
            return False

    thoughts_list.clear()
    return True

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

def get_strava_athlete():
    """Fetch athlete data from Strava API using OAuth 2."""
    try:
        data = make_strava_request('/athlete')
        if data:
            return f"**Strava Athlete Info:**\n" \
                   f"Name: {data.get('firstname')} {data.get('lastname')}\n" \
                   f"City: {data.get('city')}\n" \
                   f"State: {data.get('state')}\n" \
                   f"Country: {data.get('country')}\n" \
                   f"Total Followers: {data.get('follower_count')}"
        else:
            return "Error: Could not fetch Strava data. Please authorize first with `$strava_auth`"
    except Exception as e:
        return f"Error fetching Strava data: {str(e)}"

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

    if message.content.startswith('$thoughts'):
        thought_input = message.content[len('$thoughts'):].strip()

        if not thought_input:
            await message.channel.send(
                "Use `$thoughts <your thought>` to add one, "
                "`$thoughts list` to view all, or `$thoughts clear` to clear."
            )
            return

        if thought_input.lower() == 'list':
            all_thoughts = list_thoughts()

            if not all_thoughts:
                await message.channel.send("No thoughts saved yet.")
            else:
                formatted = "\n".join(
                    [
                        f"{index + 1}. {item.get('content')}"
                        f" (by {item.get('author', 'unknown')})"
                        for index, item in enumerate(all_thoughts)
                    ]
                )
                await message.channel.send(f"**Thoughts List:**\n{formatted}")
            return

        if thought_input.lower() == 'clear':
            if clear_thoughts():
                await message.channel.send("Thoughts list cleared.")
            else:
                await message.channel.send("Could not clear thoughts from Supabase.")
            return

        success, save_message = add_thought(thought_input, str(message.author))
        if success:
            await message.channel.send(f"{save_message}: {thought_input}")
        else:
            await message.channel.send(save_message)
        return
    
    if message.content.startswith('$strava_auth'):
        auth_url = get_authorization_url()
        await message.channel.send(
            f"Click here to authorize Strava:\n{auth_url}\n\n"
            f"After authorizing, your tokens will be saved."
        )

    if message.content.startswith('$strava'):
        strava_info = get_strava_athlete()
        await message.channel.send(strava_info)

token = os.getenv('DISCORD_TOKEN')
if not token:
    raise ValueError('DISCORD_TOKEN not found in .env file')

client.run(token)