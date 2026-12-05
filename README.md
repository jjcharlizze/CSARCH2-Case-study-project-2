# Machine 3: Binary 64-bit Floating-Point Machine

## Members
- [Member 1]
- [Member 2]
- [Member 3]
- [Member 4]
- [Member 5]

## Links
- **Live Website:** [Deployment URL — also set in the GitHub repository "About" / "Website" section]
- **Video Walkthrough (5–8 mins):** [YouTube URL]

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

(same layout)

</details>

<details>
<summary><b>Feature 3: GRS Arithmetic</b></summary>

(same layout)

</details>