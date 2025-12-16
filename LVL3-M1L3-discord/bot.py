import discord
from discord.ext import commands
from config import token  # Token bot disimpan terpisah

# ===== INTENTS =====
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

# ===== BOT READY =====
@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name}')

# ===== COMMAND =====
@bot.command()
async def start(ctx):
    await ctx.send("Hi! I'm a chat manager bot!")

# ===== MANUAL BAN COMMAND =====
@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member = None):
    if not member:
        await ctx.send("Use: `!ban @user`")
        return

    if ctx.author.top_role <= member.top_role:
        await ctx.send("You cannot ban a user with equal or higher role.")
        return

    await ctx.guild.ban(member, reason="Manual ban command")
    await ctx.send(f"🚫 User **{member.name}** was banned.")

@ban.error
async def ban_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ You do not have permission to ban members.")
    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("❌ User not found.")

# ===== WELCOME MESSAGE =====
@bot.event
async def on_member_join(member):
    for channel in member.guild.text_channels:
        if channel.permissions_for(member.guild.me).send_messages:
            await channel.send(f"👋 Selamat datang, {member.mention}!")
            break

# ===== AUTO MODERATION =====
@bot.event
async def on_message(message):
    # Abaikan pesan dari bot
    if message.author.bot:
        return

    # Auto-ban jika kirim link
    if "https://" in message.content:
        try:
            await message.guild.ban(
                message.author,
                reason="Auto-ban: sending links"
            )
            await message.channel.send(
                f"🚫 {message.author.mention} diblokir karena mengirim link!"
            )
        except discord.Forbidden:
            await message.channel.send(
                "❌ Bot tidak punya izin untuk ban user ini."
            )

    # Penting: agar command tetap bisa dipakai
    await bot.process_commands(message)

# ===== RUN BOT =====
bot.run(token)

