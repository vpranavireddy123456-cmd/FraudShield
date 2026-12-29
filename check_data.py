
import pandas as pd

# Load dataset
df = pd.read_csv(r"C:\Users\vprat\Downloads\archive\creditcard.csv")

print("First 5 rows:")
print(df.head())

print("\nDataset Shape:")
print(df.shape)

print("\nDataset Information:")
print(df.info())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nTransaction Distribution:")
print(df["Class"].value_counts())

print("\nDuplicate Records:")
print(df.duplicated().sum())
