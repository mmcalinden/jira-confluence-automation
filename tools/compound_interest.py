"""Calculate A = P * (1 + r / n) ** (n * t), with r supplied as a percentage."""

import argparse
from decimal import ROUND_HALF_UP, Decimal, DecimalException, InvalidOperation


def nonnegative_decimal(value: str) -> Decimal:
    try:
        number = Decimal(value)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("must be a number") from error
    if not number.is_finite() or number < 0:
        raise argparse.ArgumentTypeError("must be finite and nonnegative")
    return number


def positive_integer(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Example: python tools\\compound_interest.py 15847 7.34 12 8.583333333333333",
    )
    parser.add_argument(
        "principal", type=nonnegative_decimal, help="initial investment amount"
    )
    parser.add_argument(
        "annual_rate",
        type=nonnegative_decimal,
        help="annual interest rate as a percentage (e.g. 7.34 for 7.34%%)",
    )
    parser.add_argument(
        "compounds_per_year",
        type=positive_integer,
        help="number of compounding periods per year (e.g. 12 for monthly)",
    )
    parser.add_argument(
        "total_years",
        type=nonnegative_decimal,
        help="duration in years; fractional years are accepted",
    )
    args = parser.parse_args()

    try:
        final_amount = args.principal * (
            1 + args.annual_rate / 100 / args.compounds_per_year
        ) ** (args.compounds_per_year * args.total_years)
        interest_earned = final_amount - args.principal
        cents = Decimal("0.01")
        amount_text = final_amount.quantize(cents, rounding=ROUND_HALF_UP)
        interest_text = interest_earned.quantize(cents, rounding=ROUND_HALF_UP)
    except DecimalException as error:
        parser.error(f"calculation exceeds supported numeric precision: {error}")

    print(f"Final amount: ${amount_text:,.2f}")
    print(f"Interest earned: ${interest_text:,.2f}")


if __name__ == "__main__":
    main()
