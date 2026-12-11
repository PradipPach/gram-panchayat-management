import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:root@localhost:3306/gram_panchayat?charset=utf8mb4",
)
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key-before-real-use-1234")
TOKEN_HOURS = int(os.getenv("TOKEN_HOURS", "8"))

FIN_YEAR = "2026-27"        # current financial year
DUE_MONTH_DAY = (12, 31)    # tax due date every year: 31 December
RATE_PER_SQFT = 2.2         # house 1.50 + water 0.50 + lighting 0.20 (Rs per sq ft)
PENALTY_PER_MONTH = 0.02    # 2% of pending amount for every month after due date
