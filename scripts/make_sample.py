
import random
from pathlib import Path

import pandas as pd

random.seed(42)

categories = {
    "Billing": [
        "Payment failed",
        "Refund my money",
        "Incorrect invoice"
    ],
    "IT Support": [
        "Password not working",
        "Unable to login",
        "Network issue"
    ],
    "Sales": [
        "Product price enquiry",
        "Need a quotation",
        "Purchase details"
    ],
    "Shipping": [
        "Delivery delayed",
        "Track my order",
        "Package missing"
    ],
    "Returns": [
        "Return my product",
        "Exchange request",
        "Damaged item"
    ],
    "Technical": [
        "Application crashed",
        "Software error",
        "Installation failed"
    ]
}

tickets = []

for label, messages in categories.items():
    for i in range(200):
        text = random.choice(messages)

        tickets.append({
            "text": f"{text} reference {i}",
            "label": label
        })

random.shuffle(tickets)

df = pd.DataFrame(tickets)

Path("data").mkdir(exist_ok=True)

df.to_csv("data/sample_tickets.csv", index=False)

print("Dataset created successfully")
print(df.shape)
