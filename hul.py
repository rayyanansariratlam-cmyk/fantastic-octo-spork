import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler
)
import json
import os
from datetime import datetime, timedelta
import random
import hashlib

# ================= CONFIG =================
BOT_TOKEN = "8603867683:AAHG3li1yqf2WnyiopKB10kd7C_A--V9pu8"
ADMIN_ID = 8170952537
CHANNEL_LINK = "https://t.me/Rayyan_Hacks"
QR_IMAGE_URL = "https://kommodo.ai/i/qF4FLWL7wK3SjLsyNmH1"
SUPPORT_USERNAME = "@RayyanDevx"

# States
(SENDING_KEY, ADMIN_MSG_USER, ADMIN_MSG_TEXT, REBRAND_NAME, REBRAND_LOGO, 
 REBRAND_PRICE, RESELL_PRICE, ADD_APK, REMOVE_APK, APK_LINK, 
 PRICE_REBRAND, PRICE_RESELL, BROADCAST_MSG, VERIFY_CODE, 
 APK_DETAILS, EDIT_APK, RESELL_KEY_GEN) = range(17)

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ================= ADVANCED DATABASE =================
class AdvancedDatabase:
    def __init__(self, filename="adv_data.json"):
        self.filename = filename
        self.load_data()
    
    def load_data(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                self.data = json.load(f)
        else:
            self.data = {
                "users": {},
                "stats": {
                    "total_approved": 0,
                    "total_rejected": 0,
                    "keys_sold": 0,
                    "total_referrals": 0,
                    "total_balance": 0,
                    "total_apk_downloads": 0
                },
                "settings": {
                    "bot_name": "ROLEX X PREMIUM",
                    "bot_logo": "✨",
                    "welcome_text": "Welcome to the best hack bot!",
                    "ads": [],
                    "verification_required": True,
                    "rebrand_price": {"session": 3000, "monthly": 1800, "single": 400},
                    "resell_price": {"unlimited_balance": 500},
                    "apks": [
                        {"id": "apk_1", "name": "Retrax", "version": "v2.1", "active": True, 
                         "description": "Best tracking hack", "downloads": 0},
                        {"id": "apk_2", "name": "Rolex Mod", "version": "v3.0", "active": True,
                         "description": "Premium modded version", "downloads": 0},
                        {"id": "apk_3", "name": "X Silent", "version": "v1.5", "active": True,
                         "description": "Silent aimbot hack", "downloads": 0},
                        {"id": "apk_4", "name": "Mars Loader", "version": "v2.3", "active": True,
                         "description": "Fastest loader", "downloads": 0},
                        {"id": "apk_5", "name": "Ztrax Pro", "version": "v3.1", "active": True,
                         "description": "Professional hack tool", "downloads": 0}
                    ]
                },
                "referrals": {},
                "resell_keys": {},
                "broadcasts": [],
                "verified_users": [],
                "apk_download_links": {}
            }
            self.save_data()
    
    def save_data(self):
        with open(self.filename, 'w') as f:
            json.dump(self.data, f, indent=4)
    
    def get_user(self, user_id):
        uid = str(user_id)
        if uid not in self.data["users"]:
            self.data["users"][uid] = {
                "name": "",
                "keys": [],
                "balance": 0,
                "refs": 0,
                "ref_code": uid,
                "joined": datetime.now().isoformat(),
                "resell_keys": [],
                "is_verified": False,
                "last_activity": datetime.now().isoformat(),
                "apk_downloads": []
            }
            self.save_data()
        return self.data["users"][uid]
    
    def add_apk(self, name, version, description, link):
        apk_id = f"apk_{len(self.data['settings']['apks']) + 1}"
        self.data["settings"]["apks"].append({
            "id": apk_id,
            "name": name,
            "version": version,
            "active": True,
            "description": description,
            "downloads": 0
        })
        self.data["apk_download_links"][apk_id] = link
        self.save_data()
        return apk_id
    
    def remove_apk(self, apk_id):
        self.data["settings"]["apks"] = [a for a in self.data["settings"]["apks"] if a["id"] != apk_id]
        if apk_id in self.data["apk_download_links"]:
            del self.data["apk_download_links"][apk_id]
        self.save_data()
    
    def log_apk_download(self, user_id, apk_id):
        self.data["stats"]["total_apk_downloads"] += 1
        user = self.get_user(user_id)
        user["apk_downloads"].append({"apk_id": apk_id, "time": datetime.now().isoformat()})
        self.save_data()

db = AdvancedDatabase()

# ================= ADVANCED KEYBOARDS =================
def get_verification_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Verify Me", callback_data="verify_start")],
        [InlineKeyboardButton("📢 Join Channel First", url=CHANNEL_LINK)]
    ])

def get_main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 Buy Keys", callback_data="buy"), 
         InlineKeyboardButton("🔑 My Keys", callback_data="mykeys")],
        [InlineKeyboardButton("🎁 Referral", callback_data="ref"), 
         InlineKeyboardButton("📞 Support", callback_data="support")],
        [InlineKeyboardButton("👑 Contact Owner", callback_data="contact_owner")],
        [InlineKeyboardButton("💸 Resell Keys", callback_data="resell_menu")],
        [InlineKeyboardButton("📊 Live Stats", callback_data="live_stats")],
        [InlineKeyboardButton("📱 APK Download", callback_data="apk_download")]
    ])

def get_admin_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👥 Users", callback_data="admin_users"),
         InlineKeyboardButton("📊 Stats", callback_data="admin_stats")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="bc"),
         InlineKeyboardButton("🔑 Keys", callback_data="manage_keys")],
        [InlineKeyboardButton("🎨 Rebrand", callback_data="rebrand_menu"),
         InlineKeyboardButton("💰 Prices", callback_data="price_settings")],
        [InlineKeyboardButton("💸 Resell", callback_data="resell_settings")],
        [InlineKeyboardButton("📱 APKs", callback_data="manage_apks"),
         InlineKeyboardButton("📱 Add APK", callback_data="add_apk_admin")],
        [InlineKeyboardButton("📋 Ads", callback_data="view_ads"),
         InlineKeyboardButton("➕ Add Ad", callback_data="add_ad")],
        [InlineKeyboardButton("🔄 Refresh", callback_data="admin_ref")]
    ])

def get_back_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_start")]])

# ================= VERIFICATION SYSTEM =================
async def verify_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    
    if str(user_id) in db.data["verified_users"]:
        await query.message.edit_text("✅ You are already verified!", reply_markup=get_main_keyboard(), parse_mode="Markdown")
        return
    
    # Check if user joined channel (simplified)
    try:
        chat_member = await context.bot.get_chat_member(chat_id=CHANNEL_LINK.split("/")[-1], user_id=user_id)
        if chat_member.status in ["member", "administrator", "creator"]:
            db.data["verified_users"].append(str(user_id))
            db.save_data()
            
            user_data = db.get_user(user_id)
            user_data["is_verified"] = True
            db.save_data()
            
            await query.message.edit_text(
                "✅ *Verification Successful!*\n\n"
                "You are now verified and can access all features.\n"
                "🎯 Enjoy premium hacks!",
                reply_markup=get_main_keyboard(),
                parse_mode="Markdown"
            )
        else:
            await query.message.edit_text(
                "❌ *Verification Failed*\n\n"
                "Please join our channel first!\n"
                "📢 Join: " + CHANNEL_LINK,
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK)],
                    [InlineKeyboardButton("🔄 Try Again", callback_data="verify_start")]
                ]),
                parse_mode="Markdown"
            )
    except:
        await query.message.edit_text(
            "❌ *Verification Failed*\n\n"
            "Please join our channel and try again!\n"
            "📢 Join: " + CHANNEL_LINK,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK)],
                [InlineKeyboardButton("🔄 Try Again", callback_data="verify_start")]
            ]),
            parse_mode="Markdown"
        )

# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_data = db.get_user(user.id)
    user_data["name"] = user.first_name
    db.save_data()
    
    # Check referral
    if context.args and context.args[0].isdigit() and int(context.args[0]) != user.id:
        ref_by = context.args[0]
        if str(ref_by) in db.data["users"] and str(user.id) not in db.data["verified_users"]:
            user_data["balance"] += 50
            db.save_data()
            await update.message.reply_text("🎉 *Referral Bonus! +₹50 added!*", parse_mode="Markdown")
    
    settings = db.data["settings"]
    
    # Check if already verified
    if str(user.id) in db.data["verified_users"] or not db.data["settings"]["verification_required"]:
        welcome_text = (
            f"{settings['bot_logo']} *{settings['bot_name']}*\n\n"
            f"👋 *Welcome, {user.first_name}*\n\n"
            f"✨ *PREMIUM FEATURES*\n"
            f"╰ 🎯 180° Bullet Track\n"
            f"╰ 🪄 Magic Bullet High DMG\n"
            f"╰ ⚡ Ultra Aim Assist\n"
            f"╰ 💎 Smooth ESP (Internal)\n\n"
            f"🚀 *Status:* `Undetected` | *Server:* `Stable`\n"
            f"👥 *Referrals:* {user_data['refs']} | 💰 *Balance:* ₹{user_data['balance']}"
        )
        if update.message:
            await update.message.reply_text(welcome_text, reply_markup=get_main_keyboard(), parse_mode="Markdown")
        else:
            await update.callback_query.message.edit_text(welcome_text, reply_markup=get_main_keyboard(), parse_mode="Markdown")
    else:
        # Show verification screen
        verify_text = (
            f"{settings['bot_logo']} *{settings['bot_name']}*\n\n"
            f"🔐 *Verification Required*\n\n"
            f"Please verify yourself to access premium features.\n\n"
            f"1️⃣ Join our channel\n"
            f"2️⃣ Click 'Verify Me'\n\n"
            f"📢 *Channel:* {CHANNEL_LINK}"
        )
        if update.message:
            await update.message.reply_text(verify_text, reply_markup=get_verification_keyboard(), parse_mode="Markdown")
        else:
            await update.callback_query.message.edit_text(verify_text, reply_markup=get_verification_keyboard(), parse_mode="Markdown")

# ================= BUY =================
async def buy_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not await check_verification(update, context):
        return
    
    keyboard = [
        [InlineKeyboardButton("1 Day - ₹100", callback_data="p_1_100")],
        [InlineKeyboardButton("7 Days - ₹300", callback_data="p_7_300")],
        [InlineKeyboardButton("15 Days - ₹500", callback_data="p_15_500")],
        [InlineKeyboardButton("30 Days - ₹800", callback_data="p_30_800")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_start")]
    ]
    await query.message.edit_text("💎 *Select Your Membership:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def plan_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not await check_verification(update, context):
        return
    
    _, days, price = query.data.split("_")
    context.user_data['temp_plan'] = {"days": days, "price": price}
    
    text = (
        f"🧾 *ORDER CONFIRMATION*\n\n"
        f"👤 *Client:* {query.from_user.first_name}\n"
        f"⏳ *Duration:* {days} Days\n"
        f"💰 *Total Amount:* ₹{price}\n\n"
        f"Click below to generate payment QR."
    )
    keyboard = [[InlineKeyboardButton("💳 Pay Now", callback_data="pay_now")], 
                [InlineKeyboardButton("❌ Cancel", callback_data="buy")]]
    await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def pay_now(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not await check_verification(update, context):
        return
    
    plan = context.user_data.get('temp_plan')
    text = (
        f"✨ *PAYMENT GATEWAY*\n\n"
        f"👤 *User:* {query.from_user.first_name}\n"
        f"💰 *Amount:* ₹{plan['price']}\n\n"
        f"⚠️ *Step 1:* Scan QR and Pay\n"
        f"⚠️ *Step 2:* Send **Screenshot** here\n\n"
        f"Admin will verify and send your key instantly."
    )
    await query.message.delete()
    await context.bot.send_photo(chat_id=query.message.chat_id, photo=QR_IMAGE_URL, caption=text, parse_mode="Markdown")

# ================= SCREENSHOT =================
async def handle_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not await check_verification(update, context):
        return
    
    plan = context.user_data.get('temp_plan')
    if not plan:
        await update.message.reply_text("⚠️ Please start buying process first! /start")
        return
    
    await update.message.reply_text("⏳ *Payment Sent for Verification...*", parse_mode="Markdown")
    
    admin_kb = [[InlineKeyboardButton("✅ Approve", callback_data=f"adm_app_{user.id}"), 
                 InlineKeyboardButton("❌ Reject", callback_data=f"adm_rej_{user.id}")]]
    
    admin_text = (
        f"💸 *NEW PAYMENT*\n\n"
        f"👤 ID: `{user.id}`\n"
        f"👤 Name: {user.first_name}\n"
        f"📅 Plan: {plan['days']} Days\n"
        f"💰 Price: ₹{plan['price']}"
    )
    await context.bot.send_photo(chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id, caption=admin_text, reply_markup=InlineKeyboardMarkup(admin_kb), parse_mode="Markdown")

# ================= ADMIN =================
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Unauthorized!")
        return
    
    stats = db.data["stats"]
    stats_text = (
        f"🛠 *ADMIN CONTROL PANEL*\n\n"
        f"👥 Total Users: {len(db.data['users'])}\n"
        f"✅ Verified Users: {len(db.data['verified_users'])}\n"
        f"✅ Approved: {stats['total_approved']}\n"
        f"❌ Rejected: {stats['total_rejected']}\n"
        f"🔑 Keys Sold: {stats['keys_sold']}\n"
        f"🎁 Referrals: {stats['total_referrals']}\n"
        f"💰 Revenue: ₹{stats['total_balance']}\n"
        f"📱 APK Downloads: {stats['total_apk_downloads']}\n\n"
        f"📌 *Select an option:*"
    )
    
    if update.message:
        await update.message.reply_text(stats_text, reply_markup=get_admin_keyboard(), parse_mode="Markdown")
    else:
        await update.callback_query.message.edit_text(stats_text, reply_markup=get_admin_keyboard(), parse_mode="Markdown")

# ================= APK MANAGEMENT (ADVANCED) =================
async def manage_apks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.callback_query.answer("Unauthorized!", show_alert=True)
        return
    
    apks = db.data["settings"]["apks"]
    keyboard = []
    for apk in apks:
        status = "✅" if apk["active"] else "❌"
        keyboard.append([InlineKeyboardButton(
            f"{status} {apk['name']} ({apk['version']}) - {apk['downloads']} downloads",
            callback_data=f"apk_toggle_{apk['id']}"
        )])
        keyboard.append([InlineKeyboardButton(
            f"✏️ Edit {apk['name']}",
            callback_data=f"apk_edit_{apk['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("➕ Add APK", callback_data="add_apk_admin")])
    keyboard.append([InlineKeyboardButton("🗑️ Remove APK", callback_data="remove_apk_admin")])
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="admin_panel")])
    
    await update.callback_query.message.edit_text(
        "📱 *ADVANCED APK MANAGEMENT*\n\n"
        "Manage all APKs with their versions and download counts:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def add_apk_admin_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.message.reply_text(
        "📝 Send APK details in this format:\n\n"
        "`Name|Version|Description|Download Link`\n\n"
        "Example:\n"
        "`Retrax|v2.1|Best tracking hack|https://t.me/your_link`"
    )
    return APK_DETAILS

async def add_apk_admin_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        parts = update.message.text.split("|")
        if len(parts) != 4:
            await update.message.reply_text("❌ Invalid format! Use: Name|Version|Description|Link")
            return
        
        name, version, desc, link = parts
        apk_id = db.add_apk(name.strip(), version.strip(), desc.strip(), link.strip())
        await update.message.reply_text(f"✅ APK '{name}' added successfully with ID: {apk_id}")
    except:
        await update.message.reply_text("❌ Error adding APK!")
    return ConversationHandler.END

async def remove_apk_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    apks = db.data["settings"]["apks"]
    keyboard = []
    for apk in apks:
        keyboard.append([InlineKeyboardButton(
            f"🗑️ {apk['name']}",
            callback_data=f"apk_remove_{apk['id']}"
        )])
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="manage_apks")])
    
    await update.callback_query.message.edit_text(
        "🗑️ *Select APK to Remove:*",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def apk_remove_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    apk_id = update.callback_query.data.split("_")[2]
    db.remove_apk(apk_id)
    await update.callback_query.answer("APK removed!", show_alert=True)
    await manage_apks(update, context)

async def apk_edit_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    apk_id = update.callback_query.data.split("_")[2]
    context.user_data['edit_apk_id'] = apk_id
    
    apks = db.data["settings"]["apks"]
    apk = next((a for a in apks if a["id"] == apk_id), None)
    if not apk:
        await update.callback_query.answer("APK not found!", show_alert=True)
        return
    
    await update.callback_query.message.reply_text(
        f"✏️ *Edit APK: {apk['name']}*\n\n"
        f"Current Details:\n"
        f"Name: {apk['name']}\n"
        f"Version: {apk['version']}\n"
        f"Description: {apk['description']}\n"
        f"Link: {db.data['apk_download_links'].get(apk_id, 'No link')}\n\n"
        f"Send new details in format:\n"
        f"`Name|Version|Description|Link`"
    )
    return EDIT_APK

async def apk_edit_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    apk_id = context.user_data['edit_apk_id']
    try:
        parts = update.message.text.split("|")
        if len(parts) != 4:
            await update.message.reply_text("❌ Invalid format! Use: Name|Version|Description|Link")
            return
        
        name, version, desc, link = parts
        apks = db.data["settings"]["apks"]
        for apk in apks:
            if apk["id"] == apk_id:
                apk["name"] = name.strip()
                apk["version"] = version.strip()
                apk["description"] = desc.strip()
                db.data["apk_download_links"][apk_id] = link.strip()
                break
        
        db.save_data()
        await update.message.reply_text("✅ APK updated successfully!")
    except:
        await update.message.reply_text("❌ Error updating APK!")
    return ConversationHandler.END

# ================= APK DOWNLOAD (ADVANCED) =================
async def apk_download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not await check_verification(update, context):
        return
    
    apks = db.data["settings"]["apks"]
    active_apks = [apk for apk in apks if apk["active"]]
    
    if not active_apks:
        await query.message.edit_text("❌ No APKs available currently!", reply_markup=get_back_keyboard(), parse_mode="Markdown")
        return
    
    keyboard = []
    for apk in active_apks:
        keyboard.append([InlineKeyboardButton(
            f"📱 {apk['name']} ({apk['version']}) - {apk['downloads']} downloads",
            callback_data=f"apk_dl_{apk['id']}"
        )])
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="back_start")])
    
    await query.message.edit_text(
        "📱 *APK DOWNLOAD CENTER*\n\n"
        "Select an APK to download:\n"
        "🎯 All APKs are safe and tested!",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def apk_download_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not await check_verification(update, context):
        return
    
    apk_id = query.data.split("_")[2]
    apks = db.data["settings"]["apks"]
    apk = next((a for a in apks if a["id"] == apk_id), None)
    
    if not apk:
        await query.answer("APK not found!", show_alert=True)
        return
    
    link = db.data["apk_download_links"].get(apk_id, "https://t.me/Rayyan_Hacks")
    
    # Log download
    db.log_apk_download(query.from_user.id, apk_id)
    apk["downloads"] += 1
    db.save_data()
    
    await query.message.edit_text(
        f"📱 *{apk['name']}* {apk['version']}\n\n"
        f"📝 *Description:*\n{apk['description']}\n\n"
        f"📊 *Downloads:* {apk['downloads']}\n\n"
        f"🔗 *Download Link:*\n`{link}`\n\n"
        f"⚠️ *Instructions:*\n"
        f"1. Click download\n"
        f"2. Install APK\n"
        f"3. Grant permissions\n"
        f"4. Enjoy the hack!",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📥 Download Now", url=link)],
            [InlineKeyboardButton("🔙 Back", callback_data="apk_download")]
        ]),
        parse_mode="Markdown"
    )

# ================= VERIFICATION CHECK =================
async def check_verification(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if str(user_id) in db.data["verified_users"] or not db.data["settings"]["verification_required"]:
        return True
    
    if update.callback_query:
        await update.callback_query.message.edit_text(
            "🔐 *Verification Required*\n\n"
            "Please verify yourself first to access this feature!\n"
            "📢 Join: " + CHANNEL_LINK,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ Verify Now", callback_data="verify_start")],
                [InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK)]
            ]),
            parse_mode="Markdown"
        )
    return False

# ================= OTHER HANDLERS =================
async def my_keys(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not await check_verification(update, context):
        return
    
    user_id = query.from_user.id
    user_data = db.get_user(user_id)
    keys = user_data["keys"]
    
    text = "🔑 *Your Keys:*\n\n"
    if keys:
        for k in keys:
            text += f"• `{k}`\n"
    else:
        text += "No keys found. Purchase a key to get started!"
    
    await query.message.edit_text(text, reply_markup=get_back_keyboard(), parse_mode="Markdown")

async def referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not await check_verification(update, context):
        return
    
    user = query.from_user
    user_data = db.get_user(user.id)
    link = f"https://t.me/{(await context.bot.get_me()).username}?start={user.id}"
    
    text = (
        f"🎁 *REFERRAL PROGRAM*\n\n"
        f"🔗 *Your Link:*\n`{link}`\n\n"
        f"👥 *Referrals:* {user_data['refs']}\n"
        f"💰 *Earned:* ₹{user_data['balance']}\n\n"
        f"💡 *How it works:*\n"
        f"• Share your link with friends\n"
        f"• Get ₹50 for each referral\n"
        f"• Unlimited earning potential!"
    )
    await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup([
        [InlineKeyboardButton("📤 Share Link", url=f"https://t.me/share/url?url={link}&text=Join this amazing bot!")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_start")]
    ]), parse_mode="Markdown")

async def support(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not await check_verification(update, context):
        return
    
    text = (
        f"📞 *SUPPORT CENTER*\n\n"
        f"• Payment Issues\n"
        f"• Setup Guide\n"
        f"• Key Replacement\n"
        f"• Technical Help\n\n"
        f"💬 Admin: {SUPPORT_USERNAME}\n"
        f"⏰ Response: 24/7"
    )
    await query.message.edit_text(text, reply_markup=get_back_keyboard(), parse_mode="Markdown")

# ================= MAIN =================
async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    
    if data.startswith("adm_app_"):
        target_id = data.split("_")[2]
        context.user_data['target_id'] = target_id
        await query.message.reply_text(f"📝 Paste the **KEY** for user `{target_id}`:")
        return SENDING_KEY
    
    elif data.startswith("adm_rej_"):
        target_id = data.split("_")[2]
        db.data["stats"]["total_rejected"] += 1
        db.save_data()
        await context.bot.send_message(target_id, "❌ *Payment Rejected:* Screenshot invalid or payment not received.", parse_mode="Markdown")
        await query.message.reply_text("✅ Rejected successfully.")
    
    elif data == "admin_stats":
        stats = db.data["stats"]
        text = (
            f"📊 *LIVE STATISTICS*\n\n"
            f"👥 Users: {len(db.data['users'])}\n"
            f"✅ Verified: {len(db.data['verified_users'])}\n"
            f"✅ Approved: {stats['total_approved']}\n"
            f"❌ Rejected: {stats['total_rejected']}\n"
            f"🔑 Keys Sold: {stats['keys_sold']}\n"
            f"🎁 Referrals: {stats['total_referrals']}\n"
            f"💰 Revenue: ₹{stats['total_balance']}"
        )
        await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]), parse_mode="Markdown")
    
    elif data == "admin_users":
        users = list(db.data["users"].items())
        text = "👥 *USER LIST*\n\n"
        for uid, udata in users[:10]:
            verified = "✅" if str(uid) in db.data["verified_users"] else "❌"
            text += f"{verified} `{uid}` - {udata['name']} - Keys: {len(udata['keys'])}\n"
        if len(users) > 10:
            text += f"\n... and {len(users)-10} more"
        await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]), parse_mode="Markdown")

async def deliver_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    target_id = context.user_data.get('target_id')
    key = update.message.text
    
    db.data["stats"]["total_approved"] += 1
    db.add_key(target_id, key)
    
    await context.bot.send_message(target_id, f"🎉 *PURCHASE SUCCESSFUL*\n\n🔑 Key: `{key}`\n\nEnjoy your hack!", parse_mode="Markdown")
    await update.message.reply_text("✅ Key Delivered Successfully!")
    return ConversationHandler.END

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Admin Conversation
    admin_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_callback, pattern="adm_")],
        states={SENDING_KEY: [MessageHandler(filters.TEXT & ~filters.COMMAND, deliver_key)]},
        fallbacks=[CommandHandler("start", start)]
    )
    
    # APK Conversations
    add_apk_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(add_apk_admin_start, pattern="add_apk_admin")],
        states={APK_DETAILS: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_apk_admin_save)]},
        fallbacks=[CommandHandler("start", start)]
    )
    
    edit_apk_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(apk_edit_start, pattern="apk_edit_")],
        states={EDIT_APK: [MessageHandler(filters.TEXT & ~filters.COMMAND, apk_edit_save)]},
        fallbacks=[CommandHandler("start", start)]
    )
    
    # Add all handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(admin_conv)
    app.add_handler(add_apk_conv)
    app.add_handler(edit_apk_conv)
    
    # Callback handlers
    app.add_handler(CallbackQueryHandler(verify_start, pattern="verify_start"))
    app.add_handler(CallbackQueryHandler(buy_menu, pattern="buy"))
    app.add_handler(CallbackQueryHandler(plan_confirm, pattern="p_"))
    app.add_handler(CallbackQueryHandler(pay_now, pattern="pay_now"))
    app.add_handler(CallbackQueryHandler(my_keys, pattern="mykeys"))
    app.add_handler(CallbackQueryHandler(referral, pattern="ref"))
    app.add_handler(CallbackQueryHandler(support, pattern="support"))
    app.add_handler(CallbackQueryHandler(start, pattern="back_start"))
    app.add_handler(CallbackQueryHandler(contact_owner, pattern="contact_owner"))
    app.add_handler(CallbackQueryHandler(resell_menu, pattern="resell_menu"))
    app.add_handler(CallbackQueryHandler(live_stats, pattern="live_stats"))
    app.add_handler(CallbackQueryHandler(admin_panel, pattern="admin_panel"))
    app.add_handler(CallbackQueryHandler(manage_apks, pattern="manage_apks"))
    app.add_handler(CallbackQueryHandler(apk_remove_confirm, pattern="apk_remove_"))
    app.add_handler(CallbackQueryHandler(remove_apk_admin, pattern="remove_apk_admin"))
    app.add_handler(CallbackQueryHandler(apk_download, pattern="apk_download$"))
    app.add_handler(CallbackQueryHandler(apk_download_link, pattern="apk_dl_"))
    app.add_handler(CallbackQueryHandler(admin_callback, pattern="admin_"))
    
    # Message handlers
    app.add_handler(MessageHandler(filters.PHOTO, handle_screenshot))
    
    print("🚀 Ultimate Advanced Bot Started!")
    print(f"👤 Admin ID: {ADMIN_ID}")
    print(f"📱 Total APKs: {len(db.data['settings']['apks'])}")
    print(f"👥 Total Users: {len(db.data['users'])}")
    print("✅ All features: Verification, APK Management, Advanced Controls")
    app.run_polling()

if __name__ == "__main__":
    main()