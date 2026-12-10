import os
import random
import re
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")
used_codes = set()

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

def run_web_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

def generate_code():
    while True:
        code = f"{random.randint(1, 9999):04d}"
        if code not in used_codes:
            used_codes.add(code)
            return code

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        if member.is_bot:
            continue
        code = generate_code()
        mention = f"@{member.username}" if member.username else member.mention_html()
        welcome_text = (
            f"欢迎 {mention} 加入！请复制下方模板填写资料并发送：\n\n"
            f"随机编号 - {code}\n"
            f"排挡名称：\n"
            f"性别：\n"
            f"有无经验？\n"
            f"是否需要培训？"
        )
        await update.message.reply_text(welcome_text, parse_mode="HTML")

async def handle_admin_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.text:
        return

    if msg.reply_to_message and msg.text.strip() == "1":
        chat_id = msg.chat_id
        sender_id = msg.from_user.id

        try:
            member = await context.bot.get_chat_member(chat_id, sender_id)
            if member.status not in ["administrator", "creator"]:
                return
        except Exception:
            return

        target_msg = msg.reply_to_message
        applicant = target_msg.from_user
        target_text = target_msg.text or ""

        if applicant.is_bot:
            return

        match = re.search(r"随机编号\s*[-－:]?\s*(\d{4})", target_text)
        code = match.group(1) if match else "0000"

        applicant_mention = f"@{applicant.username}" if applicant.username else applicant.mention_html()
        admin_mention = f"@{msg.from_user.username}" if msg.from_user.username else msg.from_user.first_name

        reply_text = (
            f"{applicant_mention} 编号：{code}\n"
            f"应聘成功，现在需要你添加管理（{admin_mention}），管理后续给你安排。"
        )
        await target_msg.reply_text(reply_text, parse_mode="HTML")

def main():
    if not TOKEN:
        print("错误：未找到 BOT_TOKEN 环境变量！")
        return
    threading.Thread(target=run_web_server, daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_member))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_admin_reply))
    print("机器人已成功启动，正在运行...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()import os
import random
import re
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")
used_codes = set()

def generate_code():
    while True:
        code = f"{random.randint(1, 9999):04d}"
        if code not in used_codes:
            used_codes.add(code)
            return code

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        if member.is_bot:
            continue
        code = generate_code()
        mention = f"@{member.username}" if member.username else member.mention_html()
        welcome_text = (
            f"欢迎 {mention} 加入！请复制下方模板填写资料并发送：\n\n"
            f"随机编号 - {code}\n"
            f"排挡名称：\n"
            f"性别：\n"
            f"有无经验？\n"
            f"是否需要培训？"
        )
        await update.message.reply_text(welcome_text, parse_mode="HTML")

async def handle_admin_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.text:
        return

    if msg.reply_to_message and msg.text.strip() == "1":
        chat_id = msg.chat_id
        sender_id = msg.from_user.id

        try:
            member = await context.bot.get_chat_member(chat_id, sender_id)
            if member.status not in ["administrator", "creator"]:
                return
        except Exception:
            return

        target_msg = msg.reply_to_message
        applicant = target_msg.from_user
        target_text = target_msg.text or ""

        if applicant.is_bot:
            return

        match = re.search(r"随机编号\s*[-－:]?\s*(\d{4})", target_text)
        code = match.group(1) if match else "0000"

        applicant_mention = f"@{applicant.username}" if applicant.username else applicant.mention_html()
        admin_mention = f"@{msg.from_user.username}" if msg.from_user.username else msg.from_user.first_name

        reply_text = (
            f"{applicant_mention} 编号：{code}\n"
            f"应聘成功，现在需要你添加管理（{admin_mention}），管理后续给你安排。"
        )
        await target_msg.reply_text(reply_text, parse_mode="HTML")

def main():
    if not TOKEN:
        print("错误：未找到 BOT_TOKEN 环境变量！")
        return
    app = Application.builder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_member))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_admin_reply))
    print("机器人已成功启动，正在运行...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
