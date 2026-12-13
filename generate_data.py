
import pandas as pd
import random

random.seed(42)

reviews = [
    (5, "The room was clean, the staff were friendly, and breakfast was excellent."),
    (1, "The bathroom was dirty and the bedsheets were not changed."),
    (2, "The receptionist was rude and check-in took too long."),
    (1, "The air conditioner was broken and the room was very hot."),
    (2, "My food arrived cold and the breakfast options were limited."),
    (1, "I was charged twice for the same room booking."),
    (3, "The room was comfortable, but the bathroom cleaning was poor."),
    (2, "The Wi-Fi was not working and the television had no signal."),
    (4, "The staff were helpful, but room service took a long time."),
    (5, "Excellent service, clean rooms, and delicious food."),
    (1, "The shower was leaking, the lights were broken, and the air conditioner did not work. The receptionist was rude and my bill included an extra charge."),
    (4, "The hotel was peaceful and the front desk staff were welcoming."),
    (2, "The room smelled bad and the floor was not cleaned."),
    (3, "The restaurant service was slow, but the food tasted good."),
    (1, "The payment was taken from my card twice and the final bill was incorrect."),
    (4, "The room was clean, but the television remote was broken."),
    (2, "Check-in was delayed and the receptionist could not find my reservation."),
    (5, "Everything was perfect. The staff were polite and the room was spotless."),
    (1, "There was no hot water in the bathroom."),
    (3, "The breakfast was good, but the tables in the dining area were dirty.")
]

branches = ["Chennai Central", "Bengaluru City", "Hyderabad Plaza", "Mumbai Grand"]
months = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]

rows = []

for i in range(100):
    rating, review_text = reviews[i % len(reviews)]

    rows.append({
        "review_id": f"REV{i + 1:03d}",
        "hotel_branch": random.choice(branches),
        "stay_month": random.choice(months),
        "rating": rating,
        "review_text": review_text
    })

df = pd.DataFrame(rows)

df.to_csv("data/hotel_reviews.csv", index=False)

print("Dataset created successfully!")
print("Total reviews:", len(df))
print("\nFirst five reviews:")
print(df.head())
print("\nSaved to: data/hotel_reviews.csv")
