# Save this as app.py
from flask import Flask, render_template, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import json
import os
from werkzeug.security import generate_password_hash, check_password_hash
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fintrack.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    monthly_budget = db.Column(db.Float, default=30000)  # INR
    savings_goal = db.Column(db.Float, default=100000)   # INR
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    transactions = db.relationship('Transaction', backref='user', lazy=True, cascade='all, delete-orphan')
    chat_history = db.relationship('ChatMessage', backref='user', lazy=True, cascade='all, delete-orphan')

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)  # Positive for income, negative for expense
    description = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    date = db.Column(db.Date, nullable=False)
    transaction_type = db.Column(db.String(20), default='expense')  # 'income' or 'expense'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# AI Chatbot Logic
class FinanceAI:
    CATEGORIES = {
        'food': {'name': 'Food & Dining', 'icon': '🍔', 'budget_pct': 0.30},
        'transport': {'name': 'Transport', 'icon': '🚗', 'budget_pct': 0.15},
        'shopping': {'name': 'Shopping', 'icon': '🛍️', 'budget_pct': 0.20},
        'entertainment': {'name': 'Entertainment', 'icon': '🎬', 'budget_pct': 0.10},
        'bills': {'name': 'Bills & Utilities', 'icon': '💡', 'budget_pct': 0.15},
        'health': {'name': 'Health', 'icon': '🏥', 'budget_pct': 0.05},
        'education': {'name': 'Education', 'icon': '📚', 'budget_pct': 0.05},
        'other': {'name': 'Other', 'icon': '📦', 'budget_pct': 0.10}
    }

    @staticmethod
    def analyze_spending(user_id):
        """Analyze user's spending patterns and generate insights"""
        user = User.query.get(user_id)
        if not user:
            return None

        # Get current month transactions
        today = datetime.now()
        start_of_month = today.replace(day=1)
        
        transactions = Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.date >= start_of_month
        ).all()

        total_spent = sum(abs(t.amount) for t in transactions if t.amount < 0)
        total_income = sum(t.amount for t in transactions if t.amount > 0)
        
        # Category breakdown
        category_spending = {}
        for t in transactions:
            if t.amount < 0:
                category_spending[t.category] = category_spending.get(t.category, 0) + abs(t.amount)

        # Calculate metrics
        days_in_month = (today - start_of_month).days or 1
        daily_avg = total_spent / days_in_month
        projected_monthly = daily_avg * 30
        
        insights = {
            'total_spent': total_spent,
            'total_income': total_income,
            'budget': user.monthly_budget,
            'remaining_budget': user.monthly_budget - total_spent,
            'projected_monthly': projected_monthly,
            'daily_average': daily_avg,
            'category_spending': category_spending,
            'savings_rate': ((total_income - total_spent) / total_income * 100) if total_income > 0 else 0,
            'top_category': max(category_spending.items(), key=lambda x: x[1]) if category_spending else None
        }
        
        return insights

    @staticmethod
    def get_response(user_id, message):
        """Generate AI response based on user query and financial data"""
        message = message.lower()
        insights = FinanceAI.analyze_spending(user_id)
        user = User.query.get(user_id)
        
        if not insights:
            return "Namaste! I'm your FinTrack AI assistant. I can help you track expenses, analyze spending patterns, and provide budgeting advice in INR. How can I assist you today?"

        responses = []
        
        # Greeting
        if any(word in message for word in ['hi', 'hello', 'hey', 'namaste']):
            responses.append(f"Namaste! 👋 Welcome back to FinTrack AI. I see you've spent ₹{insights['total_spent']:,.2f} this month. How can I help you today?")
        
        # Budget queries
        elif any(word in message for word in ['budget', 'remaining', 'left']):
            remaining = insights['remaining_budget']
            percentage = (insights['total_spent'] / insights['budget']) * 100
            
            if remaining < 0:
                responses.append(f"⚠️ **Budget Alert!** You've exceeded your monthly budget of ₹{insights['budget']:,.2f} by ₹{abs(remaining):,.2f} ({percentage:.1f}% used). Consider pausing non-essential spending.")
            elif percentage > 80:
                responses.append(f"⚠️ **Caution:** You've used {percentage:.1f}% of your ₹{insights['budget']:,.2f} budget. Only ₹{remaining:,.2f} remaining. Slow down on discretionary expenses!")
            else:
                responses.append(f"✅ **Good news!** You have ₹{remaining:,.2f} left from your ₹{insights['budget']:,.2f} monthly budget ({percentage:.1f}% used). You're on track!")
        
        # Spending analysis
        elif any(word in message for word in ['spending', 'spent', 'expenses', 'where']):
            if insights['top_category']:
                cat_name = FinanceAI.CATEGORIES.get(insights['top_category'][0], {}).get('name', insights['top_category'][0])
                cat_amount = insights['top_category'][1]
                cat_percentage = (cat_amount / insights['total_spent']) * 100 if insights['total_spent'] > 0 else 0
                
                responses.append(f"📊 **Spending Analysis:**\n")
                responses.append(f"• Total spent this month: **₹{insights['total_spent']:,.2f}**")
                responses.append(f"• Daily average: **₹{insights['daily_average']:,.2f}**")
                responses.append(f"• Top category: **{cat_name}** (₹{cat_amount:,.2f}, {cat_percentage:.1f}%)")
                
                # Category breakdown
                responses.append(f"\n**Category Breakdown:**")
                for cat, amount in sorted(insights['category_spending'].items(), key=lambda x: x[1], reverse=True)[:5]:
                    cat_info = FinanceAI.CATEGORIES.get(cat, {})
                    responses.append(f"• {cat_info.get('icon', '📦')} {cat_info.get('name', cat)}: ₹{amount:,.2f}")
        
        # Savings advice
        elif any(word in message for word in ['save', 'savings', 'goal']):
            savings_rate = insights['savings_rate']
            goal = user.savings_goal
            
            if savings_rate < 10:
                responses.append(f"💡 **Savings Opportunity:** Your current savings rate is {savings_rate:.1f}%. Aim for at least 20%!\n")
                responses.append(f"**Tips to save more:**\n• Cook at home instead of dining out (save ₹3,000-5,000/month)\n• Use public transport when possible\n• Review and cancel unused subscriptions\n• Set up auto-transfer to savings on salary day")
            elif savings_rate >= 20:
                responses.append(f"🌟 **Excellent!** You're saving {savings_rate:.1f}% of your income. At this rate, you'll reach your ₹{goal:,.2f} goal quickly!")
                responses.append(f"**Keep it up!** Consider investing excess savings in mutual funds or FDs for better returns.")
            else:
                responses.append(f"📈 **Decent progress!** You're saving {savings_rate:.1f}%. Try to push it to 20% to build a stronger emergency fund.")
        
        # Projection/Future
        elif any(word in message for word in ['project', 'future', 'end of month', 'predict']):
            projected = insights['projected_monthly']
            budget = insights['budget']
            
            if projected > budget:
                over_by = projected - budget
                responses.append(f"🔮 **Projection Alert:** At your current spending rate (₹{insights['daily_average']:,.2f}/day), you'll spend ₹{projected:,.2f} by month-end.")
                responses.append(f"That's **₹{over_by:,.2f} OVER** your budget! 🚨")
                responses.append(f"\n**Action needed:** Reduce daily spending by ₹{(over_by/30):,.2f} to stay within budget.")
            else:
                under_by = budget - projected
                responses.append(f"✅ **Projection:** You'll spend approximately ₹{projected:,.2f} this month, leaving ₹{under_by:,.2f} under budget. Well done!")
        
        # Advice/Recommendations
        elif any(word in message for word in ['advice', 'tips', 'help', 'reduce', 'cut']):
            responses.append(f"💰 **Smart Money Tips for Indians:**\n\n")
            responses.append(f"1. **50-30-20 Rule:** Allocate 50% to needs, 30% to wants, 20% to savings")
            responses.append(f"2. **Emergency Fund:** Keep 6 months expenses in liquid savings (you need ~₹{insights['budget']*6:,.0f})")
            responses.append(f"3. **Tax Saving:** Invest in ELSS, PPF, or NPS under Section 80C")
            responses.append(f"4. **UPI Rewards:** Use apps like Google Pay/PhonePe for cashback on bills")
            responses.append(f"5. **Compare Prices:** Use PriceHistory or Buyhatke before online shopping")
            
            if insights['top_category']:
                top_cat = insights['top_category'][0]
                if top_cat == 'food':
                    responses.append(f"\n🍔 **Food Tip:** Your dining out is high. Try meal prepping on Sundays - saves ₹200-300/day!")
                elif top_cat == 'shopping':
                    responses.append(f"\n🛍️ **Shopping Tip:** Wait 48 hours before non-essential purchases. Use 'No Cost EMI' wisely, not impulsively.")
                elif top_cat == 'transport':
                    responses.append(f"\n🚗 **Transport Tip:** Consider Metro/bus passes. If using Ola/Uber daily, check Ola Select or Uber Pass for savings.")
        
        # Specific category queries
        elif 'food' in message or 'dining' in message or 'restaurant' in message:
            food_spent = insights['category_spending'].get('food', 0)
            budget_food = insights['budget'] * 0.30
            responses.append(f"🍔 **Food Analysis:** You've spent ₹{food_spent:,.2f} on food this month.")
            if food_spent > budget_food:
                responses.append(f"That's {(food_spent/budget_food)*100:.0f}% of your food budget (₹{budget_food:,.0f}). Consider home cooking!")
            else:
                responses.append(f"You're within the recommended 30% food budget. Good job!")
                
        elif 'transport' in message or 'petrol' in message or 'fuel' in message:
            trans_spent = insights['category_spending'].get('transport', 0)
            responses.append(f"🚗 **Transport:** ₹{trans_spent:,.2f} spent. With petrol prices high, consider:")
            responses.append(f"• Carpooling via Quick Ride or S Ride")
            responses.append(f"• Metro for daily commute (save ₹2,000-3,000/month)")
            responses.append(f"• Maintain tyre pressure for 10% better mileage")
        
        # Default response
        else:
            responses.append(f"🤖 I can help you with:\n")
            responses.append(f"• Checking your budget status (try: 'What's my budget?')")
            responses.append(f"• Analyzing spending patterns (try: 'Where is my money going?')")
            responses.append(f"• Savings advice (try: 'How can I save more?')")
            responses.append(f"• Future projections (try: 'Will I exceed my budget?')")
            responses.append(f"\nWhat would you like to know about your ₹{insights['total_spent']:,.2f} spending this month?")
        
        return "\n".join(responses)

# Routes
@app.route('/')
def index():
    if 'user_id' not in session:
        return render_template('login.html')
    return render_template('dashboard.html')

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=generate_password_hash(data['password']),
        monthly_budget=float(data.get('monthly_budget', 30000)),
        savings_goal=float(data.get('savings_goal', 100000))
    )
    db.session.add(user)
    db.session.commit()
    
    # Add sample transactions
    sample_transactions = [
        {'amount': -2500, 'description': 'BigBasket Grocery', 'category': 'food', 'date': datetime.now() - timedelta(days=1)},
        {'amount': -1200, 'description': 'Petrol - Indian Oil', 'category': 'transport', 'date': datetime.now() - timedelta(days=2)},
        {'amount': -3500, 'description': 'Electricity Bill', 'category': 'bills', 'date': datetime.now() - timedelta(days=3)},
        {'amount': 75000, 'description': 'Monthly Salary', 'category': 'income', 'date': datetime.now() - timedelta(days=5), 'type': 'income'},
        {'amount': -800, 'description': 'Netflix + Hotstar', 'category': 'entertainment', 'date': datetime.now() - timedelta(days=4)},
        {'amount': -1500, 'description': 'Swiggy Dinner', 'category': 'food', 'date': datetime.now() - timedelta(days=1)},
        {'amount': -3000, 'description': 'DMart Shopping', 'category': 'shopping', 'date': datetime.now() - timedelta(days=6)},
    ]
    
    for trans in sample_transactions:
        t = Transaction(
            user_id=user.id,
            amount=trans['amount'],
            description=trans['description'],
            category=trans['category'],
            date=trans['date'],
            transaction_type=trans.get('type', 'expense')
        )
        db.session.add(t)
    
    db.session.commit()
    session['user_id'] = user.id
    return jsonify({'success': True, 'user_id': user.id})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()
    
    if user and check_password_hash(user.password_hash, data['password']):
        session['user_id'] = user.id
        return jsonify({'success': True, 'user_id': user.id})
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'success': True})

@app.route('/api/user')
def get_user():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    user = User.query.get(session['user_id'])
    return jsonify({
        'username': user.username,
        'email': user.email,
        'monthly_budget': user.monthly_budget,
        'savings_goal': user.savings_goal
    })

@app.route('/api/transactions', methods=['GET', 'POST'])
def transactions():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    user_id = session['user_id']
    
    if request.method == 'POST':
        data = request.json
        trans = Transaction(
            user_id=user_id,
            amount=float(data['amount']) if data['type'] == 'income' else -abs(float(data['amount'])),
            description=data['description'],
            category=data['category'],
            date=datetime.strptime(data['date'], '%Y-%m-%d'),
            transaction_type=data['type']
        )
        db.session.add(trans)
        db.session.commit()
        return jsonify({'success': True, 'id': trans.id})
    
    # GET request
    trans_list = Transaction.query.filter_by(user_id=user_id).order_by(Transaction.date.desc()).all()
    return jsonify([{
        'id': t.id,
        'amount': t.amount,
        'description': t.description,
        'category': t.category,
        'date': t.date.strftime('%Y-%m-%d'),
        'type': t.transaction_type
    } for t in trans_list])

@app.route('/api/transactions/<int:id>', methods=['DELETE'])
def delete_transaction(id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    trans = Transaction.query.get_or_404(id)
    if trans.user_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    db.session.delete(trans)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/stats')
def get_stats():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    insights = FinanceAI.analyze_spending(session['user_id'])
    if not insights:
        return jsonify({'error': 'No data'}), 404
    
    # Get last month for comparison
    today = datetime.now()
    last_month = today.replace(month=today.month-1 if today.month > 1 else 12)
    if today.month == 1:
        last_month = last_month.replace(year=today.year-1)
    
    last_month_start = last_month.replace(day=1)
    last_month_end = today.replace(day=1) - timedelta(days=1)
    
    last_month_trans = Transaction.query.filter(
        Transaction.user_id == session['user_id'],
        Transaction.date >= last_month_start,
        Transaction.date <= last_month_end
    ).all()
    
    last_month_spent = sum(abs(t.amount) for t in last_month_trans if t.amount < 0)
    
    change_pct = ((insights['total_spent'] - last_month_spent) / last_month_spent * 100) if last_month_spent > 0 else 0
    
    return jsonify({
        'total_balance': insights['total_income'] - insights['total_spent'],
        'monthly_spending': insights['total_spent'],
        'monthly_income': insights['total_income'],
        'budget_remaining': insights['remaining_budget'],
        'budget_used_pct': (insights['total_spent'] / insights['budget']) * 100 if insights['budget'] > 0 else 0,
        'savings_rate': insights['savings_rate'],
        'daily_average': insights['daily_average'],
        'projected_monthly': insights['projected_monthly'],
        'top_category': insights['top_category'],
        'category_spending': insights['category_spending'],
        'month_over_month_change': change_pct,
        'savings_goal_progress': (insights['total_income'] - insights['total_spent']) / User.query.get(session['user_id']).savings_goal * 100
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    message = data.get('message', '')
    
    # Generate AI response
    response = FinanceAI.get_response(session['user_id'], message)
    
    # Save to history
    chat_msg = ChatMessage(
        user_id=session['user_id'],
        message=message,
        response=response
    )
    db.session.add(chat_msg)
    db.session.commit()
    
    return jsonify({
        'response': response,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/chat/history')
def chat_history():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    history = ChatMessage.query.filter_by(user_id=session['user_id']).order_by(ChatMessage.timestamp.desc()).limit(50).all()
    return jsonify([{
        'message': h.message,
        'response': h.response,
        'timestamp': h.timestamp.isoformat()
    } for h in reversed(history)])

@app.route('/api/import', methods=['POST'])
def import_csv():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    imported = 0
    
    for row in data.get('transactions', []):
        try:
            trans = Transaction(
                user_id=session['user_id'],
                amount=-abs(float(row['amount'])),
                description=row['description'],
                category=row.get('category', 'other'),
                date=datetime.strptime(row['date'], '%Y-%m-%d'),
                transaction_type='expense'
            )
            db.session.add(trans)
            imported += 1
        except:
            continue
    
    db.session.commit()
    return jsonify({'success': True, 'imported': imported})

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=False)

