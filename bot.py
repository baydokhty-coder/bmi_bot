from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ConversationHandler, ContextTypes, filters
import matplotlib.pyplot as plt
import io

TOKEN = "8859801676:AAG3tAQdFBGnwRr2MkuhoHLx-YvWND9p7rg"

HEIGHT, WEIGHT = range(2)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام 👋\nقد خود را وارد کنید (سانتی‌متر):")
    return HEIGHT

async def get_height(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data["height"] = float(update.message.text)
        await update.message.reply_text("وزن خود را وارد کنید (کیلوگرم):")
        return WEIGHT
    except:
        await update.message.reply_text("فقط عدد وارد کنید")
        return HEIGHT

async def get_weight(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        weight = float(update.message.text)
        height = context.user_data["height"] / 100

        bmi = weight / (height ** 2)

        if bmi < 18.5:
            status = "کم‌وزن 🔵"
            color = "blue"
        elif bmi < 25:
            status = "طبیعی 🟢"
            color = "green"
        elif bmi < 30:
            status = "اضافه وزن 🟠"
            color = "orange"
        else:
            status = "چاق 🔴"
            color = "red"

        # ================= نمودار صحیح =================
        plt.figure(figsize=(6,4))

        levels = [18.5, 25, 30, 40]
        labels = ["Under", "Normal", "Over", "Obese"]

        plt.bar(labels, levels,
                color=["#3498db", "#2ecc71", "#f39c12", "#e74c3c"])

        plt.axhline(bmi, color=color, linewidth=3,
                    label=f"BMI = {bmi:.2f}")

        plt.title("BMI Clinical Report")
        plt.ylabel("BMI Scale")
        plt.grid(True, linestyle="--", alpha=0.3)
        plt.legend()

        buf = io.BytesIO()
        plt.savefig(buf, format="png")
        buf.seek(0)
        plt.close()

        text = f"BMI: {bmi:.2f}\nوضعیت: {status}"

        await update.message.reply_photo(photo=buf, caption=text)

        return ConversationHandler.END

    except:
        await update.message.reply_text("عدد درست وارد کن")
        return WEIGHT


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("لغو شد")
    return ConversationHandler.END


app = ApplicationBuilder().token(TOKEN).build()

conv = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        HEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_height)],
        WEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_weight)],
    },
    fallbacks=[CommandHandler("cancel", cancel)]
)

app.add_handler(conv)

print("Bot is running...")
app.run_polling()