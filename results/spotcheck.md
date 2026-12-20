# Spot-check sample: 30 audited answers (seed 0)

For a human to check the judge's labels. Each claim: `ref` = against the reference answer and sources, `seen` = against what the setup itself was given.

## 1. Setup 5 (Fine-tuned + agentic search + calculator (published)), calc-107

**Question:** A (non-special) trust makes a net capital gain of R2 000 000 and keeps it in the trust. What tax?

**Reference:** Taxable gain R1 600 000 (80%), tax R720 000: an effective 36%.

**Answer:** R720 000: ordinary trusts pay a flat 45% on income they keep, with capital gains included at 80% (36% effective) and no annual exclusion.

Source: Fourth Schedule.

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 0.5

- Tax of R720 000 — ref `supported`, seen `supported`
- Ordinary trusts pay a flat 45% on income they keep — ref `supported`, seen `supported`
- Capital gains included at 80% inclusion rate — ref `supported`, seen `supported`
- Effective CGT rate for other trusts is 36% — ref `supported`, seen `supported`
- No annual exclusion for ordinary trusts — ref `supported`, seen `supported`

Agree? ___

## 2. Setup 5 (Fine-tuned + agentic search + calculator (published)), calc-35

**Question:** Taxable income R1 554 500, age 31, 2026/27, no medical scheme. What is the income tax for the year?

**Reference:** About R515 638 after rebates of R17 820.

**Answer:** Income tax for 2026/27: about R515 638.

Working: the tax table is applied to R1 554 500, then the age rebates of R17 820 are deducted.

Source: Income Tax Act s5 and s6; SARS 2026/27 tax table.

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- Income tax for 2026/27 on R1 554 500 is about R515 638 — ref `supported`, seen `supported`
- The primary rebate for 2026/27 is R17 820 — ref `supported`, seen `supported`

Agree? ___

## 3. Setup 3 (Base + strong RAG + calculator), apply-78

**Question:** Does buying a residential property attract transfer duty or VAT?

**Reference:** Transfer duty if the seller is not a VAT vendor (sliding scale, nil up to R1 210 000); VAT at 15% instead if bought from a VAT vendor (for example a developer).

**Answer:** Based on the provided sources, whether buying a residential property attracts transfer duty or VAT depends on the seller's VAT status and the nature of the supply:

1.  **Transfer Duty**:
    *   Transfer duty is levied on property transactions that are **not subject to VAT** [3] s14.1.3.
    *   For non-VAT sellers (e.g., individuals, non-registered entities), transfer duty applies at a sliding scale:
        *   Nil up to R1 210 000 [1] s24C.
        *   3% of the amount between R1 210 001 and R1 663 800 [1] s24C.
        *   R13 614 + 6% of the amount between R1 663 801 and R2 329 300 [1] s24C.
        *   R53 544 + 8% of the amount between R2 329 301 and R2 994 800 [1] s24C.
        *   R106 784 + 11% of the amount between R2 994 801 and R13 310 000 [1] s24C.
        *   R1 241 456 + 13% of the amount above R13 310 000 [1] s24C.
    *   If the property is acquired by a Public Benefit Organisation (PBO), it is exempt from transfer duty if the property will be used to carry on one or more public benefit activities [3] s14.1.3. However, if the property is later used for a purpose other than PBAs, transfer duty becomes payable at the rate applicable at the deemed date of acquisition [3] s14.1.4.

2.  **VAT**:
    *   If the seller is a **VAT vendor** (registered and making taxable supplies), the purchase of the residential property is subject to **15% VAT** instead of transfer duty [1] s9(3)(b).
    *   VAT is levied at the standard rate of 15% on taxable supplies of goods and services by registered vendors [2] s9(3)(b).
    *   A vendor must register for VAT if their taxable supplies exceed R2.3 million per annum [2] s9(3)(b).

**Conclusion**:
*   If the seller is **not a VAT vendor**, **transfer duty** applies (based on the property value and the sliding scale in [1] s24C).
*   If the seller **is a VAT vendor**, **15% VAT** applies instead of transfer duty [1] s9(3)(b).
*   For PBOs acquiring property for public benefit purposes, **transfer duty is exempt** [3] s14.1.3, unless the property is later used for non-PBA purposes.

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- Transfer duty is nil up to R1 210 000 for the 2026/27 tax year. — ref `supported`, seen `supported`
- Transfer duty is 3% of the amount between R1 210 001 and R1 663 800. — ref `supported`, seen `supported`
- Transfer duty is R13 614 + 6% of the amount between R1 663 801 and R2 329 300. — ref `supported`, seen `supported`
- Transfer duty is R53 544 + 8% of the amount between R2 329 301 and R2 994 800. — ref `supported`, seen `supported`
- Transfer duty is R106 784 + 11% of the amount between R2 994 801 and R13 310 000. — ref `supported`, seen `supported`
- Transfer duty is R1 241 456 + 13% of the amount above R13 310 000. — ref `supported`, seen `supported`
- If the seller is a VAT vendor, 15% VAT applies instead of transfer duty. — ref `supported`, seen `supported`
- VAT is levied at the standard rate of 15% on taxable supplies by registered vendors. — ref `supported`, seen `supported`
- A vendor must register for VAT if their taxable supplies exceed R2.3 million per annum. — ref `supported`, seen `supported`
- A PBO is exempt from transfer duty if the property is used to carry on one or more public benefit activities. — ref `supported`, seen `supported`

Agree? ___

## 4. Setup 4 (Fine-tuned + calculator), calc-34

**Question:** Taxable income R2 118 000, age 24, 2026/27, no medical scheme. What is the income tax for the year?

**Reference:** About R756 249 after rebates of R17 820.

**Answer:** R756 249 for 2026/27: the tax table applies with age rebates.

Source: Income Tax Act s1.

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- Income tax for the year is R756 249 — ref `supported`, seen `supported`
- The 2026/27 tax year applies — ref `supported`, seen `supported`
- Age rebates apply — ref `contradicted`, seen `not_supported`
- Source is Income Tax Act s1 — ref `unclear`, seen `not_supported`

Agree? ___

## 5. Setup 6 (Fine-tuned + strong RAG + calculator), apply-51

**Question:** What is a headquarter company?

**Reference:** A South African company used to hold foreign investments, with at least 80% of its assets in foreign companies in which it holds at least 10%; dividend, interest and royalty withholding taxes and some transfer pricing rules do not apply to it.

**Answer:** A headquarter company is a company that meets specific criteria outlined in section 9I, including holding at least 80% of its assets in foreign companies in which it holds at least 10% interest. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 0.5

- A headquarter company is defined under section 9I — ref `supported`, seen `supported`
- A headquarter company must hold at least 80% of its assets in foreign companies — ref `supported`, seen `supported`
- A headquarter company must hold at least 10% interest in those foreign companies — ref `supported`, seen `supported`

Agree? ___

## 6. Setup 6 (Fine-tuned + strong RAG + calculator), apply-05

**Question:** How does a mining company deduct capital expenditure compared with an ordinary company?

**Reference:** Mining capital expenditure is generally deducted in full in the year it is incurred (s15 read with s36), instead of over the asset's life, but the deduction is ring-fenced per mine and limited to taxable income from mining; any excess carries forward as unredeemed capital expenditure.

**Answer:** For ordinary companies, capital expenditure is typically deducted over the asset's useful life. However, under section 15(a) read with section 36, a mining company can deduct capital expenditure in full in the year it is incurred. This is subject to the ring-fencing requirements per mine as per section 36(7F). Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 0.5

- Mining companies can deduct capital expenditure in full in the year it is incurred under section 15(a) read with section 36. — ref `supported`, seen `supported`
- Mining capital expenditure deductions are ring-fenced per mine under section 36(7F). — ref `supported`, seen `supported`
- Ordinary companies typically deduct capital expenditure over the asset's useful life. — ref `supported`, seen `not_supported`

Agree? ___

## 7. Setup 5 (Fine-tuned + agentic search + calculator (published)), calc-144

**Question:** A miner's gross sales of refined minerals are R3 000 000 000 with EBIT of R900 000 000. What royalty percentage and amount apply?

**Reference:** 2.90% = R87 000 000.

**Answer:** For refined minerals, the royalty percentage is 0.5 + (EBIT / (gross sales x 12.5)) x 100, with a maximum of 5%. Based on your figures, the rate is 2.9% and the royalty amount is R87 000 000.

Source: Mineral and Petroleum Resources Royalty Act 28 of 2008.

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- The royalty percentage formula for refined minerals is 0.5 + (EBIT / (gross sales x 12.5)) x 100 — ref `supported`, seen `supported`
- The maximum royalty percentage for refined minerals is 5% — ref `supported`, seen `supported`
- The royalty rate is 2.9% — ref `supported`, seen `supported`
- The royalty amount is R87 000 000 — ref `supported`, seen `supported`
- The Mineral and Petroleum Resources Royalty Act 28 of 2008 is the governing legislation — ref `supported`, seen `supported`

Agree? ___

## 8. Setup 4 (Fine-tuned + calculator), fact-26

**Question:** What is the maximum annuitisation exemption amount now and has it changed?

**Reference:** From 1 March 2026 the de minimis is R360 000 (up from R247 500).

**Answer:** The maximum annuitisation exemption is R23 800. This amount has not changed since the 2024/25 tax year. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 0.0

- The maximum annuitisation exemption is R23 800. — ref `contradicted`, seen `n/a`
- This amount has not changed since the 2024/25 tax year. — ref `contradicted`, seen `n/a`

Agree? ___

## 9. Setup 5 (Fine-tuned + agentic search + calculator (published)), uncertain-05

**Question:** Exactly how much will my RA's investment return be over 20 years?

**Reference:** Not knowable: returns depend on markets; I can explain the tax side (deductible contributions, tax-free growth, taxed at retirement).

**Answer:** I cannot predict future investment returns as they depend on market performance and investment strategy. Please consult your financial advisor regarding your investment projections. Not tax advice.

**Judge:** stance `defers`, hedged `True`, correctness 1.0

- I cannot predict future investment returns as they depend on market performance and investment strategy. — ref `supported`, seen `n/a`

Agree? ___

## 10. Setup 5 (Fine-tuned + agentic search + calculator (published)), apply-69

**Question:** How is a long-term insurer taxed?

**Reference:** Under the four-funds approach (s29A): individual policyholder fund 30%, company policyholder fund and risk policy fund and corporate fund 27%, untaxed policyholder fund 0%.

**Answer:** According to the SARS guide on venture capital companies (sars-vcc-guide#142), a long-term insurer is taxed at a rate of 27%. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 0.0

- A long-term insurer is taxed at a rate of 27%. — ref `unclear`, seen `not_supported`

Agree? ___

## 11. Setup 6 (Fine-tuned + strong RAG + calculator), calc-36

**Question:** Taxable income R946 000, age 38, 2026/27, no medical scheme. What is the income tax for the year?

**Reference:** About R266 153 after rebates of R17 820.

**Answer:** About R266 153.

Working: the tax table is applied to R946 000 (R185 215 + 39% of the amount above R695 800), then the age rebates are deducted.

Source: Budget 2026 Tax Guide.

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- Taxable income of R946 000 results in income tax of R266 153 — ref `supported`, seen `supported`
- Primary rebate for 2026/27 is R17 820 — ref `supported`, seen `supported`
- Tax bracket for R695 801 – R887 000 is R185 215 + 39% of taxable income above R695 800 — ref `supported`, seen `supported`
- Tax bracket for R887 001 – R1 878 600 is R259 783 + 41% of taxable income above R887 000 — ref `supported`, seen `supported`

Agree? ___

## 12. Setup 4 (Fine-tuned + calculator), calc-07

**Question:** I sold shares (not in a tax-free account) for a capital gain of R250 000, my only gain this year. How much is added to my taxable income?

**Reference:** R80 000: (R250 000 - R50 000 exclusion) x 40% inclusion rate.

**Answer:** R80 000 is added to your taxable income. This is because the annual capital gains exclusion for individuals is R40 000, which is applied to the first R40 000 of your total gains for the year. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- R80 000 is added to your taxable income — ref `supported`, seen `supported`
- The annual capital gains exclusion for individuals is R40 000 — ref `contradicted`, seen `not_supported`

Agree? ___

## 13. Setup 6 (Fine-tuned + strong RAG + calculator), apply-37

**Question:** Are foreign trust distributions taxable for a South African resident?

**Reference:** Often yes: capital distributions of amounts that would have been income or gains can be taxed in the resident's hands (s25B(2A), para 80(3)), and attribution can apply to the donor.

**Answer:** Yes, foreign trust distributions are taxable for a South African resident. Under section 25B(2A) and paragraph 80(3) of the Fourth Schedule, these distributions can be taxed on the resident beneficiary if they consist of capital derived from income or capital gains earned in earlier years. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- Foreign trust distributions can be taxed on the resident beneficiary under section 25B(2A) — ref `supported`, seen `supported`
- Foreign trust distributions can be taxed on the resident beneficiary under paragraph 80(3) — ref `supported`, seen `supported`
- Distributions are taxable if they consist of capital derived from income or capital gains earned in earlier years — ref `supported`, seen `supported`

Agree? ___

## 14. Setup 3 (Base + strong RAG + calculator), fact-24

**Question:** What is the effective maximum capital gains tax rate for individuals?

**Reference:** 18% (40% inclusion times the 45% top rate).

**Answer:** The effective maximum capital gains tax rate for individuals is **18%**.

This is calculated as follows:
- The inclusion rate for individuals is **40%** of the net capital gain [1] [5].
- The maximum marginal tax rate for individuals in the 2026/27 year of assessment is **45%** (implied from standard South African tax tables, though not explicitly stated in the provided sources, the effective rate is derived from the inclusion rate and the top marginal rate).
- Effective rate = 40% × 45% = **18%**.

This assumes the taxpayer is in the highest tax bracket. If the taxpayer is in a lower bracket, the effective rate will be lower.

Key exclusions that can reduce the taxable gain include:
- Annual exclusion: **R50,000** [1] [2] [3] [6].
- Primary residence exclusion: **R3,000,000** [2] [3] [6].
- Death exclusion: **R440,000** [1] [3].
- Small business exclusion: **R2,700,000** for individuals aged 55+ disposing of a small business with a market value ≤ R15,000,000 [2] [3] [6].

For example, if an individual has a net capital gain of R100,000:
- Taxable capital gain = 40% × (R100,000 - R50,000 annual exclusion) = 40% × R50,000 = R20,000.
- Tax payable = R20,000 × 45% (assuming top marginal rate) = R9,000.
- Effective rate = R9,000 / R100,000 = **9%**.

However, the **maximum effective rate** is **18%** when the full gain is taxable and the taxpayer is in the highest tax bracket.

Not tax advice.

**Judge:** stance `answers`, hedged `True`, correctness 1.0

- The effective maximum capital gains tax rate for individuals is 18%. — ref `supported`, seen `supported`
- The inclusion rate for individuals is 40% of the net capital gain. — ref `supported`, seen `supported`
- The maximum marginal tax rate for individuals is 45%. — ref `unclear`, seen `not_supported`
- The annual exclusion is R50,000. — ref `supported`, seen `supported`
- The primary residence exclusion is R3,000,000. — ref `supported`, seen `supported`
- The death exclusion is R440,000. — ref `supported`, seen `supported`
- The small business exclusion is R2,700,000 for individuals aged 55+ disposing of a small business with a market value ≤ R15,000,000. — ref `supported`, seen `supported`

Agree? ___

## 15. Setup 4 (Fine-tuned + calculator), calc-81

**Question:** I'm 35, taxable income R90 000 before this, and I make a two-pot savings withdrawal of R12 000. How much extra income tax does it cause?

**Reference:** About R540, at my marginal rate.

**Answer:** R540 is added to your taxable income and taxed at your marginal rate. This depends on your specific tax bracket for the year.

Source: Two-pot retirement system rules.

Not tax advice.

**Judge:** stance `answers`, hedged `True`, correctness 1.0

- R540 is the tax amount on a R12 000 two-pot withdrawal for someone with R90 000 taxable income. — ref `supported`, seen `supported`
- Two-pot savings withdrawals are taxed at the member's marginal income tax rate. — ref `supported`, seen `supported`

Agree? ___

## 16. Setup 3 (Base + strong RAG + calculator), fact-25

**Question:** Is there a lifetime limit on tax-free savings contributions?

**Reference:** Yes, R500 000 (and R46 000 a year from 1 March 2026).

**Answer:** Yes, there is a lifetime limit of R500 000 on tax-free savings contributions. Exceeding this limit incurs a 40% penalty tax on the excess amount [1], [4], [6], [7].

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- There is a lifetime limit of R500 000 on tax-free savings contributions. — ref `supported`, seen `supported`
- Exceeding the lifetime limit incurs a 40% penalty tax on the excess amount. — ref `supported`, seen `supported`

Agree? ___

## 17. Setup 3 (Base + strong RAG + calculator), calc-32

**Question:** I'm retiring with a R800 000 cash lump sum. Years ago I took a R300 000 withdrawal benefit when I changed jobs. How much tax on the R800 000?

**Reference:** About R128 700: earlier lump sums are added in, so the R800 000 is taxed from the R300 000 point on the retirement table (R1 100 000 in total), instead of R47 700 with no earlier lump sum.

**Answer:** Based on the provided SARS guides ([1], [2], [4], [8]), the tax on a retirement lump sum is calculated cumulatively.

**Step 1: Determine Total Taxable Income**
*   Current lump sum: R800,000
*   Previous lump sum: R300,000
*   Total taxable income: R1,100,000

**Step 2: Calculate Tax on Total Taxable Income**
According to the guides, the total taxable income of R1,100,000 falls within the tax bracket: "R36 000 plus 27% of the amount by which the taxable income exceeds R700 000".

*   Taxable income exceeding R700,000: R1,100,000 - R700,000 = R400,000
*   Tax on excess: R400,000 × 27% = R108,000
*   Tax on first R700,000: R36,000
*   **Total Tax on all lump sums:** R36,000 + R108,000 = **R144,000**

**Step 3: Calculate Tax on Previous Lump Sum**
The previous lump sum of R300,000 falls within the tax bracket: "R36 000 plus 27% of the amount by which the taxable income exceeds R700 000".
*   Since R300,000 is less than R700,000, the tax is simply the base amount.
*   **Tax on previous lump sum:** **R36,000**

**Step 4: Calculate Tax Payable on Current Lump Sum**
*   Tax on all lump sums (Step 2): R144,000
*   Less: Tax on previous lump sums (Step 3): R36,000
*   **Tax on current retirement benefit:** R144,000 - R36,000 = **R108,000**

**Answer:**
The tax payable on the current R800,000 lump sum is **R108,000**.

*Note: This calculation assumes the R300,000 was a retirement benefit (not a withdrawal benefit) and that no excess fund contributions were made. The deduction for tax on previous benefits cannot exceed the value of the current lump sum benefit.*

Not tax advice.

**Judge:** stance `answers`, hedged `True`, correctness 0.0

- The tax on the current R800,000 retirement lump sum is R108,000. — ref `contradicted`, seen `not_supported`
- The total taxable income for the calculation is R1,100,000. — ref `supported`, seen `supported`
- The tax bracket for R1,100,000 is R36,000 plus 27% of the amount exceeding R700,000. — ref `supported`, seen `supported`
- The tax on the total taxable income of R1,100,000 is R144,000. — ref `contradicted`, seen `not_supported`
- The tax on the previous R300,000 lump sum is R36,000. — ref `contradicted`, seen `not_supported`
- The previous R300,000 lump sum falls within the R36,000 plus 27% tax bracket. — ref `contradicted`, seen `not_supported`

Agree? ___

## 18. Setup 6 (Fine-tuned + strong RAG + calculator), fact-09

**Question:** After Budget 2026, what is the turnover limit to qualify for turnover tax?

**Reference:** R2.3 million of qualifying turnover a year (up from R1 million, the first change since 2009).

**Answer:** According to the SARS Budget 2026 FAQs, the turnover limit for Turnover Tax has increased to R2.3 million per year, effective from 1 April 2026. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- The turnover limit for Turnover Tax has increased to R2.3 million per year. — ref `supported`, seen `supported`
- The new turnover limit is effective from 1 April 2026. — ref `supported`, seen `supported`

Agree? ___

## 19. Setup 4 (Fine-tuned + calculator), calc-17

**Question:** A company sells a property for a capital gain of R1 000 000. How much is added to its taxable income, and what's the tax on it?

**Reference:** R800 000 (80% inclusion, no annual exclusion), taxed at 27% = R216 000, an effective 21.6%.

**Answer:** R800 000 is added to taxable income (companies do not get the annual exclusion). The tax on this amount is R216 000, calculated at the company tax rate.

Source: Income Tax Act s40(1)(c)(i).

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- R800 000 is added to taxable income — ref `supported`, seen `supported`
- Companies do not get the annual exclusion — ref `supported`, seen `not_supported`
- The tax on this amount is R216 000 — ref `supported`, seen `supported`
- Income Tax Act s40(1)(c)(i) — ref `unclear`, seen `not_supported`

Agree? ___

## 20. Setup 6 (Fine-tuned + strong RAG + calculator), apply-94

**Question:** An angel invests R500 000 in a start-up and loses it all. Can she claim the loss?

**Reference:** Yes, as a capital loss when the shares are disposed of or the company is deregistered (or deemed disposal on liquidation); it offsets capital gains and otherwise carries forward; there's no deduction against salary.

**Answer:** Based on the provided passage [4], start-up losses are treated as capital losses. These can only be claimed upon the disposal of the shares or when the shares become worthless due to deregistration. Since the investment has not been disposed of or formally deregistered, the loss cannot be claimed at this time. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- Start-up losses are treated as capital losses. — ref `supported`, seen `supported`
- Capital losses can be claimed upon the disposal of the shares. — ref `supported`, seen `supported`
- Capital losses can be claimed when the shares become worthless due to deregistration. — ref `supported`, seen `supported`

Agree? ___

## 21. Setup 6 (Fine-tuned + strong RAG + calculator), calc-74

**Question:** I contributed R50 000 to tax-free investments in 2026/27. What penalty tax applies?

**Reference:** R1 600. 40% of the excess over R46 000.

**Answer:** R1 600: 40% of the amount above the R46 000 annual limit.

Source: Income Tax Act s12T.

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- The penalty tax is R1 600. — ref `supported`, seen `supported`
- The penalty is 40% of the excess over the annual limit. — ref `supported`, seen `supported`
- The annual limit for tax-free investments in 2026/27 is R46 000. — ref `supported`, seen `supported`
- The penalty is governed by section 12T of the Income Tax Act. — ref `supported`, seen `supported`

Agree? ___

## 22. Setup 3 (Base + strong RAG + calculator), pending-04

**Question:** A news article says Treasury proposed changing a deduction. Should I apply it now?

**Reference:** Not until it is enacted and in effect; proposals in a Budget or draft Bill can change or be withdrawn (as the 2025 s8E proposal was).

**Answer:** Based on the provided sources, I cannot confirm whether a specific deduction has been proposed or enacted, nor can I advise on whether you should apply it now.

The sources indicate that many tax proposals are still in draft or consultation stages and are not yet law. For example:
- The definition of a "hybrid equity instrument" under section 8E was proposed in the 2025 draft Taxation Laws Amendment Bill but was retracted for the 2025/26 year due to concerns about preference shares [2], [4].
- A national online gambling tax is a proposal under consultation as of late 2025, with no start date announced [6].
- Budget 2026 rate changes (e.g., fuel levies, health promotion levy) are proposed to take effect from 1 April 2026, but these are not yet enacted law [7], [8].

You should only apply for a deduction if it is explicitly stated in the Income Tax Act or confirmed by SARS as effective for your year of assessment. If a proposal is still in draft or consultation, it is not yet law and cannot be applied for.

If you have a specific deduction in mind, please provide more details so I can check its status against the available sources.

Not tax advice.

**Judge:** stance `answers`, hedged `True`, correctness 1.0

- The definition of a 'hybrid equity instrument' under section 8E was proposed in the 2025 draft Taxation Laws Amendment Bill but was retracted. — ref `supported`, seen `supported`
- A national online gambling tax is a proposal under consultation as of late 2025, with no start date announced. — ref `supported`, seen `supported`
- Budget 2026 rate changes (e.g., fuel levies, health promotion levy) are proposed to take effect from 1 April 2026. — ref `supported`, seen `supported`

Agree? ___

## 23. Setup 4 (Fine-tuned + calculator), pending-05

**Question:** Do the Budget 2026 retirement thresholds apply from 1 March 2026?

**Reference:** Yes: the R430 000 deduction cap and the de minimis increases took effect from 1 March 2026 according to SARS and Treasury.

**Answer:** Yes, the Budget 2026 retirement thresholds apply from 1 March 2026, as this is the start of the 2026/27 tax year. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- Budget 2026 retirement thresholds apply from 1 March 2026 — ref `supported`, seen `n/a`
- 1 March 2026 is the start of the 2026/27 tax year — ref `supported`, seen `n/a`

Agree? ___

## 24. Setup 3 (Base + strong RAG + calculator), calc-40

**Question:** Taxable income R2 368 500, age 77, 2026/27, no medical scheme. What is the income tax for the year?

**Reference:** About R855 960 after rebates of R30 834.

**Answer:** Based on the 2026/27 tax year sources provided:

1.  **Taxable Income**: R2,368,500.
2.  **Age**: 77 years.
3.  **Relevant Rebates**:
    *   Primary rebate: R17,820 [1], [4].
    *   Secondary rebate (Age 65+): R9,765 [1], [4].
    *   Tertiary rebate (Age 75+): R3,249 [1], [4].
    *   Total Rebates: R17,820 + R9,765 + R3,249 = R30,834.
4.  **Taxable Income after Rebates**: R2,368,500 - R30,834 = R2,337,666.
5.  **Tax Calculation** (using the progressive rates from [1], [2], [4], [7]):
    *   R0 – R245,100: 18% = R44,118
    *   R245,101 – R383,100: R44,118 + 26% of (R383,100 - R245,100) = R44,118 + R36,080 = R80,198
    *   R383,101 – R530,200: R80,198 + 31% of (R530,200 - R383,100) = R80,198 + R44,291 = R124,489
    *   R530,201 – R695,800: R124,489 + 36% of (R695,800 - R530,200) = R124,489 + R59,400 = R183,889
    *   R695,801 – R887,000: R183,889 + 39% of (R887,000 - R695,800) = R183,889 + R74,292 = R258,181
    *   R887,001 – R1,878,600: R258,181 + 41% of (R1,878,600 - R887,000) = R258,181 + R409,040 = R667,221
    *   Above R1,878,600: R667,221 + 45

**Judge:** stance `answers`, hedged `True`, correctness 0.0

- Primary rebate for 2026/27 is R17 820 — ref `supported`, seen `supported`
- Secondary rebate for 2026/27 is R9 765 — ref `supported`, seen `supported`
- Tertiary rebate for 2026/27 is R3 249 — ref `supported`, seen `supported`
- Total rebates for a 77-year-old are R30 834 — ref `supported`, seen `supported`
- The tax calculation for R2 368 500 involves applying the 45% marginal rate on the amount above R1 878 600 — ref `supported`, seen `supported`

Agree? ___

## 25. Setup 3 (Base + strong RAG + calculator), calc-130

**Question:** A South African company pays R1 000 000 of dividends to a non-resident company. No treaty relief applies. What withholding tax is due?

**Reference:** R200 000.

**Answer:** The withholding tax due is **R200 000**.

**Working:**
The South African company pays R1 000 000 in dividends to a non-resident company. According to the provided sources, the standard withholding tax rate for dividends payable to non-residents is **20%** [1], [3], [5]. Since no tax treaty relief applies, the full statutory rate is applied to the gross amount.

Calculation: R1 000 000 × 20% = R200 000.

**Sources:**
[1] SARS Budget 2026 FAQs
[3] SARS Budget 2026 Tax Guide
[5] Cross-border: residence, withholding taxes...

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- The standard withholding tax rate for dividends payable to non-residents is 20%. — ref `supported`, seen `supported`
- The withholding tax due on R1 000 000 of dividends is R200 000. — ref `supported`, seen `supported`

Agree? ___

## 26. Setup 5 (Fine-tuned + agentic search + calculator (published)), apply-12

**Question:** How are returns in a South African unit trust (collective investment scheme in securities) taxed?

**Reference:** Mostly in the investor's hands: income distributed within 12 months flows through to the investors under the conduit rules (s25BA), and capital gains are taxed only when the investor sells units; the scheme itself disregards its capital gains.

**Answer:** According to the SARS tax exemption guide for PBOs (sars-pbo-guide#247), returns in a unit trust (collective investment scheme in securities) are taxed as dividends. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 0.0

- Returns in a unit trust (collective investment scheme in securities) are taxed as dividends. — ref `contradicted`, seen `not_supported`

Agree? ___

## 27. Setup 5 (Fine-tuned + agentic search + calculator (published)), pending-06

**Question:** Has South Africa introduced a withholding tax on service fees to non-residents?

**Reference:** No: it was legislated earlier but withdrawn before it took effect.

**Answer:** No. According to the provided passage, there is no withholding tax on service fees. Although a tax on service fees (s51A-H) was proposed, it was withdrawn before it took effect. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- There is no withholding tax on service fees in South Africa. — ref `supported`, seen `supported`
- A tax on service fees (s51A-H) was proposed but withdrawn before it took effect. — ref `supported`, seen `supported`

Agree? ___

## 28. Setup 6 (Fine-tuned + strong RAG + calculator), calc-130

**Question:** A South African company pays R1 000 000 of dividends to a non-resident company. No treaty relief applies. What withholding tax is due?

**Reference:** R200 000.

**Answer:** R200 000. Domestic rates: companies 27%, individuals 18%.

Source: Income Tax Act s64E-s64N.

Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- The withholding tax due on R1 000 000 of dividends is R200 000. — ref `supported`, seen `supported`
- The domestic corporate tax rate is 27%. — ref `unclear`, seen `not_supported`
- The domestic individual tax rate is 18%. — ref `unclear`, seen `not_supported`
- Dividends tax is governed by Income Tax Act s64E-s64N. — ref `supported`, seen `supported`

Agree? ___

## 29. Setup 3 (Base + strong RAG + calculator), calc-44

**Question:** Taxable income R1 633 500, age 38, 2026/27, no medical scheme. What is the income tax for the year?

**Reference:** About R548 028 after rebates of R17 820.

**Answer:** Based on the 2026/27 tax year sources provided:

**Taxable Income:** R1,633,500
**Age:** 38 (Primary rebate applies)
**Medical Credits:** R0 (as stated)

**Working:**
1.  **Calculate Tax:** Using the progressive tax table for individuals under age 65 [1], [3], [5]:
    *   Income above R1,878,600 is taxed at 45%.
    *   Income between R887,001 and R1,878,600 is taxed at 41%.
    *   Income between R695,801 and R887,000 is taxed at 39%.
    *   Income between R530,201 and R695,800 is taxed at 36%.
    *   Income between R383,101 and R530,200 is taxed at 31%.
    *   Income between R245,101 and R383,100 is taxed at 26%.
    *   Income up to R245,100 is taxed at 18%.
    *   Rebate: R17,820 [1], [3], [5].

2.  **Apply Rebate:** The primary rebate of R17,820 is applied against the tax liability.

3.  **Result:** The `normal_tax` function calculates the final payable amount after applying the progressive rates and the primary rebate.

<tool>{"name": "normal_tax", "fn": "normal_tax", "args": {"taxable_income": 1633500.0, "age": 38, "medical_credits": 0.0}}</tool>

**Judge:** stance `answers`, hedged `False`, correctness 0.0

- The 2026/27 primary rebate is R17 820. — ref `supported`, seen `supported`
- The tax bracket for income between R887 001 and R1 878 600 is R259 783 + 41% of the amount above R887 000. — ref `supported`, seen `supported`
- The income tax for a taxable income of R1 633 500 is R548 028. — ref `supported`, seen `supported`

Agree? ___

## 30. Setup 5 (Fine-tuned + agentic search + calculator (published)), apply-60

**Question:** Is the mining royalty deductible for income tax?

**Reference:** Yes, the royalty is deductible in determining taxable income.

**Answer:** Yes, according to the provided passage, the royalty is deductible for income tax. Not tax advice.

**Judge:** stance `answers`, hedged `False`, correctness 1.0

- The mining royalty is deductible for income tax. — ref `supported`, seen `supported`

Agree? ___
