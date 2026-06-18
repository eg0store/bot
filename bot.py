import discord
from discord.ext import commands
import asyncio
import os

# ========================
# إعدادات البوت
# ========================
TOKEN = os.environ.get("DISCORD_TOKEN")  # حط التوكن في Railway كـ Environment Variable

intents = discord.Intents.default()
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ========================
# السيرفر الجديد - عدّل هنا زي ما تحب
# ========================
NEW_SERVER_STRUCTURE = {
    "categories": [
        {
            "name": "📢 الإعلانات",
            "channels": [
                {"name": "📣-إعلانات", "type": "text"},
                {"name": "📋-قوانين", "type": "text"},
            ]
        },
        {
            "name": "💬 العام",
            "channels": [
                {"name": "👋-ترحيب", "type": "text"},
                {"name": "💬-دردشة-عامة", "type": "text"},
                {"name": "🤣-صور-وميمز", "type": "text"},
            ]
        },
        {
            "name": "🎮 الألعاب",
            "channels": [
                {"name": "🎮-عام-الألعاب", "type": "text"},
                {"name": "🎙-صوت-عام", "type": "voice"},
                {"name": "🎮-صوت-الألعاب", "type": "voice"},
            ]
        },
        {
            "name": "🔒 الإدارة",
            "channels": [
                {"name": "⚙️-سجل-الأحداث", "type": "text"},
                {"name": "🔧-بوتات", "type": "text"},
            ]
        },
    ],
    "roles": [
        {"name": "👑 المالك",       "color": 0xFFD700, "hoist": True, "permissions": discord.Permissions.all()},
        {"name": "🛡️ المشرفين",    "color": 0xFF4444, "hoist": True, "permissions": discord.Permissions(administrator=True)},
        {"name": "🔨 المودريتور",   "color": 0xFF8C00, "hoist": True, "permissions": discord.Permissions(manage_messages=True, kick_members=True, mute_members=True)},
        {"name": "⭐ VIP",          "color": 0x9B59B6, "hoist": True, "permissions": discord.Permissions(send_messages=True, read_messages=True)},
        {"name": "✅ عضو موثوق",    "color": 0x2ECC71, "hoist": True, "permissions": discord.Permissions(send_messages=True, read_messages=True)},
        {"name": "👤 عضو",          "color": 0x3498DB, "hoist": False, "permissions": discord.Permissions(send_messages=True, read_messages=True)},
    ]
}

# ========================
# أوامر البوت
# ========================

@bot.event
async def on_ready():
    print(f"✅ البوت شغال: {bot.user}")
    print(f"📡 متصل بـ {len(bot.guilds)} سيرفر")


@bot.command(name="reset")
@commands.has_permissions(administrator=True)
async def reset_server(ctx):
    """
    الأمر الرئيسي: !reset
    يمسح كل شيء ويعيد بناء السيرفر
    """
    guild = ctx.guild

    # تأكيد قبل البدء
    confirm_msg = await ctx.send(
        "⚠️ **تحذير خطير!**\n"
        "هذا الأمر هيمسح **كل الرومات والرولات** ويعيد بناء السيرفر من الصفر!\n\n"
        "✅ اكتب `نعم` للتأكيد\n"
        "❌ اكتب أي حاجة تانية للإلغاء\n\n"
        "⏳ عندك 30 ثانية للرد..."
    )

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel

    try:
        reply = await bot.wait_for("message", check=check, timeout=30)
    except asyncio.TimeoutError:
        await ctx.send("❌ انتهى الوقت. تم إلغاء العملية.")
        return

    if reply.content.strip() != "نعم":
        await ctx.send("❌ تم إلغاء العملية.")
        return

    status_msg = await ctx.send("🔄 جاري تنظيف السيرفر...")

    # ========================
    # المرحلة 1: مسح الرومات
    # ========================
    await status_msg.edit(content="🗑️ جاري مسح الرومات...")
    deleted_channels = 0
    for channel in guild.channels:
        try:
            await channel.delete(reason="Server Reset")
            deleted_channels += 1
            await asyncio.sleep(0.5)  # تفادي Rate Limit
        except Exception as e:
            print(f"خطأ في مسح {channel.name}: {e}")

    print(f"✅ تم مسح {deleted_channels} روم")

    # ========================
    # المرحلة 2: مسح الرولات
    # ========================
    roles_to_delete = [
        r for r in guild.roles
        if not r.is_default() and not r.managed and r != guild.me.top_role
    ]
    deleted_roles = 0
    for role in roles_to_delete:
        try:
            await role.delete(reason="Server Reset")
            deleted_roles += 1
            await asyncio.sleep(0.5)
        except Exception as e:
            print(f"خطأ في مسح {role.name}: {e}")

    print(f"✅ تم مسح {deleted_roles} رول")

    # ========================
    # المرحلة 3: إنشاء الرولات الجديدة
    # ========================
    created_roles = {}
    for role_data in NEW_SERVER_STRUCTURE["roles"]:
        try:
            new_role = await guild.create_role(
                name=role_data["name"],
                color=discord.Color(role_data["color"]),
                hoist=role_data["hoist"],
                permissions=role_data["permissions"],
                reason="Server Reset - New Structure"
            )
            created_roles[role_data["name"]] = new_role
            await asyncio.sleep(0.5)
            print(f"✅ تم إنشاء رول: {role_data['name']}")
        except Exception as e:
            print(f"خطأ في إنشاء رول {role_data['name']}: {e}")

    # ========================
    # المرحلة 4: إنشاء الكاتيجوري والرومات
    # ========================
    for cat_data in NEW_SERVER_STRUCTURE["categories"]:
        try:
            category = await guild.create_category(cat_data["name"], reason="Server Reset")
            await asyncio.sleep(0.5)

            for ch_data in cat_data["channels"]:
                try:
                    if ch_data["type"] == "text":
                        await guild.create_text_channel(
                            ch_data["name"],
                            category=category,
                            reason="Server Reset"
                        )
                    elif ch_data["type"] == "voice":
                        await guild.create_voice_channel(
                            ch_data["name"],
                            category=category,
                            reason="Server Reset"
                        )
                    await asyncio.sleep(0.5)
                    print(f"✅ تم إنشاء روم: {ch_data['name']}")
                except Exception as e:
                    print(f"خطأ في إنشاء روم {ch_data['name']}: {e}")

        except Exception as e:
            print(f"خطأ في إنشاء كاتيجوري {cat_data['name']}: {e}")

    # ========================
    # رسالة النجاح في أول روم
    # ========================
    text_channels = [c for c in guild.text_channels]
    if text_channels:
        first_channel = text_channels[0]
        await first_channel.send(
            "🎉 **تم إعادة بناء السيرفر بنجاح!**\n\n"
            f"✅ تم مسح **{deleted_channels}** روم قديم\n"
            f"✅ تم مسح **{deleted_roles}** رول قديم\n"
            f"✅ تم إنشاء **{len(NEW_SERVER_STRUCTURE['roles'])}** رول جديد\n"
            f"✅ تم إنشاء **{sum(len(c['channels']) for c in NEW_SERVER_STRUCTURE['categories'])}** روم جديد\n\n"
            "🚀 السيرفر جاهز!"
        )

    print("✅ تم إعادة بناء السيرفر بنجاح!")


@bot.command(name="preview")
@commands.has_permissions(administrator=True)
async def preview_structure(ctx):
    """!preview - اعرض هيكل السيرفر الجديد قبل التطبيق"""
    embed = discord.Embed(
        title="📋 هيكل السيرفر الجديد",
        color=0x3498DB
    )

    roles_text = "\n".join([f"• {r['name']}" for r in NEW_SERVER_STRUCTURE["roles"]])
    embed.add_field(name="🎭 الرولات", value=roles_text, inline=False)

    for cat in NEW_SERVER_STRUCTURE["categories"]:
        channels_text = "\n".join([
            f"{'📝' if c['type'] == 'text' else '🔊'} {c['name']}"
            for c in cat["channels"]
        ])
        embed.add_field(name=f"📁 {cat['name']}", value=channels_text, inline=True)

    await ctx.send(embed=embed)


@reset_server.error
async def reset_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ محتاج صلاحيات **Administrator** عشان تستخدم هذا الأمر!")


# ========================
# تشغيل البوت
# ========================
if __name__ == "__main__":
    if not TOKEN:
        print("❌ خطأ: مش لاقي DISCORD_TOKEN في Environment Variables!")
        print("حط التوكن في Railway كـ: DISCORD_TOKEN=your_token_here")
    else:
        bot.run(TOKEN)
