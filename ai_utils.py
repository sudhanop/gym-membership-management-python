import random
from datetime import datetime, timedelta

def predict_membership_renewal(member_data, payment_history):
    """
    AI utility to predict if a member will renew their membership
    
    Parameters:
    - member_data: tuple containing member information
    - payment_history: list of payment records for the member
    
    Returns:
    - probability of renewal (0-100%)
    - factors influencing the prediction
    """
    # Extract relevant data
    join_date = datetime.strptime(member_data[4], "%Y-%m-%d")
    expiry_date = datetime.strptime(member_data[5], "%Y-%m-%d")
    today = datetime.now()
    
    # Calculate membership duration in days
    membership_duration = (expiry_date - join_date).days
    
    # Calculate days until expiry
    days_until_expiry = (expiry_date - today).days
    
    # Calculate number of payments
    num_payments = len(payment_history)
    
    # Calculate average payment amount
    avg_payment = sum(payment[2] for payment in payment_history) / num_payments if num_payments > 0 else 0
    
    # Base probability
    probability = 50
    factors = []
    
    # Adjust based on membership duration
    if membership_duration > 180:  # Long-term member (>6 months)
        probability += 15
        factors.append("Long-term member (+15%)")
    elif membership_duration < 30:  # New member
        probability -= 5
        factors.append("New member (-5%)")
    
    # Adjust based on payment history
    if num_payments > 2:
        probability += 10
        factors.append("Multiple payments made (+10%)")
    
    # Adjust based on payment amount
    if avg_payment > 1500:  # Higher than average payment
        probability += 5
        factors.append("Above average payment amount (+5%)")
    
    # Adjust based on expiry proximity
    if 0 < days_until_expiry < 7:  # Expiring within a week
        probability -= 10
        factors.append("Membership expiring soon (-10%)")
    elif days_until_expiry < 0:  # Already expired
        probability -= 25
        factors.append("Membership already expired (-25%)")
    
    # Cap probability between 0 and 100
    probability = max(0, min(100, probability))
    
    return probability, factors

def recommend_workout_plan(height, weight, age, fitness_goal):
    """
    AI utility to recommend a personalized workout plan
    
    Parameters:
    - height: height in cm
    - weight: weight in kg
    - age: age in years
    - fitness_goal: string indicating the goal (weight loss, muscle gain, etc.)
    
    Returns:
    - workout plan as a string
    """
    bmi = weight / ((height/100) ** 2)
    
    # Base workout structure
    workout_days = 4  # Default to 4 days per week
    
    if age > 50:
        workout_days = 3  # Reduce for older individuals
    elif age < 25:
        workout_days = 5  # Increase for younger individuals
    
    # Adjust based on BMI
    if bmi > 30:  # Obese
        cardio_minutes = 30
        strength_sets = 3
        fitness_level = "beginner"
    elif bmi > 25:  # Overweight
        cardio_minutes = 25
        strength_sets = 4
        fitness_level = "intermediate"
    else:  # Normal or underweight
        cardio_minutes = 20
        strength_sets = 5
        fitness_level = "advanced"
    
    # Adjust based on fitness goal
    if fitness_goal.lower() == "weight loss":
        cardio_minutes += 10
        workout_focus = "high-intensity interval training, circuit training"
    elif fitness_goal.lower() == "muscle gain":
        strength_sets += 1
        cardio_minutes -= 5
        workout_focus = "progressive overload, compound exercises"
    elif fitness_goal.lower() == "endurance":
        cardio_minutes += 15
        strength_sets -= 1
        workout_focus = "endurance training, high-rep low-weight exercises"
    else:  # General fitness
        workout_focus = "balanced approach, functional training"
    
    # Generate the plan
    plan = f"""
PERSONALIZED WORKOUT PLAN
=========================
Fitness Level: {fitness_level.title()}
Workout Days: {workout_days} days per week
Focus: {workout_focus.title()}

WEEKLY SCHEDULE:
"""
    
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    workout_types = ["Push (Chest/Shoulders/Triceps)", "Pull (Back/Biceps)", "Legs", "Full Body", "Cardio", "Active Recovery"]
    
    # Assign workout days
    workout_days_list = random.sample(days, workout_days)
    workout_days_list.sort(key=days.index)
    
    for day in days:
        if day in workout_days_list:
            if workout_days <= 3:
                workout_type = "Full Body"
            else:
                workout_type = random.choice(workout_types[:4])
            
            plan += f"\n{day}: {workout_type}"
            plan += f"\n  - Strength: {strength_sets} sets per exercise"
            plan += f"\n  - Cardio: {cardio_minutes} minutes"
        else:
            plan += f"\n{day}: Rest or Light Activity"
    
    plan += f"""

NOTES:
- Warm up for 5-10 minutes before each workout
- Cool down and stretch for 5-10 minutes after each workout
- Stay hydrated throughout your workouts
- Adjust weights and intensity as needed
- Listen to your body and rest when necessary
"""
    
    return plan

