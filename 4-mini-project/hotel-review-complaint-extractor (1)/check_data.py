
import pandas as pd

# Read CSV file
df = pd.read_csv("data/hotel_reviews.csv")

# Display first 5 reviews
print(df.head())

# Display dataset information
print("\nTotal Reviews:", len(df))

print("\nColumn Names:")
print(df.columns.tolist())

print("\nAverage Rating:")
print(df["rating"].mean())

print("\nBranch-wise Review Count:")
print(df["hotel_branch"].value_counts())
