import logging
import asyncio
from datetime import datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from config import Config
from database import Database
from splitwise_api import SplitwiseAPI
from expense_parser import ExpenseParser
from voice_handler import VoiceHandler
from budget_tracker import BudgetTracker

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class ExpenseBot:
    def __init__(self):
        self.db = Database()
        self.splitwise = SplitwiseAPI()
        self.parser = ExpenseParser()
        self.voice_handler = VoiceHandler()
        self.budget_tracker = BudgetTracker()
        self.current_user = None
    
    async def safe_reply(self, update, message, max_retries=2):
        """Safely send a reply with retry logic"""
        for attempt in range(max_retries + 1):
            try:
                await update.message.reply_text(message)
                return True
            except Exception as e:
                print(f"Attempt {attempt + 1} failed to send message: {e}")
                if attempt == max_retries:
                    print(f"Failed to send message after {max_retries + 1} attempts: {message[:50]}...")
                    return False
                await asyncio.sleep(1)  # Wait 1 second before retry
        return False
        
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start command handler"""
        user_id = update.effective_user.id
        
        welcome_message = """
👋 Hi! I'm your expense manager bot!

I can help you:
• Add expenses by text or voice
• Track your Splitwise balances  
• Set and monitor budgets
• Generate spending summaries

To get started:
1. Make sure you have your Splitwise API key ready
2. Try: "I paid 500 for dinner with Jamish"
3. Or send a voice message!

Commands:
/balance - Show current balances
/budget [amount] - Set monthly budget
/summary - Monthly spending summary
/expenses - Recent expenses
/help - Show this help

Let's start tracking your expenses! 💰
        """
        
        await update.message.reply_text(welcome_message)
        
        # Test Splitwise connection
        if self.splitwise.test_connection():
            self.current_user = self.splitwise.get_current_user()
            await update.message.reply_text("✅ Connected to Splitwise successfully!")
        else:
            await update.message.reply_text(
                "⚠️ Couldn't connect to Splitwise. Please check your API key in the .env file."
            )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages"""
        user_id = update.effective_user.id
        text = update.message.text.lower()
        
        # Check for balance request
        if any(word in text for word in ['balance', 'balances', 'who owes', 'owe me']):
            await self.show_balances(update, context)
            return
        
        # Check for summary request
        if any(word in text for word in ['summary', 'spending', 'monthly']):
            await self.show_summary(update, context)
            return
        
        # Check for budget setting
        if 'budget' in text:
            await self.handle_budget_command(update, context, text)
            return
        
        # Try to parse as expense
        try:
            known_contacts = self.db.get_user_contacts(user_id)
            expense_data = self.parser.parse_expense(text, known_contacts)
            
            if expense_data['amount']:
                await self.process_expense(update, context, expense_data)
            else:
                await update.message.reply_text(
                    "I couldn't find an amount in that message. Try something like:\n"
                    "• 'I paid 500 for dinner with Jamish'\n"
                    "• 'Cab fare 200, split with Warden'\n"
                    "• 'Groceries 800 rupees'"
                )
        except Exception as e:
            print(f"Error processing expense: {e}")
            await update.message.reply_text(
                "Sorry, I had trouble processing that expense. Please try again with:\n"
                "• Amount (e.g., 500, ₹500)\n"
                "• Description (e.g., dinner, cab)\n"
                "• People (e.g., with Jamish)"
            )
    
    async def handle_voice(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle voice messages"""
        user_id = update.effective_user.id
        
        # Try to send processing message (non-critical if it fails)
        await self.safe_reply(update, "🎤 Processing voice message...")
        
        # Transcribe voice
        try:
            text = await self.voice_handler.process_telegram_voice(context.bot, update.message.voice)
        except Exception as e:
            print(f"Error processing voice: {e}")
            try:
                await update.message.reply_text(
                    "🎤 Sorry, I had trouble processing your voice message.\n\n"
                    "Please try text instead: 'I paid 500 for dinner with Jamish'"
                )
            except:
                pass  # If we can't send error message, just log it
            return
        
        if not text:
            try:
                await update.message.reply_text("Sorry, I couldn't understand the voice message.")
            except Exception as e:
                print(f"Could not send reply: {e}")
            return
        
        if text == "UNCLEAR_AUDIO":
            try:
                await update.message.reply_text(
                    "🎤 I couldn't understand the voice message clearly.\n\n"
                    "Tips for better recognition:\n"
                    "• Speak clearly and slowly\n"
                    "• Reduce background noise\n"
                    "• Try shorter messages\n"
                    "• Or use text: 'I paid 500 for dinner with Jamish'"
                )
            except Exception as e:
                print(f"Could not send reply: {e}")
            return
        
        if text == "NETWORK_ERROR":
            try:
                await update.message.reply_text(
                    "🌐 Network timeout while downloading voice message.\n\n"
                    "This can happen with:\n"
                    "• Slow internet connection\n"
                    "• Large voice files\n"
                    "• Telegram server issues\n\n"
                    "💡 Try:\n"
                    "• Shorter voice messages (under 30 seconds)\n"
                    "• Check your internet connection\n"
                    "• Use text: 'I paid 500 for dinner with Jamish'"
                )
            except Exception as e:
                print(f"Could not send reply: {e}")
            return
        
        try:
            await update.message.reply_text(f"I heard: \"{text}\"")
        except Exception as e:
            print(f"Could not send transcription result: {e}")
            # Continue processing even if we can't send the transcription
        
        # Check if it's expense-related
        try:
            if self.voice_handler.is_expense_related(text):
                known_contacts = self.db.get_user_contacts(user_id)
                expense_data = self.parser.parse_expense(text, known_contacts)
                
                if expense_data['amount']:
                    await self.process_expense(update, context, expense_data)
                else:
                    try:
                        await update.message.reply_text(
                            "I understood your voice but couldn't find expense details. "
                            "Please try again with amount and people."
                        )
                    except Exception as e:
                        print(f"Could not send reply: {e}")
            else:
                try:
                    await update.message.reply_text(
                        "This doesn't seem to be an expense. Try saying something like:\n"
                        "'Paid 500 rupees for dinner with Jamish and Warden'"
                    )
                except Exception as e:
                    print(f"Could not send reply: {e}")
        except Exception as e:
            print(f"Error processing voice expense: {e}")
            try:
                await update.message.reply_text(
                    "Sorry, I had trouble processing your voice message. "
                    "Please try text instead."
                )
            except:
                pass  # If we can't send error message, just log it
    
    async def process_expense(self, update: Update, context: ContextTypes.DEFAULT_TYPE, expense_data):
        """Process and add expense"""
        user_id = update.effective_user.id
        
        # Validate expense data
        if not expense_data['amount'] or expense_data['amount'] <= 0:
            await update.message.reply_text("Please provide a valid amount.")
            return
        
        # Update known contacts
        all_people = expense_data['people'].copy()
        known_contacts = self.db.get_user_contacts(user_id)
        new_contacts = [p for p in all_people if p not in known_contacts and p != 'You']
        if new_contacts:
            known_contacts.extend(new_contacts)
            self.db.update_user_contacts(user_id, known_contacts)
        
        # Check budget alerts before adding expense
        budget_alerts = self.budget_tracker.check_budget_alerts(user_id, expense_data['amount'])
        
        # Try to add to Splitwise
        splitwise_expense = None
        if self.splitwise.test_connection():
            # Map people to Splitwise friends
            participants = []
            current_user = self.splitwise.get_current_user()
            
            if current_user:
                participants.append({
                    'id': current_user['id'],
                    'name': 'You'
                })
            
            for person in expense_data['people']:
                if person != 'You':
                    friend = self.splitwise.find_friend_by_name(person)
                    if friend:
                        participants.append({
                            'id': friend['id'],
                            'name': person
                        })
                        print(f"✅ Found {person} in Splitwise: {friend.get('first_name', '')} {friend.get('last_name', '')}")
                    else:
                        print(f"❌ Could not find '{person}' in Splitwise friends")
                        await update.message.reply_text(
                            f"⚠️ Couldn't find '{person}' in your Splitwise friends. "
                            f"Adding expense locally only."
                        )
            
            if len(participants) > 1:
                # Determine payer ID
                payer_id = current_user['id']  # Default to current user
                if expense_data['payer'] != 'You':
                    payer_friend = self.splitwise.find_friend_by_name(expense_data['payer'])
                    if payer_friend:
                        payer_id = payer_friend['id']
                
                # Create expense in Splitwise
                print(f"🔄 Creating Splitwise expense with {len(participants)} participants")
                splitwise_expense = self.splitwise.create_expense(
                    amount=expense_data['amount'],
                    description=expense_data['description'],
                    payer_id=payer_id,
                    participants=participants,
                    split_type=expense_data['split_type'],
                    split_details=expense_data['split_details']
                )
                
                if splitwise_expense:
                    print(f"✅ Splitwise expense created successfully: ID {splitwise_expense.get('id')}")
                else:
                    print("❌ Failed to create Splitwise expense")
            else:
                print(f"ℹ️ Single-person expense, not adding to Splitwise (participants: {len(participants)})")
        
        # Add to local database
        expense_id = self.db.add_expense(
            user_id=user_id,
            amount=expense_data['amount'],
            description=expense_data['description'],
            payer=expense_data['payer'],
            participants=expense_data['people'],
            split_type=expense_data['split_type'],
            split_details=expense_data['split_details'],
            category=expense_data['category'],
            splitwise_id=splitwise_expense.get('id') if splitwise_expense else None
        )
        
        # Format response
        response = self.format_expense_response(expense_data, splitwise_expense is not None)
        await self.safe_reply(update, response)
        
        # Send budget alerts if any
        if budget_alerts:
            for alert in budget_alerts:
                alert_message = self.budget_tracker.format_budget_alert(alert)
                await self.safe_reply(update, alert_message)
    
    def format_expense_response(self, expense_data, added_to_splitwise=False):
        """Format expense confirmation message"""
        amount = expense_data['amount']
        payer = expense_data['payer']
        people = expense_data['people']
        category = expense_data['category']
        
        message = "💰 Expense Added!\n\n"
        message += f"Amount: {Config.CURRENCY_SYMBOL}{amount:,.0f}\n"
        
        if category != 'other':
            message += f"Category: {category.title()}\n"
        
        message += f"Paid by: {payer}\n"
        message += f"Split between: {', '.join(people)}\n"
        
        if expense_data['split_type'] == 'equal':
            share_amount = amount / len(people)
            message += f"Each person owes: {Config.CURRENCY_SYMBOL}{share_amount:,.0f}\n"
        
        if added_to_splitwise:
            message += "\n✅ Added to Splitwise\n"
        else:
            # Check if it's a single-person expense
            if len(people) == 1:
                message += "\n📝 Personal expense (not shared with others)\n"
            else:
                message += "\n📱 Added locally (some people not found in Splitwise)\n"
        
        # Show individual balances
        message += "\n"
        if payer == 'You':
            for person in people:
                if person != 'You':
                    if expense_data['split_type'] == 'equal':
                        owed = amount / len(people)
                    else:
                        owed = expense_data['split_details'].get(person, 0)
                    message += f"{person} owes you: {Config.CURRENCY_SYMBOL}{owed:,.0f}\n"
        else:
            if expense_data['split_type'] == 'equal':
                your_share = amount / len(people)
            else:
                your_share = expense_data['split_details'].get('You', 0)
            message += f"You owe {payer}: {Config.CURRENCY_SYMBOL}{your_share:,.0f}\n"
        
        return message
    
    async def show_balances(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show current balances"""
        if not self.splitwise.test_connection():
            await update.message.reply_text(
                "⚠️ Splitwise not connected. Cannot fetch balances."
            )
            return
        
        balances = self.splitwise.get_balances()
        
        if not balances:
            await update.message.reply_text("🎉 All settled up! No outstanding balances.")
            return
        
        message = "💳 Your Balance Summary\n\n"
        
        people_owe_you = {}
        you_owe = {}
        
        for person, amount in balances.items():
            if amount > 0:
                people_owe_you[person] = amount
            else:
                you_owe[person] = abs(amount)
        
        if people_owe_you:
            message += "People who owe you:\n"
            for person, amount in people_owe_you.items():
                message += f"• {person}: {Config.CURRENCY_SYMBOL}{amount:,.0f}\n"
            message += "\n"
        
        if you_owe:
            message += "You owe:\n"
            for person, amount in you_owe.items():
                message += f"• {person}: {Config.CURRENCY_SYMBOL}{amount:,.0f}\n"
            message += "\n"
        
        # Calculate net balance
        total_owed_to_you = sum(people_owe_you.values())
        total_you_owe = sum(you_owe.values())
        net_balance = total_owed_to_you - total_you_owe
        
        message += f"📊 Net Balance: "
        if net_balance > 0:
            message += f"+{Config.CURRENCY_SYMBOL}{net_balance:,.0f}\n(People owe you more)"
        elif net_balance < 0:
            message += f"-{Config.CURRENCY_SYMBOL}{abs(net_balance):,.0f}\n(You owe more)"
        else:
            message += f"{Config.CURRENCY_SYMBOL}0\n(All balanced)"
        
        await update.message.reply_text(message)
    
    async def show_summary(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show monthly summary"""
        user_id = update.effective_user.id
        summary = self.budget_tracker.get_monthly_summary(user_id)
        
        if not summary:
            await update.message.reply_text("No expenses found for this month.")
            return
        
        message = self.budget_tracker.format_monthly_summary(summary)
        await update.message.reply_text(message)
    
    async def handle_budget_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text):
        """Handle budget-related commands"""
        user_id = update.effective_user.id
        
        # Extract amount from text
        amount = self.parser.extract_amount(text)
        
        if amount:
            self.budget_tracker.set_budget(user_id, amount)
            await update.message.reply_text(
                f"💰 Monthly Budget Set!\n"
                f"Budget: {Config.CURRENCY_SYMBOL}{amount:,.0f}\n"
                f"Period: {datetime.now().strftime('%B %Y')}"
            )
            
            # Show current status
            status = self.budget_tracker.get_budget_status(user_id)
            if status and status['spent'] > 0:
                await update.message.reply_text(
                    f"Current spending: {Config.CURRENCY_SYMBOL}{status['spent']:,.0f} "
                    f"({status['percentage']:.0f}%)\n"
                    f"Remaining: {Config.CURRENCY_SYMBOL}{status['remaining']:,.0f}"
                )
        else:
            # Show current budget status
            status = self.budget_tracker.get_budget_status(user_id)
            if status:
                message = f"💰 Current Budget Status\n\n"
                message += f"Budget: {Config.CURRENCY_SYMBOL}{status['budget']:,.0f}\n"
                message += f"Spent: {Config.CURRENCY_SYMBOL}{status['spent']:,.0f} ({status['percentage']:.0f}%)\n"
                message += f"Remaining: {Config.CURRENCY_SYMBOL}{status['remaining']:,.0f}"
                await update.message.reply_text(message)
            else:
                await update.message.reply_text(
                    "No budget set for this month. Set one with:\n"
                    "'Set budget 10000' or '/budget 10000'"
                )
    
    async def budget_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Budget command handler"""
        user_id = update.effective_user.id
        
        if context.args:
            try:
                amount = float(context.args[0])
                self.budget_tracker.set_budget(user_id, amount)
                await update.message.reply_text(
                    f"💰 Monthly Budget Set!\n"
                    f"Budget: {Config.CURRENCY_SYMBOL}{amount:,.0f}\n"
                    f"Period: {datetime.now().strftime('%B %Y')}"
                )
            except ValueError:
                await update.message.reply_text("Please provide a valid amount. Example: /budget 10000")
        else:
            await self.handle_budget_command(update, context, "budget")
    
    async def balance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Balance command handler"""
        await self.show_balances(update, context)
    
    async def summary_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Summary command handler"""
        await self.show_summary(update, context)
    
    async def expenses_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show recent expenses"""
        user_id = update.effective_user.id
        expenses = self.db.get_recent_expenses(user_id, limit=10)
        
        if not expenses:
            await update.message.reply_text("No expenses found.")
            return
        
        message = "📋 Recent Expenses\n\n"
        for expense in expenses:
            amount = expense[1]
            description = expense[2]
            payer = expense[3]
            date = expense[8][:10]  # Just the date part
            
            message += f"• {Config.CURRENCY_SYMBOL}{amount:,.0f} - {description}\n"
            message += f"  Paid by: {payer} | {date}\n\n"
        
        await update.message.reply_text(message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Help command handler"""
        help_text = """
🤖 Expense Bot Help

Commands:
/start - Initialize bot
/balance - Show current balances
/budget [amount] - Set/view monthly budget
/summary - Monthly spending summary
/expenses - Recent expenses list
/help - Show this help

Natural Language:
• "I paid 500 for dinner with Jamish"
• "Cab fare 200, split with Warden"
• "Show balances"
• "Monthly summary"
• "Set budget 15000"

Voice Messages:
• Send voice messages for hands-free expense entry
• Just speak naturally about your expenses

Tips:
• The bot learns your contacts as you use it
• Expenses are automatically synced with Splitwise
• Budget alerts at 50%, 80%, and 100%
• Categories are auto-detected from descriptions

Need help? Just ask! 💰
        """
        await update.message.reply_text(help_text)

def main():
    """Start the bot"""
    if not Config.TELEGRAM_BOT_TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN not found in environment variables")
        return
    
    # Create bot instance
    bot = ExpenseBot()
    
    # Create application with timeout settings
    from telegram.request import HTTPXRequest
    request = HTTPXRequest(
        connection_pool_size=8,
        read_timeout=30,
        write_timeout=30,
        connect_timeout=10
    )
    application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).request(request).build()
    
    # Add global error handler
    async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Log the error and send a telegram message to notify the developer."""
        print(f"Exception while handling an update: {context.error}")
        
        # Try to send a user-friendly message if possible
        if update and hasattr(update, 'effective_message') and update.effective_message:
            try:
                await update.effective_message.reply_text(
                    "Sorry, something went wrong. Please try again or use text instead of voice."
                )
            except Exception as e:
                print(f"Could not send error message to user: {e}")
    
    application.add_error_handler(error_handler)
    
    # Add handlers
    application.add_handler(CommandHandler("start", bot.start))
    application.add_handler(CommandHandler("balance", bot.balance_command))
    application.add_handler(CommandHandler("budget", bot.budget_command))
    application.add_handler(CommandHandler("summary", bot.summary_command))
    application.add_handler(CommandHandler("expenses", bot.expenses_command))
    application.add_handler(CommandHandler("help", bot.help_command))
    
    # Message handlers
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_message))
    application.add_handler(MessageHandler(filters.VOICE, bot.handle_voice))
    
    # Start the bot
    print("🤖 Expense Bot starting...")
    print("Press Ctrl+C to stop")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()