from datetime import datetime, timedelta
from database import Database
from config import Config

class BudgetTracker:
    def __init__(self):
        self.db = Database()
    
    def set_budget(self, user_id, amount, month=None, year=None):
        """Set monthly budget for user"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        self.db.set_budget(user_id, amount, month, year)
        return True
    
    def get_budget_status(self, user_id, month=None, year=None):
        """Get current budget status"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        budget = self.db.get_budget(user_id, month, year)
        if not budget:
            return None
        
        spent = self.db.get_monthly_spending(user_id, month, year)
        percentage = (spent / budget) * 100 if budget > 0 else 0
        remaining = budget - spent
        
        return {
            'budget': budget,
            'spent': spent,
            'remaining': remaining,
            'percentage': percentage,
            'month': month,
            'year': year
        }
    
    def check_budget_alerts(self, user_id, new_expense_amount):
        """Check if new expense triggers budget alerts"""
        status = self.get_budget_status(user_id)
        if not status:
            return None
        
        current_percentage = status['percentage']
        new_spent = status['spent'] + new_expense_amount
        new_percentage = (new_spent / status['budget']) * 100
        
        alerts = []
        for threshold in Config.BUDGET_ALERT_THRESHOLDS:
            if current_percentage < threshold <= new_percentage:
                alerts.append({
                    'threshold': threshold,
                    'spent': new_spent,
                    'budget': status['budget'],
                    'percentage': new_percentage,
                    'remaining': status['budget'] - new_spent
                })
        
        return alerts if alerts else None
    
    def get_monthly_summary(self, user_id, month=None, year=None):
        """Get detailed monthly spending summary"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        # Get all expenses for the month
        expenses = self.db.get_recent_expenses(user_id, limit=1000)  # Get all
        
        # Filter by month/year
        monthly_expenses = []
        for expense in expenses:
            expense_date = datetime.strptime(expense[8], '%Y-%m-%d %H:%M:%S')  # date_created
            if expense_date.month == month and expense_date.year == year:
                monthly_expenses.append(expense)
        
        if not monthly_expenses:
            return None
        
        # Calculate totals
        total_spent = sum(expense[1] for expense in monthly_expenses)  # amount
        user_share = 0
        paid_for_others = 0
        
        # Category breakdown
        categories = {}
        
        # People breakdown
        people_count = {}
        
        for expense in monthly_expenses:
            amount = expense[1]
            payer = expense[3]
            try:
                import json
                participants = json.loads(expense[4]) if expense[4] else ['You']
            except (json.JSONDecodeError, TypeError):
                participants = ['You']  # Fallback
            category = expense[7] or 'other'
            
            # Category totals
            categories[category] = categories.get(category, 0) + amount
            
            # People count
            for person in participants:
                people_count[person] = people_count.get(person, 0) + 1
            
            # Calculate user share vs paid for others
            if payer == 'You':
                share_per_person = amount / len(participants)
                user_share += share_per_person
                paid_for_others += amount - share_per_person
            else:
                user_share += amount / len(participants)
        
        # Sort categories and people by amount/count
        top_categories = sorted(categories.items(), key=lambda x: x[1], reverse=True)
        top_people = sorted(people_count.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'month': month,
            'year': year,
            'total_spent': total_spent,
            'user_share': user_share,
            'paid_for_others': paid_for_others,
            'expense_count': len(monthly_expenses),
            'categories': top_categories,
            'people': top_people,
            'budget_status': self.get_budget_status(user_id, month, year)
        }
    
    def format_budget_alert(self, alert):
        """Format budget alert message"""
        threshold = alert['threshold']
        spent = alert['spent']
        budget = alert['budget']
        percentage = alert['percentage']
        remaining = alert['remaining']
        
        if threshold == 100:
            emoji = "🚨"
            message = f"{emoji} Budget Exceeded!\n"
        elif threshold >= 80:
            emoji = "⚠️"
            message = f"{emoji} Budget Alert!\n"
        else:
            emoji = "💰"
            message = f"{emoji} Budget Update!\n"
        
        message += f"You've spent {Config.CURRENCY_SYMBOL}{spent:,.0f} ({percentage:.0f}%) of your {Config.CURRENCY_SYMBOL}{budget:,.0f} budget\n"
        
        if remaining > 0:
            message += f"Remaining: {Config.CURRENCY_SYMBOL}{remaining:,.0f}"
        else:
            message += f"Over budget by: {Config.CURRENCY_SYMBOL}{abs(remaining):,.0f}"
        
        return message
    
    def format_monthly_summary(self, summary):
        """Format monthly summary message"""
        if not summary:
            return "No expenses found for this month."
        
        month_names = [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ]
        
        month_name = month_names[summary['month'] - 1]
        
        message = f"📊 {month_name} {summary['year']} Summary\n\n"
        message += f"Total Spent: {Config.CURRENCY_SYMBOL}{summary['total_spent']:,.0f}\n"
        message += f"Your Share: {Config.CURRENCY_SYMBOL}{summary['user_share']:,.0f}\n"
        message += f"You Paid For Others: {Config.CURRENCY_SYMBOL}{summary['paid_for_others']:,.0f}\n"
        message += f"Total Expenses: {summary['expense_count']}\n\n"
        
        # Budget status
        if summary['budget_status']:
            budget = summary['budget_status']
            message += f"💰 Budget: {Config.CURRENCY_SYMBOL}{budget['budget']:,.0f}\n"
            message += f"Spent: {budget['percentage']:.0f}%\n"
            if budget['remaining'] > 0:
                message += f"Remaining: {Config.CURRENCY_SYMBOL}{budget['remaining']:,.0f}\n\n"
            else:
                message += f"Over by: {Config.CURRENCY_SYMBOL}{abs(budget['remaining']):,.0f}\n\n"
        
        # Top categories
        if summary['categories']:
            message += "💸 Top Categories:\n"
            for category, amount in summary['categories'][:5]:
                message += f"• {category.title()}: {Config.CURRENCY_SYMBOL}{amount:,.0f}\n"
            message += "\n"
        
        # Most expenses with
        if summary['people']:
            message += "👥 Most expenses with:\n"
            for person, count in summary['people'][:5]:
                if person != 'You':
                    message += f"• {person} ({count} expenses)\n"
        
        return message