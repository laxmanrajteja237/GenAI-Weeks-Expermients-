
import os
from dotenv import load_dotenv

load_dotenv()


def load_config():
    """Load experiment settings from the .env file."""

    return {
        "input_price": float(os.getenv("INPUT_PRICE_PER_MILLION")),
        "output_price": float(os.getenv("OUTPUT_PRICE_PER_MILLION")),
        "requests_per_day": int(os.getenv("REQUESTS_PER_DAY")),
        "avg_input_tokens": int(os.getenv("AVG_INPUT_TOKENS")),
        "avg_output_tokens": int(os.getenv("AVG_OUTPUT_TOKENS")),
        "peak_rpm": int(os.getenv("PEAK_REQUESTS_PER_MINUTE")),
        "rpm_limit": int(os.getenv("RPM_LIMIT")),
        "tpm_limit": int(os.getenv("TPM_LIMIT")),
        "monthly_budget": float(os.getenv("MONTHLY_BUDGET_USD")),
        "daily_budget": float(os.getenv("DAILY_BUDGET_USD")),
        "safety_margin": float(os.getenv("SAFETY_MARGIN_PERCENT"))
    }


def calculate_budget(config):

    # Calculate daily token consumption
    daily_input_tokens = (
        config["requests_per_day"] * config["avg_input_tokens"]
    )

    daily_output_tokens = (
        config["requests_per_day"] * config["avg_output_tokens"]
    )

    total_daily_tokens = daily_input_tokens + daily_output_tokens

    # Calculate API cost
    daily_input_cost = (
        daily_input_tokens / 1_000_000 * config["input_price"]
    )

    daily_output_cost = (
        daily_output_tokens / 1_000_000 * config["output_price"]
    )

    daily_cost = daily_input_cost + daily_output_cost
    monthly_cost = daily_cost * 30

    # Apply safety margin
    margin_factor = 1 + config["safety_margin"] / 100

    safe_daily_cost = daily_cost * margin_factor
    safe_monthly_cost = monthly_cost * margin_factor

    # Calculate rate limits
    peak_tpm = config["peak_rpm"] * (
        config["avg_input_tokens"] + config["avg_output_tokens"]
    )

    safe_rpm = config["peak_rpm"] * margin_factor
    safe_tpm = peak_tpm * margin_factor

    # Check all limits
    daily_budget_ok = safe_daily_cost <= config["daily_budget"]
    monthly_budget_ok = safe_monthly_cost <= config["monthly_budget"]
    rpm_ok = safe_rpm <= config["rpm_limit"]
    tpm_ok = safe_tpm <= config["tpm_limit"]

    return {
        "daily_input_tokens": daily_input_tokens,
        "daily_output_tokens": daily_output_tokens,
        "total_daily_tokens": total_daily_tokens,
        "daily_cost": daily_cost,
        "monthly_cost": monthly_cost,
        "safe_daily_cost": safe_daily_cost,
        "safe_monthly_cost": safe_monthly_cost,
        "peak_tpm": peak_tpm,
        "safe_rpm": safe_rpm,
        "safe_tpm": safe_tpm,
        "daily_budget_ok": daily_budget_ok,
        "monthly_budget_ok": monthly_budget_ok,
        "rpm_ok": rpm_ok,
        "tpm_ok": tpm_ok
    }


def display_results(config, results):

    print("\n" + "=" * 55)
    print("       TOKEN ECONOMICS - COST AND RATE BUDGET")
    print("=" * 55)

    print("\n1. TOKEN USAGE")
    print("Daily input tokens :", results["daily_input_tokens"])
    print("Daily output tokens:", results["daily_output_tokens"])
    print("Total daily tokens :", results["total_daily_tokens"])

    print("\n2. API COST")
    print(f"Daily cost         : ${results['daily_cost']:.4f}")
    print(f"Monthly cost       : ${results['monthly_cost']:.4f}")
    print(f"Daily cost + margin: ${results['safe_daily_cost']:.4f}")
    print(f"Monthly + margin   : ${results['safe_monthly_cost']:.4f}")

    print("\n3. RATE LIMITS")
    print(f"Peak RPM           : {config['peak_rpm']}")
    print(f"RPM limit          : {config['rpm_limit']}")
    print(f"Peak TPM           : {results['peak_tpm']}")
    print(f"TPM limit          : {config['tpm_limit']}")
    print(f"Safe RPM           : {results['safe_rpm']:.2f}")
    print(f"Safe TPM           : {results['safe_tpm']:.2f}")

    print("\n4. BUDGET AND LIMIT CHECKS")

    checks = {
        "Daily budget": results["daily_budget_ok"],
        "Monthly budget": results["monthly_budget_ok"],
        "RPM limit": results["rpm_ok"],
        "TPM limit": results["tpm_ok"]
    }

    for name, passed in checks.items():
        print(f"{name:18}: {'PASS' if passed else 'REVIEW'}")

    print("\n5. FINAL RECOMMENDATION")

    if all(checks.values()):
        print("PASS - Usage is within all configured budgets and limits.")
    else:
        print("REVIEW - One or more budgets or limits need attention.")

    print("=" * 55)


def main():
    config = load_config()
    results = calculate_budget(config)
    display_results(config, results)


if __name__ == "__main__":
    main()
