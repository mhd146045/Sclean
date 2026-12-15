import pandas as pd

# 1. Generate a realistic messy dataset (or load an existing raw CSV)
raw_data = [
    {"Full Name": "  arjun MENON ", "Email": "ARJUN.MENON@Example.COM ", "Phone": "+91 98470-11223", "City": "kochi", "Amount": "1,500.00"},
    {"Full Name": "  arjun MENON ", "Email": "arjun.menon@example.com", "Phone": "9847011223", "City": "Kochi ", "Amount": "1500"},
    {"Full Name": "Sneha Nair", "Email": None, "Phone": "98471 22334", "City": "CALICUT", "Amount": "2,250.50"},
    {"Full Name": "rahul_k", "Email": "rahul.k@domain.in", "Phone": "", "City": None, "Amount": "N/A"},
    {"Full Name": "  Meera   Pillai", "Email": "Meera.Pillai@Domain.In", "Phone": "+91-9847233445", "City": "trivandrum", "Amount": "3200"},
]
raw_df = pd.DataFrame(raw_data)
raw_df.to_csv("raw_messy_leads.csv", index=False)

# 2. Clean & standardize
df = pd.read_csv("raw_messy_leads.csv")

df["Full Name"] = (
    df["Full Name"]
    .fillna("Unknown")
    .str.replace("_", " ", regex=False)
    .str.split()
    .str.join(" ")
    .str.title()
)
df["Email"] = df["Email"].fillna("Missing").str.strip().str.lower()
df["Phone"] = (
    df["Phone"]
    .fillna("")
    .astype(str)
    .str.replace(r"\D", "", regex=True)
    .str[-10:]
    .replace("", "Missing")
)
df["City"] = df["City"].fillna("Not Specified").str.strip().str.title()
df["Amount_INR"] = (
    df["Amount"]
    .astype(str)
    .str.replace(",", "", regex=False)
    .pipe(pd.to_numeric, errors="coerce")
    .fillna(0.0)
)
df = df.drop(columns=["Amount"])

# Deduplicate on normalized Email (excluding 'missing') and Phone
df = df.drop_duplicates(subset=["Full Name", "Phone"], keep="first").reset_index(drop=True)

df.to_excel("cleaned_leads.xlsx", index=False)
print(df)