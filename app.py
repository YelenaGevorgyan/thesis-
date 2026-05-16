import joblib
import numpy as np
from flask import Flask, request, jsonify

app = Flask(__name__)

model = joblib.load("model.pkl")

THRESHOLD = 0.6


@app.route('/fraud-check', methods=['POST'])
def fraud_check():
    try:
        data = request.json

        if not data or "features" not in data:
            return jsonify({"error": "Missing features"}), 400

        f = data["features"]

        if len(f) != 8:
            return jsonify({"error": "Expected 8 features"}), 400

        # 🔹 RAW
        raw_amount = f[0]
        age = f[1]
        car_age = f[2]
        delay_days = f[3]

        high_amount_flag = f[4]
        is_delay_suspicious = f[5]
        is_old_car = f[6]

        # 🔹 TRANSFORM
        amount = np.log1p(raw_amount)

        # 🔥 recompute
        amount_delay_interaction = amount * delay_days

        X = np.array([[
            amount,
            age,
            car_age,
            delay_days,
            high_amount_flag,
            is_delay_suspicious,
            is_old_car,
            amount_delay_interaction
        ]])

        # 🔹 MODEL
        prob = float(model.predict_proba(X)[0][1])

        # =========================
        # 🔥 HARD RULES
        # =========================
        if delay_days > 120 and raw_amount > 1500000:
            prob = 0.95

        elif delay_days > 200:
            prob = 0.9

        elif raw_amount > 3000000 and car_age > 30:
            prob = 0.85

        else:
            # 🔥 SOFT BOOST (FIXED)
            risk_boost = 0

            if delay_days > 120:
                risk_boost += 0.3
            elif delay_days > 60:
                risk_boost += 0.1

            if raw_amount > 2000000:
                risk_boost += 0.15

            if car_age > 30:
                risk_boost += 0.1

            prob = min(prob + risk_boost, 1.0)

        # 🔹 FINAL DECISION
        is_fraud = prob > THRESHOLD

        return jsonify({
            "risk_score": prob,
            "is_fraud": is_fraud
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(port=5000)