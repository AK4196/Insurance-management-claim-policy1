import csv
import os
import numpy as np
import matplotlib.pyplot as plt

DEDUCTIBLE = 2500

BASE = os.path.dirname(os.path.abspath(__file__))
POLICY_FILE = BASE + r"\data\policies.csv"
CLAIM_FILE = BASE + r"\data\claims.csv"
CHART1 = BASE + r"\charts\premium_by_risk.png"
CHART2 = BASE + r"\charts\claim_status.png"
CHART3 = BASE + r"\charts\remaining_coverage.png"


def premium(coverage, risk):
    if risk == "high":
        return int(coverage) * 0.03
    else:
        return int(coverage) * 0.02


def check_claim(amount, remaining):
    if amount <= 0 or amount > remaining:
        return "Rejected", 0

    payout = amount - DEDUCTIBLE

    if payout < 0:
        payout = 0

    return "Approved", payout


def add_row(filename, row):
    with open(filename, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(row)


def load_data():
    policies = {}

    with open(POLICY_FILE, "r", newline="") as f:
        rows = csv.DictReader(f)

        for r in rows:
            policy_id = r["policy_id"]

            policies[policy_id] = {"policy_id": policy_id, "holder": r["holder"],"coverage": int(r["coverage"]),"risk": r["risk"],"remaining": int(r["coverage"])}

    with open(CLAIM_FILE, "r", newline="") as f:
        claims = list(csv.DictReader(f))

    for c in claims:
        policy_id = c["policy_id"]

        if policy_id in policies:
            policies[policy_id]["remaining"] -= int(c["payout"])

    return policies, claims


def summary_text(policies, claims):
    total_premium = 0
    total_payout = 0

    for p in policies.values():
        total_premium += premium(p["coverage"], p["risk"])

    for c in claims:
        total_payout += int(c["payout"])

    return ( f"Total policies: {len(policies)}\n" f"Total premium: Rs. {total_premium:,.0f}\n" f"Total claims: {len(claims)}\n"  f"Total payout: Rs. {total_payout:,}")


def make_bar_charts(policies, claims):
    bands = ["low", "high"]
    premiums = []

    for b in bands:
        total = 0

        for p in policies.values():
            if p["risk"] == b:
                total += premium(p["coverage"], p["risk"])

        premiums.append(total)

    statuses = ["Approved", "Rejected"]
    counts = []

    for s in statuses:
        count = 0

        for c in claims:
            if c["status"] == s:
                count += 1

        counts.append(count)

    premiums = np.array(premiums)
    counts = np.array(counts)

    plt.figure()
    plt.bar(bands, premiums)
    plt.title("Premium By Risk")
    plt.xlabel("Risk")
    plt.ylabel("Premium (Rs.)")
    plt.savefig(CHART1)
    plt.show()
    plt.close()

    plt.figure()
    plt.bar(statuses, counts)
    plt.title("Claim Status")
    plt.xlabel("Status")
    plt.ylabel("Number of Claims")
    plt.savefig(CHART2)
    plt.show()
    plt.close()


def make_line_graph(policies):
    if not policies:
        print("No policies available for line graph.")
        return

    ids = []
    remaining = []

    for p in policies.values():
        ids.append(p["policy_id"])
        remaining.append(p["remaining"])

    plt.figure()
    plt.plot(ids, remaining, marker="o", color="green")
    plt.title("Remaining Coverage per Policy")
    plt.xlabel("Policy ID")
    plt.ylabel("Remaining Coverage (Rs.)")
    plt.grid(True)
    plt.savefig(CHART3)
    plt.show()
    plt.close()


def make_report(policies, claims):
    make_bar_charts(policies, claims)
    make_line_graph(policies)


def show(policy):
    print("\nPolicy ID:", policy["policy_id"])
    print("Holder:", policy["holder"])
    print("Coverage: Rs.", policy["coverage"])
    print("Remaining Coverage: Rs.", policy["remaining"])
    print("Risk:", policy["risk"])
    print("Premium: Rs.", premium(
        policy["coverage"], policy["risk"] ))


def get_amount(message):
    while True:
        value = input(message).strip()

        if value.isdecimal() and int(value) > 0:
            return int(value)
        else:
            print("Please enter a valid amount.")


def register_policy(policies):
    policy_id = input("Policy ID: ").strip().upper()
    holder = input("Holder Name: ").strip().title()

    if not policy_id or not holder or policy_id in policies:
        print("Invalid or already existing Policy ID.")
        return

    coverage = get_amount("Coverage Amount: ")
    risk = input("Risk (low/high): ").strip().lower()

    if risk not in ("low", "high"):
        print("Risk must be low or high.")
        return

    add_row(POLICY_FILE, [policy_id, holder, coverage, risk])
    print("Policy registered successfully!")


def submit_claim(policies):
    policy_id = input("Enter Policy ID: ").strip().upper()

    if policy_id not in policies:
        print("Policy not found.")
        return

    amount = get_amount("Enter Claim Amount: ")

    status, payout = check_claim( amount, policies[policy_id]["remaining"] )

    add_row(CLAIM_FILE, [policy_id, amount, payout, status])

    print("\nClaim Status:", status)
    print("Payout: Rs.", payout)


def main():
    while True:
        print("\n======================================")
        print(" INSURANCE PREMIUM AND CLAIMS SYSTEM")
        print("======================================")
        print("1. Register New Policy")
        print("2. View All Policies")
        print("3. Search Policy")
        print("4. Submit Insurance Claim")
        print("5. View All Claims")
        print("6. View Financial Summary")
        print("7. View Remaining Coverage")
        print("8. Generate Graphs")
        print("9. Exit")

        choice = input("\nSelect what you want to see: ").strip()

        policies, claims = load_data()

        if choice == "1":
            register_policy(policies)

        elif choice == "2":
            if not policies:
                print("No policies available.")
            else:
                for p in policies.values():
                    show(p)

        elif choice == "3":
            policy_id = input("Enter Policy ID: ").strip().upper()

            if policy_id in policies:
                show(policies[policy_id])
            else:
                print("Policy not found.")

        elif choice == "4":
            submit_claim(policies)

        elif choice == "5":
            if not claims:
                print("No claims available.")
            else:
                for c in claims:
                    print( "\nPolicy ID:", c["policy_id"], "\nClaim Amount: Rs.", c["amount"], "\nPayout: Rs.", c["payout"], "\nStatus:", c["status"])

        elif choice == "6":
            print("\nFINANCIAL SUMMARY")
            print("--------------------------")
            print(summary_text(policies, claims))

        elif choice == "7":
            if not policies:
                print("No policies available.")
            else:
                for p in policies.values():
                    print( p["policy_id"], "|", p["holder"], "| Remaining: Rs.", p["remaining"])

        elif choice == "8":
            make_report(policies, claims)

        elif choice == "9":
            print("Thank you for using Insurance Management System!")
            break

        else:
            print("Invalid choice. Please select 1 to 9.")

if __name__ == "__main__":
    main()
