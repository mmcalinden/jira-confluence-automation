"""Calculate monthly compound interest, rounding only the final results."""

from decimal import ROUND_HALF_UP, Decimal


def main() -> None:
    principal = Decimal("15847")
    annual_rate = Decimal("0.0734")
    years = 8
    months = 7
    total_months = years * 12 + months

    final_amount = principal * (1 + annual_rate / 12) ** total_months
    total_interest = final_amount - principal
    cents = Decimal("0.01")

    print(f"Principal: ${principal:,.2f}")
    print(f"Annual rate: {annual_rate:.2%} (compounded monthly)")
    print(f"Duration: {years} years and {months} months ({total_months} months)")
    print(
        f"Final amount: "
        f"${final_amount.quantize(cents, rounding=ROUND_HALF_UP):,.2f}"
    )
    print(
        f"Total interest: "
        f"${total_interest.quantize(cents, rounding=ROUND_HALF_UP):,.2f}"
    )


if __name__ == "__main__":
    main()
