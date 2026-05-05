import discord
import aiohttp
import re
from collections import defaultdict
from datetime import datetime

USER_TOKEN = "paste_your_token"
WEBHOOK_URL = "paste_webhook_id"
SOURCE_CHANNEL_ID = paste_channel_id

# Track link counts per user
link_counts = defaultdict(lambda: defaultdict(int))

# Track users who have been flagged (to avoid spam)
flagged_users = set()

class Forwarder(discord.Client):
    async def on_ready(self):
        print("="*50)
        print(f"✅ Steal a Brainrot Monitor Online!")
        print(f"📡 Logged in as: {self.user}")
        print(f"🎯 Monitoring channel: {SOURCE_CHANNEL_ID}")
        print(f"🔗 Filtering: Roblox share codes (steal a brainrot private servers)")
        print(f"⚠️ Flag threshold: 5 same links = REVERSE MOREIRA ALERT")
        print("="*50)
    
    async def on_message(self, message):
        # Ignore own messages
        if message.author.id == self.user.id:
            return
        
        # Only monitor specific channel
        if message.channel.id != SOURCE_CHANNEL_ID:
            return
        
        # Pattern for Roblox share code links (steal a brainrot private servers)
        brainrot_pattern = r'https?://(?:www\.)?roblox\.com/share\?code=[A-Za-z0-9_-]+'
        
        found_links = re.findall(brainrot_pattern, message.content, re.IGNORECASE)
        
        if not found_links:
            return
        
        print(f"\n📨 Found {len(found_links)} brainrot private server link(s) from {message.author.display_name}")
        
        # Process each link
        for link in found_links:
            # Clean up the link
            link = link.rstrip('.,!?;:')
            
            # Extract the code for display
            code_match = re.search(r'code=([A-Za-z0-9_-]+)', link)
            code = code_match.group(1) if code_match else "unknown"
            
            # Update link count for this user
            link_counts[message.author.id][link] += 1
            count = link_counts[message.author.id][link]
            
            # Check for flag condition (5 or more of same link)
            is_flagged = count >= 5
            
            # Send pretty embed with flag status
            await self.send_pretty_embed(link, message.author, count, is_flagged, code)
            print(f"   📤 Forwarded: {code} (#{count})")
            
            # Additional console alert for flagged users
            if is_flagged and message.author.id not in flagged_users:
                print(f"   ⚠️⚠️⚠️ REVERSE MOREIRA POSSIBILITY! {message.author.display_name} sent #{count} of code: {code}")
                flagged_users.add(message.author.id)
    
    async def send_pretty_embed(self, link, author, count, is_flagged, code):
        """Send a formatted embed message to the webhook"""
        
        # Choose color based on flag status
        color = 0xFF0000 if is_flagged else 0x00FF00  # Red if flagged, Green if normal
        
        # Create title with flag warning if needed
        title = "🎮 Steal a Brainrot - Private Server Link"
        if is_flagged:
            title = "🚨 REVERSE MOREIRA POSSIBILITY! 🚨"
        
        # Create embed
        embed = discord.Embed(
            title=title,
            url=link,
            description=f"**{author.display_name}** shared a steal a brainrot private server invite!",
            color=color,
            timestamp=datetime.utcnow()
        )
        
        # Add the actual link (removed Share Code section)
        embed.add_field(name="🔗 Join Link", value=f"[Click to join private server]({link})", inline=False)
        
        # Show how many times this user has sent this link
        times_text = "time" if count == 1 else "times"
        embed.add_field(name="📊 Times Sent by this User", value=f"{count} {times_text}", inline=True)
        
        # Add flag warning if applicable
        if is_flagged:
            embed.add_field(
                name="⚠️ FLAG DETECTED ⚠️", 
                value=f"**{author.display_name}** has sent this same private server code **{count} times**.\n**REVERSE MOREIRA POSSIBILITY!**", 
                inline=False
            )
        
        # Add user info with avatar
        embed.set_author(
            name=author.display_name,
            icon_url=author.avatar.url if author.avatar else None
        )
        
        # Add thumbnail (Roblox logo)
        embed.set_thumbnail(url="https://upload.wikimedia.org/wikipedia/commons/thumb/d/d8/Roblox_Logo_2022.svg/1200px-Roblox_Logo_2022.svg.png")
        
        # Add footer
        footer_text = "Steal a Brainrot Monitor | Private Server Tracker"
        if is_flagged:
            footer_text = "🚨 REVERSE MOREIRA DETECTION ACTIVE 🚨"
        
        embed.set_footer(
            text=footer_text,
            icon_url="https://cdn.discordapp.com/emojis/781963782836453378.png"
        )
        
        # Send through webhook
        async with aiohttp.ClientSession() as session:
            webhook = discord.Webhook.from_url(WEBHOOK_URL, session=session)
            
            # No @everyone ping
            content = None
            
            try:
                await webhook.send(
                    content=content,
                    embed=embed, 
                    username="Brainrot Monitor", 
                    avatar_url=author.avatar.url if author.avatar else None
                )
            except Exception as e:
                # Fallback to plain text if embed fails
                flag_text = " 🚨 REVERSE MOREIRA POSSIBILITY! 🚨" if is_flagged else ""
                await webhook.send(f"🎮 **{author.display_name}** shared private server code: `{code}` (Sent {count} times){flag_text}\n{link}")

client = Forwarder()
client.run(USER_TOKEN)
