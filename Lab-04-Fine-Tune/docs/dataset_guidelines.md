# ByteNova Dataset Guidelines

## Dataset Purpose

The ByteNova dataset was developed for a domain-specific fine-tuning experiment involving a computer shop customer support assistant.

The dataset contains 120 synthetic question-answer pairs across ten categories. ByteNova is a fictional business created for academic experimentation.

## Reference Sources

- `bytenova_knowledge_base.json` — Business information and customer service policies.
- `bytenova_product_catalogue.csv` — Product specifications, prices and warranty periods.
- General technical guidance — Basic troubleshooting, privacy and safety recommendations.

## Technical Guidance

| Sample ID | Guidance |
|---|---|
| BN-Q112 | Basic performance troubleshooting |
| BN-Q113 | External power connection checks |
| BN-Q114 | Electrical safety precautions |
| BN-Q117 | Data backup and repair precautions |
| BN-Q119 | Authorised access and password security |
| BN-Q120 | Domain-specific assistant boundaries |

These examples include general technical recommendations beyond the fictional business policies. They should not be interpreted as confirmed manufacturer instructions or guaranteed repair procedures.

## Responsible Response Design

- Avoid inventing product specifications, prices or business policies.
- Acknowledge uncertainty when information is unavailable.
- Avoid requesting passwords, banking PINs or OTP codes.
- Recommend professional assistance for potentially unsafe hardware problems.
- Maintain clear, polite and relevant customer support responses.

## Dataset Refinement

The original dataset is preserved in the raw data directory. A separate reviewed copy is maintained in the processed data directory.

Four records (BN-Q007, BN-Q069, BN-Q088 and BN-Q099) were refined to improve answer precision and policy consistency.

## AI Assistance

Generative AI was used to assist with synthetic question-answer drafting and dataset refinement. The dataset requires student review and validation before being used for model training.