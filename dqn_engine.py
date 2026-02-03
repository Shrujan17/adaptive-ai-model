import random

topics = ["Basics", "Loops", "Functions", "OOP", "Projects"]

def recommend_next(score):
    """
    Lightweight adaptive recommender (Final Year Demo Version)

    If score is high → suggest advanced topics
    If score is low → suggest revision/practice topics
    """

    if score >= 7:
        return random.choice(["Projects", "Advanced Practice"])
    elif score >= 4:
        return random.choice(["Functions", "OOP"])
    else:
        return random.choice(["Basics Revision", "Loops Practice"])
