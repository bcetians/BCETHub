
from blog.models import Holiday
from django.utils import timezone
from django.db.models import Q
import random

# get holidays
def holiday_(request):
    today = timezone.localdate()

    active_class_holidays = list(
        Holiday.objects.filter(
            is_class=True,
        ).filter(
            Q(holiday_start__lte=today, holiday_end__gte=today) |
            Q(holiday_start=today, holiday_end__isnull=True) |
            Q(holiday_start__isnull=True, holiday_end=today)
        ).order_by("holiday_start")
    )

    active_mess_holidays = list(
        Holiday.objects.filter(
            is_mess=True,
        ).filter(
            Q(holiday_start__lte=today, holiday_end__gte=today) |
            Q(holiday_start=today, holiday_end__isnull=True) |
            Q(holiday_start__isnull=True, holiday_end=today)
        ).order_by("holiday_start")
    )

    return {
        "holiday_": Holiday.objects.all(),
        "today_": today,
        "active_class_holidays": active_class_holidays,
        "active_mess_holidays": active_mess_holidays,
    }

# get greeting
def get_greeting(request):
    now = timezone.localtime()
    hour = now.hour

    if 5 <= hour < 12:
        greetings = [
            ("Good Morning", "☀️", "A fresh day brings new opportunities to learn and grow."),
            ("Rise and Shine", "🌅", "Start your day with fresh energy and a positive mindset."),
            ("Morning, Engineers", "☀️", "Every great achievement begins with a small step."),
            ("A New Day Begins", "🌤️", "Make today productive, meaningful and memorable."),
        ]

    elif 12 <= hour < 17:
        greetings = [
            ("Good Afternoon", "🌤️", "Stay focused, keep learning and make every moment count."),
            ("Keep Going", "🚀", "Consistency and dedication lead to great results."),
            ("Afternoon Update", "☀️", "Take a moment to recharge and get back to your goals."),
            ("Halfway Through the Day", "📚", "Keep your momentum going. Your efforts matter."),
        ]

    elif 17 <= hour < 21:
        greetings = [
            ("Good Evening", "🌆", "A perfect time to reflect, explore and learn something new."),
            ("Evening, Engineers", "🌇", "Keep building your skills, one day at a time."),
            ("Welcome Back", "✨", "Make some time for learning and personal growth."),
            ("Evening Vibes", "🌙", "Small improvements today create bigger opportunities tomorrow."),
        ]

    else:
        greetings = [
            ("Night Owl Mode", "🦉", "Great ideas can begin at any hour. Keep your goals in sight."),
            ("Late Night Greetings", "🌙", "Stay curious, stay inspired and take care of yourself."),
            ("Burning the Midnight Oil", "💡", "Every learning journey is built with patience and dedication."),
            ("A Quiet Night", "✨", "Reflect on your progress and prepare for a better tomorrow."),
        ]

    greeting, emoji, message = random.choice(greetings)
    context = {
        'greeting': greeting,
        'emoji': emoji,
        'message': message,
    }
    return context
