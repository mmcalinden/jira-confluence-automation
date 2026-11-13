# Calculate Compound Interest

- Use [the compound interest tool](../tools/compound_interest.py) when asked to calculate a final balance or interest earned with periodic compounding, a fixed annual rate, and no additional deposits or withdrawals.
- Obtain the principal, annual interest rate, compounding frequency, and duration. Ask for missing or ambiguous inputs; do not assume a rate or frequency. This tool does not support continuous compounding, variable rates, fees, or taxes.
- Run the tool from the repository root using the configured Python interpreter and four positional arguments in this order:

  ```text
  python tools/compound_interest.py PRINCIPAL ANNUAL_RATE COMPOUNDS_PER_YEAR TOTAL_YEARS
  ```

- Pass plain numbers without currency symbols, thousands separators, or percent signs:
  - `PRINCIPAL`: finite, nonnegative starting amount.
  - `ANNUAL_RATE`: finite, nonnegative percentage; pass `7.34` for 7.34%, not `0.0734`.
  - `COMPOUNDS_PER_YEAR`: positive integer; use `1` for annually, `4` for quarterly, or `12` for monthly.
  - `TOTAL_YEARS`: finite, nonnegative duration, including fractional years. Convert years and months using `years + months / 12`; retain sufficient decimal precision rather than rounding to whole years.
- For example, $15,847 at 7.34%, compounded monthly for 8 years and 7 months:

  ```text
  python tools/compound_interest.py 15847 7.34 12 8.583333333333333
  ```

- The tool calculates `A = P * (1 + (annual_rate / 100) / n) ** (n * t)` and interest earned as `A - P`, rounding only the final results to cents with half-up rounding.
- Present the actual successful tool output with clear labels and two decimal places. Briefly state the inputs and compounding frequency so the calculation can be reproduced. For the example:

  ```text
  Final amount: $29,697.95
  Interest earned: $13,850.95
  ```

- The tool formats amounts with `$`; it does not convert currencies. If the user specifies another currency, label the results with that currency rather than implying a conversion.
- If execution fails or input validation reports an error, surface the error and resolve the input or execution issue before reporting results. Never invent results or treat an error as a successful calculation.
