# Machine 3: Binary 64-bit Floating-Point Machine

## Members
- Besa, April Denise
- Caindoy, Thistle Zhi
- Esparas, Jayhan Charlizze
- Neyra, Kristina Roma
- Pangan, Aaliyah Maxine Rochelle

## Video Walkthrough (5–8 mins)
[YouTube URL]

## Screenshots (Test Cases)

<details>
<summary><b>Feature 1: Decimal to Binary64</b></summary>

#### Normal Cases
| Input           | Result                                                  |
| --------------- | ------------------------------------------------------- |
| `-12.375`       | <img src="screenshots/conv_neg_12_375.png" width="350"> |
| `0.1` (rounded) | <img src="screenshots/conv_0_1.png" width="350">        |

#### Special & Edge Cases
| Input                    | Result                                                |
| ------------------------ | ----------------------------------------------------- |
| `0` (+0)                 | <img src="screenshots/conv_zero.png" width="350">     |
| `-0` (-0)                | <img src="screenshots/conv_neg_zero.png" width="350"> |
| `1e-310` (denormalized)  | <img src="screenshots/conv_denorm.png" width="350">   |
| `inf` (+∞)               | <img src="screenshots/conv_inf.png" width="350">      |
| `-inf` (-∞)              | <img src="screenshots/conv_neg_inf.png" width="350">  |
| `1e309` (overflow to +∞) | <img src="screenshots/conv_overflow.png" width="350"> |
| `nan`                    | <img src="screenshots/conv_nan.png" width="350">      |

</details>

<details>
<summary><b>Feature 2: Rounding Methods</b></summary>

#### Normal Cases
| Format  | Input          | Target Sig. Digits / Bits | Result                                                    |
| ------- | -------------- | ------------------------- | --------------------------------------------------------- |
| Decimal | `3.14159`      | `4`                       | <img src="screenshots/round_dec_pos.png" width="350">     |
| Decimal | `-0.7783`      | `2`                       | <img src="screenshots/round_dec_neg.png" width="350">     |
| Binary  | `0.100101110`  | `7`                       | <img src="screenshots/round_bin_pos.png" width="350">     |
| Decimal | `1234`         | `2`                       | <img src="screenshots/round_dec_int.png" width="350">     |

#### Special & Edge Cases
| Case                              | Format  | Input         | Target Sig. Digits / Bits | Result                                                        |
| --------------------------------- | ------- | ------------- | ------------------------- | ------------------------------------------------------------- |
| Halfway tie (odd kept digit)      | Decimal | `1.55`        | `2`                       | <img src="screenshots/round_tie_odd.png" width="350">         |
| Halfway tie (even kept digit)     | Decimal | `1.45`        | `2`                       | <img src="screenshots/round_tie_even.png" width="350">        |
| Negative halfway tie              | Decimal | `-1.55`       | `2`                       | <img src="screenshots/round_tie_neg.png" width="350">         |
| Binary halfway tie                | Binary  | `0.100101010` | `7`                       | <img src="screenshots/round_bin_tie.png" width="350">         |
| Trailing-zero padding             | Decimal | `1.5`         | `3`                       | <img src="screenshots/round_pad_zeros.png" width="350">       |
| Zero                              | Decimal | `0.00`        | `2`                       | <img src="screenshots/round_zero.png" width="350">            |

</details>

<details>
<summary><b>Feature 3: GRS Arithmetic</b></summary>

#### Normal Cases
| Format  | Operation                        | Operands                                | Result                                                    |
| ------- | -------------------------------- | --------------------------------------- | --------------------------------------------------------- |
| Decimal | Addition                         | `1.5` + `2.25`                          | <img src="screenshots/arith_dec_add.png" width="350">     |
| Decimal | Addition (effective subtraction) | `1.0` + `-0.875`                        | <img src="screenshots/arith_dec_sub.png" width="350">     |
| Decimal | Addition (GRS rounding)          | `1.0` + `1.1102230246251568e-16`        | <img src="screenshots/arith_dec_add_grs.png" width="350"> |
| Hex     | Addition                         | `3FF8000000000000` + `4002000000000000` | <img src="screenshots/arith_hex_add.png" width="350">     |
| Decimal | Multiplication                   | `1.5` × `-2.25`                         | <img src="screenshots/arith_dec_mul.png" width="350">     |
| Hex     | Multiplication                   | `4028000000000000` × `3FE0000000000000` | <img src="screenshots/arith_hex_mul.png" width="350">     |

#### Special & Edge Cases
| Case                      | Operands            | Result                                                     |
| ------------------------- | ------------------- | ---------------------------------------------------------- |
| Exact cancellation (`+0`) | `1.5` + `-1.5`      | <img src="screenshots/arith_cancel_zero.png" width="350">  |
| Signed zero (`-0`)        | `-0` + `-0`         | <img src="screenshots/arith_neg_zero.png" width="350">     |
| Denormalized result       | `1e-308` × `1e-10`  | <img src="screenshots/arith_denorm.png" width="350">       |
| Underflow to zero         | `1e-200` × `1e-200` | <img src="screenshots/arith_underflow.png" width="350">    |
| Overflow to `+∞`          | `1e308` + `1e308`   | <img src="screenshots/arith_overflow_pos.png" width="350"> |
| Overflow to `-∞`          | `-1e200` × `1e200`  | <img src="screenshots/arith_overflow_neg.png" width="350"> |
| Infinity                  | `inf` + `5`         | <img src="screenshots/arith_inf.png" width="350">          |
| Invalid (`∞ - ∞` → `NaN`) | `inf` + `-inf`      | <img src="screenshots/arith_inf_nan.png" width="350">      |
| Invalid (`0 × ∞` → `NaN`) | `0` × `inf`         | <img src="screenshots/arith_zero_inf_nan.png" width="350"> |
| NaN propagation           | `nan` + `1`         | <img src="screenshots/arith_nan.png" width="350">          |

</details>