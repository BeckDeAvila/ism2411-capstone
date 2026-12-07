"""
ISM2411 Capstone - Small-Business Loan Portfolio
Author: Beck DeAvila
Date: December 6, 2026

Business Questions:
1. How do average loan amounts compare across industries?
2. How much money did the bank make and lose across industries?
3. How does loan term length relate to profitability?

AI Disclosure: ChatGPT was used to help with Python syntax.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. LOAD
DATA_FILE = "data/capstone_finance.csv"

df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()

print("\nMissing values:")
print(df.isnull().sum())

print("\nDescriptive statistics:")
print(df.describe())

print("\nColumn names:")
print(df.columns.tolist())
# Inspect categories
print("\nIndustries:")
print(df["Industry"].value_counts())

print("\nRegions:")
print(df["Region"].value_counts())

print("\nLoan statuses:")
print(df["Loan Status"].value_counts())

print("\nDuplicate rows:")
print(df.duplicated().sum())

print("\nInvalid dates:")
dates = pd.to_datetime(df["Application Date"], errors="coerce")
print(dates.isna().sum())
# 2. CLEAN

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Standardize industry names
df["industry"] = df["industry"].str.strip().str.title()

# Fix spelling errors
df["industry"] = df["industry"].replace({
    "Resturants": "Restaurants",
    "Constrction": "Construction"
})

# Convert money columns into numbers
for col in ["loan_amount", "profit"]:
    df[col] = df[col].str.replace("$", "", regex=False)
    df[col] = df[col].str.replace(",", "", regex=False)
    df[col] = df[col].astype(float)

# Parse dates, including mixed date formats
df["application_date"] = pd.to_datetime(
    df["application_date"], format="mixed", errors="coerce"
)

# Remove duplicate records
df = df.drop_duplicates()

print("\nUpdated industries:")
print(df["industry"].value_counts())

print("\nRemaining missing values:")
print(df.isnull().sum())

print("\nUpdated statistics:")
print(df.describe())
# Remove missing or invalid application dates
# Loans without valid dates cannot be analyzed by time.
df = df.dropna(subset=["application_date"])

# Keep missing regions as Unknown to avoid losing loan data.
df["region"] = df["region"].fillna("Unknown")

# Fill missing credit scores with the median to keep more records.
df["credit_score"] = df["credit_score"].fillna(
    df["credit_score"].median()
)

# Remove 9999 employees because it is an incorrect placeholder.
df = df[df["employees"] != 9999]

# Keep negative profits because they represent loan losses.

# Check cleaned data
print("\nFinal clean shape:", df.shape)
print(df.isnull().sum())
print(df.describe())

# Save cleaned data
df.to_csv("data/clean_data.csv", index=False)
# 3. DERIVED COLUMNS

df["month"] = df["application_date"].dt.month
df["quarter"] = df["application_date"].dt.quarter
df["profitable"] = df["profit"] > 0

# 4. DESCRIPTIVE SUMMARY

print("\nClean descriptive statistics:")
print(df.describe())

print("\nAverage loan amount by industry:")
print(df.groupby("industry")["loan_amount"].mean())

print("\nProfit by industry:")
print(df.groupby("industry")["profit"].sum())

print("\nProfitability by loan term:")
print(df.groupby("term_months")["profitable"].mean() * 100)
# 5. BUSINESS QUESTION 1

loan_average = df.groupby("industry")["loan_amount"].mean()
loan_average = loan_average.sort_values()

plt.figure(figsize=(10, 6))
loan_average.plot(kind="barh", color="steelblue")
plt.title("Average Loan Amount by Industry")
plt.xlabel("Average Loan Amount ($)")
plt.ylabel("Industry")
plt.tight_layout()
plt.savefig("charts/q1_loan_amount.png", dpi=150, bbox_inches="tight")
plt.close()
# 6. BUSINESS QUESTION 2

gains = df[df["profit"] > 0].groupby("industry")["profit"].sum()
losses = df[df["profit"] < 0].groupby("industry")["profit"].sum()

profit_comparison = pd.DataFrame({
    "Gains": gains,
    "Losses": losses
}).fillna(0)

profit_comparison.plot(
    kind="bar", figsize=(11, 6),
    color=["green", "red"]
)

plt.title("Loan Profits and Losses by Industry")
plt.xlabel("Industry")
plt.ylabel("Profit and Loss ($)")
plt.xticks(rotation=45, ha="right")
plt.axhline(0, color="black")
plt.tight_layout()
plt.savefig("charts/q2_profit.png", dpi=150, bbox_inches="tight")
plt.close()

print("\nGains and losses by industry:")
print(profit_comparison)
# 7. BUSINESS QUESTION 3

term_profit = df.groupby("term_months")["profitable"].mean() * 100

plt.figure(figsize=(9, 6))
term_profit.plot(kind="bar", color="purple")
plt.title("Percentage of Profitable Loans by Term Length")
plt.xlabel("Loan Term (Months)")
plt.ylabel("Profitable Loans (%)")
plt.ylim(0, 100)
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/q3_term_profitability.png", dpi=150, bbox_inches="tight")
plt.close()

# 8. SAVE CLEAN DATA

df.to_csv("data/clean_data.csv", index=False)

print("\nCapstone complete. All charts saved.")
# Q1 Findings:
# Healthcare received the highest average loan of $105,580.28.
# Transportation received the lowest at $97,700.35.
# The difference was $7,879.93.

# Q2 Findings:
# Technology had the highest net profit of $1,920,420.64.
# Restaurants had the largest net loss of $4,555,808.39.
# I think the bank should be more careful when giving loans to restaurants.

# Q3 Findings:
# Loans with a term of 60 months had the highest profitability rate at 90.69%.
# All loan terms had profitability rates between 88.99% and 90.69%. I do not think loan term length makes
# a big difference in profitability based on these results.