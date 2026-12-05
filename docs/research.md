# AegisTrust AI — Security Research

## Research Question

How effectively can machine learning-based threat inspection and deterministic authorization protect AI-enabled enterprise workflows while preserving legitimate business operations?

## Hypothesis

Independent authorization will prevent unauthorized resource access more reliably than text classification alone. Combining authorization and ML inspection may provide additional protection against suspicious instructions.

## Methodology

Compare four configurations: no defense, ML-only, policy-only and combined defenses using identical synthetic scenarios. Separately compare logistic regression and DistilBERT on held-out labeled data.

## Results

Insert actual measured classification metrics, disallowed-request acceptance rates, legitimate completion rates and execution latency.

## Business Implications

Evaluate whether improved security justifies the computational costs, false positives and human review requirements.

## Limitations

Synthetic scenarios, limited resources, local authentication, possible dataset overlap and no production deployment. External adversarial benchmarks remain future work.

## Conclusion

Explain which defense configuration performed best, what its limitations were and what you would recommend for enterprise deployment.