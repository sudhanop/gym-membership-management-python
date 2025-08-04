import sqlite3
from datetime import datetime, timedelta
import random

# Constants
DEFAULT_MONTHLY_FEE = 1000
REFERRAL_DISCOUNT = 0.10  # 10% discount

def create_tables():
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS members
                 (id INTEGER PRIMARY KEY,
                  name TEXT,
                  email TEXT,
                  phone TEXT,
                  join_date TEXT,
                  membership_expiry TEXT,
                  referred_by INTEGER DEFAULT NULL,
                  height REAL DEFAULT NULL,
                  weight REAL DEFAULT NULL,
                  age INTEGER DEFAULT NULL,
                  target_weight REAL DEFAULT NULL,
                  FOREIGN KEY (referred_by) REFERENCES members (id))''')

    c.execute('''CREATE TABLE IF NOT EXISTS trainers
                 (id INTEGER PRIMARY KEY,
                  name TEXT,
                  email TEXT,
                  phone TEXT,
                  specialization TEXT,
                  active INTEGER DEFAULT 1)''')

    c.execute('''CREATE TABLE IF NOT EXISTS assignments
                 (id INTEGER PRIMARY KEY,
                  member_id INTEGER,
                  trainer_id INTEGER,
                  FOREIGN KEY (member_id) REFERENCES members (id),
                  FOREIGN KEY (trainer_id) REFERENCES trainers (id))''')

    c.execute('''CREATE TABLE IF NOT EXISTS payments
                 (id INTEGER PRIMARY KEY,
                  member_id INTEGER,
                  amount REAL,
                  date TEXT,
                  discount_applied REAL DEFAULT 0,
                  FOREIGN KEY (member_id) REFERENCES members (id))''')
                  
    c.execute('''CREATE TABLE IF NOT EXISTS diet_plans
                 (id INTEGER PRIMARY KEY,
                  member_id INTEGER,
                  plan_type TEXT,
                  start_date TEXT,
                  duration_days INTEGER,
                  plan_details TEXT,
                  FOREIGN KEY (member_id) REFERENCES members (id))''')

    conn.commit()
    conn.close()

def add_member(name, email, phone, join_date, membership_duration, referred_by=None, height=None, weight=None, age=None, target_weight=None):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    expiry_date = (datetime.strptime(join_date, "%Y-%m-%d") + timedelta(days=membership_duration*30)).strftime("%Y-%m-%d")
    
    c.execute("""INSERT INTO members 
                (name, email, phone, join_date, membership_expiry, referred_by, height, weight, age, target_weight) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (name, email, phone, join_date, expiry_date, referred_by, height, weight, age, target_weight))
    
    member_id = c.lastrowid
    
    # Calculate payment amount with referral discount if applicable
    amount = DEFAULT_MONTHLY_FEE * membership_duration
    discount = 0
    
    if referred_by:
        discount = amount * REFERRAL_DISCOUNT
        amount -= discount
    
    # Add payment record
    c.execute("INSERT INTO payments (member_id, amount, date, discount_applied) VALUES (?, ?, ?, ?)",
              (member_id, amount, join_date, discount))
    
    conn.commit()
    conn.close()
    return member_id

def get_all_members():
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    c.execute("""
        SELECT m.id, m.name, m.email, m.phone, m.join_date, m.membership_expiry, 
               r.name as referrer_name, m.height, m.weight, m.age, m.target_weight
        FROM members m
        LEFT JOIN members r ON m.referred_by = r.id
    """)
    members = c.fetchall()
    conn.close()
    return members

def get_member_by_id(member_id):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    c.execute("""
        SELECT * FROM members WHERE id = ?
    """, (member_id,))
    member = c.fetchone()
    conn.close()
    return member

def update_member_metrics(member_id, height, weight, age, target_weight):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    c.execute("""
        UPDATE members 
        SET height = ?, weight = ?, age = ?, target_weight = ?
        WHERE id = ?
    """, (height, weight, age, target_weight, member_id))
    conn.commit()
    conn.close()

def add_trainer(name, email, phone, specialization):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    c.execute("INSERT INTO trainers (name, email, phone, specialization, active) VALUES (?, ?, ?, ?, 1)",
              (name, email, phone, specialization))
    conn.commit()
    conn.close()

def get_all_trainers(active_only=True):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    if active_only:
        c.execute("SELECT * FROM trainers WHERE active = 1")
    else:
        c.execute("SELECT * FROM trainers")
    trainers = c.fetchall()
    conn.close()
    return trainers

def remove_trainer(trainer_id):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    # Instead of deleting, mark as inactive
    c.execute("UPDATE trainers SET active = 0 WHERE id = ?", (trainer_id,))
    conn.commit()
    conn.close()

def reactivate_trainer(trainer_id):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    c.execute("UPDATE trainers SET active = 1 WHERE id = ?", (trainer_id,))
    conn.commit()
    conn.close()

def add_payment(member_id, amount, date, discount_applied=0):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    c.execute("INSERT INTO payments (member_id, amount, date, discount_applied) VALUES (?, ?, ?, ?)",
              (member_id, amount, date, discount_applied))
    conn.commit()
    conn.close()

def get_all_payments():
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    c.execute("""
        SELECT payments.id, payments.member_id, payments.amount, payments.date, 
               members.name, payments.discount_applied 
        FROM payments 
        JOIN members ON payments.member_id = members.id
    """)
    payments = c.fetchall()
    conn.close()
    return payments

def get_expired_memberships():
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    c.execute("SELECT * FROM members WHERE membership_expiry < ?", (today,))
    expired_members = c.fetchall()
    conn.close()
    return expired_members

def add_diet_plan(member_id, plan_type, start_date, duration_days, plan_details):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    c.execute("""
        INSERT INTO diet_plans (member_id, plan_type, start_date, duration_days, plan_details)
        VALUES (?, ?, ?, ?, ?)
    """, (member_id, plan_type, start_date, duration_days, plan_details))
    conn.commit()
    conn.close()

def get_diet_plans_for_member(member_id):
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    c.execute("SELECT * FROM diet_plans WHERE member_id = ? ORDER BY start_date DESC", (member_id,))
    plans = c.fetchall()
    conn.close()
    return plans

def add_initial_members():
    members = [
        ("Arjun Nair", "arjun.nair@email.com", "9876543210", 175, 70, 28, 75),
        ("Priya Menon", "priya.menon@email.com", "9876543211", 162, 55, 24, 52),
        ("Rahul Krishnan", "rahul.krishnan@email.com", "9876543212", 180, 85, 32, 80),
        ("Anjali Suresh", "anjali.suresh@email.com", "9876543213", 165, 58, 26, 55),
        ("Vikram Pillai", "vikram.pillai@email.com", "9876543214", 178, 82, 30, 78),
        ("Deepa Iyer", "deepa.iyer@email.com", "9876543215", 160, 53, 25, 50),
        ("Karthik Raman", "karthik.raman@email.com", "9876543216", 175, 75, 29, 72),
        ("Lakshmi Venkatesh", "lakshmi.venkatesh@email.com", "9876543217", 163, 56, 27, 54),
        ("Sanjay Nambiar", "sanjay.nambiar@email.com", "9876543218", 182, 88, 33, 83),
        ("Meera Rajesh", "meera.rajesh@email.com", "9876543219", 168, 60, 28, 57)
    ]
    
    member_ids = []
    for i, member_data in enumerate(members):
        name, email, phone, height, weight, age, target_weight = member_data
        join_date = (datetime.now() - timedelta(days=random.randint(0, 180))).strftime("%Y-%m-%d")
        membership_duration = random.choice([1, 3, 6, 12])
        
        # Every third member is referred by the first member
        referred_by = member_ids[0] if i > 0 and i % 3 == 0 and member_ids else None
        
        member_id = add_member(name, email, phone, join_date, membership_duration, 
                              referred_by, height, weight, age, target_weight)
        member_ids.append(member_id)

def add_initial_trainers():
    trainers = [
        ("Arun Kumar", "arun.kumar@email.com", "9876543220", "Strength Training"),
        ("Divya Shankar", "divya.shankar@email.com", "9876543221", "Yoga"),
        ("Rajesh Menon", "rajesh.menon@email.com", "9876543222", "Cardio"),
        ("Sunita Patel", "sunita.patel@email.com", "9876543223", "Nutrition")
    ]
    
    for trainer in trainers:
        add_trainer(*trainer)

def update_payments_to_standard_rate():
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    
    # Get all payments
    c.execute("SELECT id, member_id, date FROM payments")
    payments = c.fetchall()
    
    # Update each payment to the standard rate
    for payment_id, member_id, date in payments:
        # Get member's join date and membership duration
        c.execute("SELECT join_date, membership_expiry FROM members WHERE id = ?", (member_id,))
        join_date, expiry_date = c.fetchone()
        
        join_date_obj = datetime.strptime(join_date, "%Y-%m-%d")
        expiry_date_obj = datetime.strptime(expiry_date, "%Y-%m-%d")
        
        # Calculate duration in months
        duration_days = (expiry_date_obj - join_date_obj).days
        duration_months = max(1, round(duration_days / 30))
        
        # Calculate standard amount
        standard_amount = DEFAULT_MONTHLY_FEE * duration_months
        
        # Update payment
        c.execute("UPDATE payments SET amount = ? WHERE id = ?", (standard_amount, payment_id))
    
    conn.commit()
    conn.close()

def check_and_add_initial_data():
    conn = sqlite3.connect('gym.db')
    c = conn.cursor()
    
    c.execute("SELECT COUNT(*) FROM members")
    member_count = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM trainers")
    trainer_count = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM payments")
    payment_count = c.fetchone()[0]
    
    conn.close()
    
    if member_count == 0:
        add_initial_members()
    
    if trainer_count == 0:
        add_initial_trainers()
    
    # Update all payments to standard rate
    update_payments_to_standard_rate()

def generate_diet_plan(height, weight, age, target_weight, duration_days, plan_type):
    """
    Generate a diet plan based on user metrics and goals
    """
    bmi = weight / ((height/100) ** 2)
    weight_difference = abs(target_weight - weight)
    daily_calories = 0
    
    # Calculate base metabolic rate (BMR) using Harris-Benedict equation
    if plan_type == "Weight Loss":
        # For weight loss
        bmr = 10 * weight + 6.25 * height - 5 * age
        bmr = bmr + 5 if age < 30 else bmr - 5  # Adjust for age
        daily_calories = bmr * 0.8  # 20% caloric deficit
    else:
        # For weight gain
        bmr = 10 * weight + 6.25 * height - 5 * age
        bmr = bmr + 5 if age < 30 else bmr - 5  # Adjust for age
        daily_calories = bmr * 1.2  # 20% caloric surplus
    
    # Round calories to nearest 50
    daily_calories = round(daily_calories / 50) * 50
    
    # Generate meal plan
    if plan_type == "Weight Loss":
        breakfast = f"• Oatmeal with fruits ({int(daily_calories * 0.25)} calories)\n• 1 boiled egg\n• Green tea"
        lunch = f"• Grilled chicken salad ({int(daily_calories * 0.35)} calories)\n• 1 cup brown rice\n• Steamed vegetables"
        dinner = f"• Baked fish ({int(daily_calories * 0.3)} calories)\n• Quinoa\n• Mixed vegetables"
        snacks = f"• Greek yogurt with nuts ({int(daily_calories * 0.1)} calories)\n• Fresh fruits"
    else:
        breakfast = f"• Protein smoothie ({int(daily_calories * 0.25)} calories)\n• 3 egg omelet with vegetables\n• Whole grain toast"
        lunch = f"• Chicken/paneer curry ({int(daily_calories * 0.3)} calories)\n• 2 cups brown rice\n• Lentil soup"
        dinner = f"• Grilled meat/tofu ({int(daily_calories * 0.3)} calories)\n• Sweet potatoes\n• Steamed vegetables"
        snacks = f"• Protein shake ({int(daily_calories * 0.15)} calories)\n• Nuts and dried fruits\n• Peanut butter sandwich"
    
    # Exercise recommendations
    if plan_type == "Weight Loss":
        exercise = "• 30-45 minutes of cardio 5 days a week\n• Strength training 2-3 days a week\n• 10,000 steps daily"
    else:
        exercise = "• Strength training 4-5 days a week\n• Limited cardio (20 minutes, 2-3 days)\n• Focus on compound exercises"
    
    # Supplements
    if plan_type == "Weight Loss":
        supplements = "• Multivitamin\n• Omega-3\n• Green tea extract (optional)"
    else:
        supplements = "• Whey protein\n• Creatine\n• Multivitamin\n• Omega-3"
    
    # Water intake
    water = f"• {weight * 0.033:.1f} liters daily (minimum)"
    
    # Combine all sections
    plan = f"""
AI-GENERATED {plan_type.upper()} DIET PLAN
=======================================
Duration: {duration_days} days
Daily Calorie Target: {daily_calories} calories

DAILY MEAL PLAN:
---------------
BREAKFAST:
{breakfast}

LUNCH:
{lunch}

DINNER:
{dinner}

SNACKS:
{snacks}

EXERCISE RECOMMENDATIONS:
-----------------------
{exercise}

SUPPLEMENTS:
-----------
{supplements}

HYDRATION:
---------
{water}

NOTES:
-----
• Adjust portions based on hunger and energy levels
• Consume protein within 30 minutes after workout
• Get 7-8 hours of sleep daily
• Track your progress weekly
"""
    
    return plan

