from web3 import Web3
import json
import time
import requests
import numpy as np

RPC_URL = "http://127.0.0.1:8545"
API_URL = "http://127.0.0.1:5000/fraud-check"
CONTRACT_ADDRESS = "0x723241c2424F19458aA81336b1F5eb737424ed1D"

w3 = Web3(Web3.HTTPProvider(RPC_URL))

with open("abi.json") as f:
    abi = json.load(f)

contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=abi)

print("✅ Connected:", w3.is_connected())
print("👂 Listening...")

# ✅ start ONLY from new blocks
last_block = w3.eth.block_number


def call_api(features):
    try:
        r = requests.post(API_URL, json={"features": features}, timeout=10)
        if r.status_code == 200:
            return r.json()
        else:
            print("❌ API error:", r.text)
    except Exception as e:
        print("❌ API fail:", e)
    return None


while True:
    try:
        current_block = w3.eth.block_number

        logs = w3.eth.get_logs({
            "fromBlock": last_block,
            "toBlock": current_block,
            "address": CONTRACT_ADDRESS
        })

        for log in logs:
            try:
                event = contract.events.ClaimSubmitted().process_log(log)
            except Exception:
                continue  # 🔥 ignore bad logs (IMPORTANT)

            args = event["args"]

            claim_id = args["id"]
            amount = args["amount"]
            age = args["age"]
            car_age = args["carAge"]
            delay_days = args["delayDays"]

            print("\n🚨 NEW CLAIM")
            print(amount, age, car_age, delay_days)

            # 🔹 Features
            amount_log = np.log1p(amount)

            high_amount_flag = 1 if amount > 500000 else 0
            is_delay_suspicious = 1 if delay_days > 60 else 0
            is_old_car = 1 if car_age > 20 else 0

            amount_delay_interaction = amount_log * delay_days

            features = [
                amount,
                age,
                car_age,
                delay_days,
                high_amount_flag,
                is_delay_suspicious,
                is_old_car,
                amount_delay_interaction
            ]

            result = call_api(features)

            if not result:
                continue

            risk = result["risk_score"]
            risk_percent = int(risk * 100)

            # 🔥 Decision
            if risk_percent < 30:
                status = "🟢 APPROVED"
            elif risk_percent < 60:
                status = "🟡 REVIEW"
            else:
                status = "🔴 FRAUD"

            print(f"{status} | Risk: {risk_percent}%")

            # 🔗 Blockchain
            tx = contract.functions.fulfillFraudCheck(
                claim_id,
                risk_percent
            ).transact({'from': w3.eth.accounts[0]})

            w3.eth.wait_for_transaction_receipt(tx)

            print("✅ Sent to blockchain")

        last_block = current_block + 1
        time.sleep(2)

    except Exception as e:
        print("❌ Error:", e)
        time.sleep(2)