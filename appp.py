import pandas as pd
import numpy as np

# 🔹 Load data
df = pd.read_excel(r"C:\Users\Username\Documents\Byuro\fraud_1.xlsx")
print("✅ File loaded")

# 🔥 FIX TIMEZONE
df["Accident date_"] = pd.to_datetime(df["Accident date_"], errors="coerce", utc=True)
df["Compensation validation date"] = pd.to_datetime(df["Compensation validation date"], errors="coerce", utc=True)
df["Guilty policyholder’s date of birth"] = pd.to_datetime(
    df["Guilty policyholder’s date of birth"], errors="coerce", utc=True
)

print("✅ Dates processed")

# 🔹 Feature engineering
from datetime import datetime
current_year = datetime.now().year

df["age"] = current_year - df["Guilty policyholder’s date of birth"].dt.year
df["car_age"] = current_year - df["Guilty vehicle’s production year"]

df["delay_days"] = (
    df["Compensation validation date"] - df["Accident date_"]
).dt.days

# 🔥 CLEAN
df["delay_days"] = df["delay_days"].clip(lower=0)

df["age"] = df["age"].fillna(0)
df["car_age"] = df["car_age"].fillna(0)
df["delay_days"] = df["delay_days"].fillna(0)
df["Հատուցման գումար"] = df["Հատուցման գումար"].fillna(0)

# =========================
# 🔥 IMPORTANT FEATURES
# =========================

# log transform
df["amount_log"] = np.log1p(df["Հատուցման գումար"])

# flags
df["high_amount_flag"] = (df["Հատուցման գումար"] > 500000).astype(int)
df["is_delay_suspicious"] = (df["delay_days"] > 60).astype(int)
df["is_old_car"] = (df["car_age"] > 20).astype(int)

# 🔥 NEW (CRITICAL)
df["amount_delay_interaction"] = df["amount_log"] * df["delay_days"]

# =========================
# 🔹 FEATURES
# =========================
features = [
    "amount_log",
    "age",
    "car_age",
    "delay_days",
    "high_amount_flag",
    "is_delay_suspicious",
    "is_old_car",
    "amount_delay_interaction"
]

X = df[features]
y = df["fraud"]

# 🔹 Split
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 🔹 Model
from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier(
    class_weight={0:1, 1:12},   # 🔥 ավելի ուժեղ fraud focus
    n_estimators=150,
    max_depth=12,
    random_state=42
)

print("🚀 Training...")
model.fit(X_train, y_train)

# 🔹 Evaluation
from sklearn.metrics import classification_report
probs = model.predict_proba(X_test)[:, 1]
preds = (probs > 0.15).astype(int)

print(classification_report(y_test, preds))

# 🔹 Save
import joblib, os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

joblib.dump(model, os.path.join(BASE_DIR, "model.pkl"))

print("✅ Model saved")