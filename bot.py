"""بوت GHOSTS — أوامر ديسكورد + ترحيب فالخاص.

كيتشغل مع نفس خدمة Render ديال الموقع (thread)، وكيتفعل غير إلا كان
DISCORD_BOT_TOKEN مضبوط فـ Environment Variables.

الأوامر:
  /dm  → صيفط رسالة فالخاص لأي واحد (غير للاونر / اللي مسموح ليهم)

الأحداث:
  عضو جديد → كيوصلو رسالة ترحيب فالخاص.
"""

import asyncio
import os

import discord
from discord import app_commands

# ---------------- الإعدادات ----------------
SITE_URL = os.environ.get("SITE_URL", "https://my-site-iz0h.onrender.com").rstrip("/")

# الاونر (R.AMI) + أي IDs زايدة مفصولة بفاصلة فـ DM_ALLOWED_IDS
_owner = os.environ.get("OWNER_DISCORD_ID", "1562196582026182675").strip()
_allowed_raw = os.environ.get("DM_ALLOWED_IDS", _owner)
ALLOWED_IDS = set()
for _part in _allowed_raw.split(","):
    _part = _part.strip()
    if _part.isdigit():
        ALLOWED_IDS.add(int(_part))

GUILD_ID = os.environ.get("GUILD_ID", "").strip()

WELCOME_TEXT = (
    "👻 **مرحبا بيك فسيرفر GHOSTS**\n\n"
    "نتمناو ليك وقت زوين معانا.\n"
    "• قرا القوانين باش تبقى معانا\n"
    "• عرّف براسك فالروم ديال الترحيب\n"
    "• إلا احتجت مساعدة، نادي أي أدمن\n\n"
    f"🌐 الموقع: {SITE_URL}\n"
    "🚪 كاين باب مخفي… إلا سمعت الهمسات."
)


class GhostBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True  # ضروري باش نعرفو ملي كيدخل عضو جديد
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        @self.tree.command(name="dm", description="صيفط رسالة فالخاص لأي واحد")
        @app_commands.describe(user="الشخص اللي بغيتي تصيفط ليه", message="نص الرسالة")
        async def dm(interaction: discord.Interaction, user: discord.User, message: str):
            if interaction.user.id not in ALLOWED_IDS:
                await interaction.response.send_message(
                    "🚫 هاد الأمر غير للاونر.", ephemeral=True)
                return
            if user.bot:
                await interaction.response.send_message(
                    "🤖 ما يمكنش نصيفطو رسالة لبوت.", ephemeral=True)
                return

            text = message.strip()[:1800]
            if not text:
                await interaction.response.send_message(
                    "✍️ كتب شي رسالة.", ephemeral=True)
                return

            await interaction.response.defer(ephemeral=True, thinking=True)
            try:
                await user.send(f"📩 **رسالة من إدارة GHOSTS**\n\n{text}")
            except discord.Forbidden:
                await interaction.followup.send(
                    f"❌ الخاص ديال {user} مسدود ولا ما كيقبلش الرسائل.", ephemeral=True)
            except discord.HTTPException:
                await interaction.followup.send(
                    "⚠️ ما قدرتش نصيفط دابا. عاود من بعد شوية.", ephemeral=True)
            else:
                await interaction.followup.send(
                    f"✅ صيفطت الرسالة لـ {user.mention}.", ephemeral=True)

        # إلا حطيتي GUILD_ID، الأوامر كيبانو دغيا فالسيرفر
        if GUILD_ID.isdigit():
            guild = discord.Object(id=int(GUILD_ID))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

    async def on_ready(self):
        print(f"[bot] logged in as {self.user} ({self.user.id})", flush=True)
        print(f"[bot] allowed DM ids: {sorted(ALLOWED_IDS)}", flush=True)

    async def on_member_join(self, member: discord.Member):
        if member.bot:
            return
        try:
            await member.send(WELCOME_TEXT)
            print(f"[bot] welcome DM sent to {member} ({member.id})", flush=True)
        except discord.Forbidden:
            print(f"[bot] welcome DM blocked for {member} ({member.id})", flush=True)
        except discord.HTTPException as e:
            print(f"[bot] welcome DM failed for {member}: {e}", flush=True)


def run_bot(token: str):
    """كيتبلوكا فـ thread بوحدو، بلا ما يوقف الموقع."""
    try:
        asyncio.run(GhostBot().start(token))
    except Exception as e:  # توكن غالط، انقطاع، إلخ.
        print(f"[bot] stopped: {type(e).__name__}: {e}", flush=True)
