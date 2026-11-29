# ByteNova | Computer Shop Customer Support Assistant

**Lab 04 — Fine-Tuning an LLM Using LoRA and QLoRA**

PUSL3205 – Large Language Models and Generative AI  
BSc (Hons) Data Science

---

## Project Overview

ByteNova is an experimental customer support assistant for a fictional computer shop. I selected this domain to investigate how parameter-efficient fine-tuning can help a small language model learn domain-specific information and appropriate customer support behaviour.

The assistant focuses on product information, pricing, delivery, payments, warranties and technical support.

| Project Information | Details |
|---|---|
| Base Model | Qwen2.5-0.5B-Instruct |
| Fine-Tuning Method | QLoRA |
| Quantisation | 4-bit NF4 |
| Dataset | 120 question-answer pairs |
| Application Domain | Computer Shop Customer Support |
| Hardware | NVIDIA RTX 4060 Laptop GPU |
| Environment | Local GPU – Windows |

## Quick Navigation

- [Main Notebook](notebooks/Lab04_ByteNova_Fine_Tuning.ipynb)
- [Reviewed Dataset](data/processed/bytenova_qa_dataset_reviewed.csv)
- [Final Evaluation Results](results/evaluation/reviewed/final_model_metrics.csv)
- [Fresh Evaluation Results](results/fresh_evaluation/fresh_model_metrics.csv)
- [Practical Evidence](#6-practical-evidence)
- [Environment and Reproduction](#7-environment-and-reproduction)

---

## 1. Objectives and Laboratory Task Coverage

The main objective of this laboratory was to gain practical experience in preparing a domain-specific dataset, configuring parameter-efficient fine-tuning and evaluating the behaviour of original and fine-tuned language models.

### Laboratory Task Coverage

| Task | Requirement | Practical Work Completed |
|---|---|---|
| 1 | Install required libraries | Installed and verified Transformers, Datasets, PEFT, TRL, Accelerate and BitsAndBytes |
| 2 | Identify GPU resources | Verified GPU type, memory, CUDA availability and BF16 support |
| 3 | Select a suitable model | Selected Qwen2.5-0.5B-Instruct |
| 4 | Prepare a domain-specific dataset | Developed 120 question-answer pairs |
| 5 | Configure LoRA or QLoRA | Applied PEFT with 4-bit NF4 quantisation |
| 6 | Perform supervised fine-tuning | Conducted two QLoRA experiments using SFTTrainer |
| 7 | Compare model responses | Evaluated the original model and both fine-tuned models |
| 8 | Evaluate unseen questions | Used held-out questions and an additional fresh evaluation |

All eight laboratory tasks were addressed. Tasks 7 and 8 repeat the model comparison requirement in the laboratory sheet.

---

## 2. Dataset Preparation

The dataset was developed using a fictional business knowledge base and a product catalogue containing 15 products.

### 2.1 Dataset Categories

| Category | Q&A Pairs |
|---|---:|
| Store Information | 12 |
| Laptops and Desktops | 12 |
| Computer Components | 12 |
| Accessories and Peripherals | 12 |
| Product Recommendations | 12 |
| Pricing and Payments | 12 |
| Orders and Availability | 12 |
| Delivery and Collection | 12 |
| Warranty and Returns | 12 |
| Technical Support and Privacy | 12 |
| **Total** | **120** |

### 2.2 Dataset Partitioning

| Partition | Records | Percentage |
|---|---:|---:|
| Training | 84 | 70% |
| Validation | 18 | 15% |
| Test | 18 | 15% |
| **Total** | **120** | **100%** |

Related questions were grouped before partitioning to reduce information leakage between the training, validation and test sets.

### 2.3 Dataset Quality Checks

The preparation process included:

- Missing-value and duplicate checks.
- Verification of source references.
- Review of expected answers.
- Similar-question identification.
- Group-aware dataset partitioning.
- Verification of sample identifier and exact-question separation.

Although these checks reduced potential leakage, complete semantic independence between partitions cannot be guaranteed.

### 2.4 Dataset Resources

| Resource | File |
|---|---|
| Business Knowledge Base | [View JSON](data/raw/bytenova_knowledge_base.json) |
| Product Catalogue | [View CSV](data/raw/bytenova_product_catalogue.csv) |
| Original Dataset | [View Dataset](data/raw/bytenova_qa_dataset.csv) |
| Reviewed Dataset | [View Dataset](data/processed/bytenova_qa_dataset_reviewed.csv) |
| Training Set | [View CSV](data/processed/bytenova_train.csv) |
| Validation Set | [View CSV](data/processed/bytenova_validation.csv) |
| Test Set | [View CSV](data/processed/bytenova_test.csv) |
| Split Manifest | [View CSV](data/processed/bytenova_split_manifest.csv) |
| Dataset Guidelines | [View Documentation](docs/dataset_guidelines.md) |

---

## 3. Fine-Tuning Methodology

### 3.1 Model Selection

Qwen2.5-0.5B-Instruct was selected because its relatively small model size made local GPU experimentation practical.

QLoRA was used to reduce computational requirements by keeping the quantised base model weights frozen while training additional low-rank adapter parameters.

Completion-only loss was applied to focus training on the assistant's response tokens rather than the complete input conversation.

### 3.2 Experimental Workflow

```mermaid
flowchart TD
    A[Business Knowledge Base and Product Catalogue] --> B[Dataset Preparation and Review]
    B --> C[Group-Aware Dataset Partitioning]

    D[Qwen2.5-0.5B-Instruct] --> E[Original Model Evaluation]
    D --> F[4-bit Quantisation and PEFT Configuration]

    C --> G[Supervised Fine-Tuning]
    F --> G

    G --> H[Validation-Based Checkpoint Selection]
    H --> I[Save and Reload Model Adapters]

    I --> J[Model Response Comparison]
    E --> J
    C --> J

    J --> K[Assessment and Student Review]
    K --> L[Additional Fresh Evaluation]
    L --> M[Critical Analysis]
```

---

## 4. Experiments and Training Results

Two QLoRA experiments were conducted to investigate different model adaptation configurations.

### 4.1 Experimental Configuration

| Configuration | Experiment 01 | Experiment 02 |
|---|---|---|
| Quantisation | 4-bit NF4 | 4-bit NF4 |
| LoRA Rank | 16 | 16 |
| LoRA Alpha | 32 | 32 |
| LoRA Dropout | 0.05 | 0.05 |
| Target Modules | Attention projections | Attention and MLP projections |
| Configured Epochs | 5 | 10 |
| Trainable Parameters | 2,162,688 | 8,798,208 |
| Trainable Percentage | 0.4359% | 1.7497% |
| Best Validation Loss | 1.5580 | 1.4339 |
| Best Checkpoint Step | 50 | 42 |

Experiment 01 ended after 50 optimisation steps, corresponding to approximately 4.57 recorded epochs.

Experiment 02 completed ten epochs. However, its validation loss increased after the second epoch, indicating overfitting. The best validation checkpoint from epoch 2 was therefore retained.

### 4.2 Training and Validation Loss

![Experiment 01 Training and Validation Loss](results/figures/training_validation_loss.png)

Experiment 02 achieved a lower best validation loss than Experiment 01. However, several experimental settings changed, meaning that the improvement cannot be attributed solely to the additional LoRA target modules.

### 4.3 Pilot Experiment

A separate pilot experiment was conducted using 12 training examples.

The model achieved exact matches on all 12 examples. This demonstrated its ability to memorise the selected training examples rather than establish reliable generalisation.

### 4.4 Training Evidence

| Resource | File |
|---|---|
| Experiment 01 Training History | [View CSV](results/fine_tuned/training_history.csv) |
| Experiment 02 Training History | [View CSV](results/experiment_02/training_history.csv) |
| Experiment 02 Training Summary | [View JSON](results/experiment_02/training_summary.json) |
| Pilot Experiment Responses | [View CSV](results/experiment_02/pilot_responses.csv) |

---

## 5. Model Evaluation

### 5.1 Evaluation Design

The original model and both fine-tuned models were evaluated using the same 28 questions:

- 10 questions sampled from the training dataset.
- 18 questions from the held-out test dataset.

Consistent prompts and generation settings were used to support a fair comparison.

The evaluation considered four criteria:

| Criterion | Description |
|---|---|
| Factual Correctness | Whether the response matches the expected information |
| Relevance | Whether the response addresses the question |
| Completeness | Whether the required information is included |
| Unsupported Claims | Whether the response introduces unsupported information |

Factual correctness was assessed using the following scoring scale:

| Score | Interpretation |
|---:|---|
| 2 | Fully correct |
| 1 | Partially correct |
| 0 | Incorrect |

Strict factual accuracy represents the percentage of responses receiving a factual correctness score of 2.

### 5.2 Assessment and Student Review

The initial assessment and subsequent scoring revisions were AI-assisted.

I personally reviewed six selected responses and changed two factual correctness scores. The remaining assessments were retained.

| Assessment Stage | Original | Experiment 01 | Experiment 02 |
|---|---:|---:|---:|
| Initial AI-Assisted Assessment | 7.14% | 7.14% | 7.14% |
| Revised AI-Assisted Assessment | 7.14% | 10.71% | 17.86% |
| Final Assessment After Student Review | 7.14% | 10.71% | 14.29% |

The observed accuracy differences emerged after scoring revisions. Unequal revisions across the models introduce potential assessment bias.

These results should therefore not be interpreted as a fully independent human evaluation.

### 5.3 Final Model Performance

| Metric | Original | Experiment 01 | Experiment 02 |
|---|---:|---:|---:|
| Evaluated Responses | 28 | 28 | 28 |
| Fully Correct | 2 | 3 | 4 |
| Partially Correct | 7 | 9 | 12 |
| Incorrect | 19 | 16 | 12 |
| Strict Factual Accuracy | 7.14% | 10.71% | 14.29% |
| Relevance | 100.00% | 100.00% | 100.00% |
| Completeness | 67.86% | 78.57% | 67.86% |
| Unsupported Claims | 75.00% | 75.00% | 67.86% |

Experiment 02 recorded fewer incorrect responses, while Experiment 01 achieved the highest completeness score.

However, unsupported claims remained frequent across all three models.

Only factual correctness was reconsidered during the student review. The remaining evaluation criteria retain their AI-assisted revised scores.

### 5.4 Seen and Unseen Performance

| Evaluation | Original | Experiment 01 | Experiment 02 |
|---|---:|---:|---:|
| Seen Accuracy | 20.00% | 20.00% | 30.00% |
| Unseen Accuracy | 0.00% | 5.56% | 5.56% |

The results indicate that both fine-tuned models demonstrated limited generalisation to held-out questions.

### 5.5 Additional Fresh Evaluation

After saving both model adapters, an additional 12-question evaluation was conducted.

The evaluation included:

- Eight paraphrased questions.
- Four uncertainty-related questions.

| Model | Fully Correct | Strict Accuracy |
|---|---:|---:|
| Original Model | 2/12 | 16.67% |
| Experiment 01 | 5/12 | 41.67% |
| Experiment 02 | 5/12 | 41.67% |

Both fine-tuned models achieved higher strict factual accuracy than the original model under the AI-assisted fresh assessment.

Both models also correctly advised customers not to share banking verification codes. This represents improvement on one specific privacy-related question rather than evidence of general safety reliability.

Neither fine-tuned model achieved a fully correct response on the four uncertainty-related questions.

The fresh evaluation uses information from the same fictional business and is not an independent external benchmark.

### 5.6 Inference Efficiency

| Model | Mean Response Time | Mean Generated Tokens |
|---|---:|---:|
| Original Model | 2.8583 s | 38.79 |
| Experiment 01 | 2.0735 s | 20.11 |
| Experiment 02 | 2.1912 s | 18.68 |

The fine-tuned models generated shorter responses and recorded lower average total response times.

However, they did not demonstrate higher token-generation throughput. Therefore, these results do not establish that QLoRA directly improved inference speed.

[View detailed inference efficiency results](results/evaluation/reviewed/inference_efficiency.csv)

### 5.7 Saved Model Adapters

Both model adapters were successfully reloaded and tested using separate inference processes.

| Model Adapter | Weight Size | Reload and Inference |
|---|---:|---|
| Experiment 01 | 8.27 MiB | Passed |
| Experiment 02 | Approximately 33.6 MiB | Passed |

- [Experiment 01 Adapter](models/bytenova_qlora_adapter/)
- [Experiment 02 Adapter](models/experiment_02/bytenova_qlora_adapter/)

Successful adapter loading confirms technical usability but does not establish factual correctness.

### 5.8 Evaluation Resources

| Resource | File |
|---|---|
| Original Model Responses | [View CSV](results/baseline/baseline_responses.csv) |
| Experiment 01 Responses | [View CSV](results/fine_tuned/fine_tuned_responses.csv) |
| Experiment 02 Responses | [View CSV](results/experiment_02/improved_model_responses.csv) |
| Revised Assessment | [View CSV](results/evaluation/reviewed/ByteNova_assessment_review.csv) |
| Assessment Revision Audit | [View CSV](results/evaluation/reviewed/assessment_revision_audit.csv) |
| Student Review Audit | [View CSV](results/evaluation/reviewed/student_review_audit.csv) |
| Final Response Assessment | [View CSV](results/evaluation/reviewed/final_response_assessment.csv) |
| Final Model Metrics | [View CSV](results/evaluation/reviewed/final_model_metrics.csv) |
| Seen and Unseen Metrics | [View CSV](results/evaluation/reviewed/final_seen_unseen_metrics.csv) |
| Fresh Evaluation Questions | [View CSV](data/processed/bytenova_fresh_evaluation.csv) |
| Fresh Response Comparison | [View CSV](results/fresh_evaluation/fresh_response_comparison.csv) |
| Fresh Response Assessment | [View CSV](results/fresh_evaluation/fresh_response_assessment.csv) |
| Fresh Evaluation Metrics | [View CSV](results/fresh_evaluation/fresh_model_metrics.csv) |
| Fresh Evaluation Script | [View Python Script](docs/fresh_evaluation.py) |

Earlier assessment tables and figures are retained as historical evidence. The final metrics files contain the latest scoring results.

---

## 6. Practical Evidence

The following screenshots document the practical implementation and verification process.

### GPU Environment

![GPU Environment Verification](screenshots/01_gpu_environment.png)

### Additional Evidence

| Practical Activity | Evidence |
|---|---|
| GPU Environment Verification | [View Screenshot](screenshots/01_gpu_environment.png) |
| Dataset Partition Verification | [View Screenshot](screenshots/02_dataset_partition.png) |
| QLoRA Training | [View Screenshot](screenshots/03_qlora_training.png) |
| Fresh Evaluation | [View Screenshot](screenshots/04_fresh_evaluation.png) |
| Model Adapter Verification | [View Screenshot](screenshots/experiment_02_adapter_verification.png) |

---

## 7. Environment and Reproduction

### 7.1 Hardware Environment

| Component | Specification |
|---|---|
| Operating System | Windows |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU |
| GPU Memory | 8 GB |
| System Memory | Approximately 16 GB |
| CUDA Availability | Verified |
| BF16 Support | Verified |

GPU acceleration supports the parallel matrix calculations involved in transformer training. Quantisation and parameter-efficient fine-tuning reduce memory requirements compared with full model fine-tuning.

### 7.2 Software Environment

| Dependency | Version |
|---|---|
| Python | 3.11.9 |
| PyTorch | 2.6.0+cu126 |
| Transformers | 4.51.3 |
| Datasets | 3.5.0 |
| PEFT | 0.15.2 |
| TRL | 0.17.0 |
| Accelerate | 1.6.0 |
| BitsAndBytes | 0.46.1 |

The complete environment is recorded in [requirements.txt](requirements.txt).

### 7.3 Environment Setup

From the portfolio repository root, create and activate a dedicated Python environment.

```powershell
py -3.11 -m venv .venv-lab04
.\.venv-lab04\Scripts\Activate.ps1
```

Install the CUDA-compatible PyTorch build.

```powershell
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cu126
```

Install and verify the remaining dependencies.

```powershell
python -m pip install -r .\Lab-04-Fine-Tune\requirements.txt
python -m pip check
```

Register the notebook kernel.

```powershell
python -m ipykernel install --user --name pusl3205-lab04 --display-name "Python (PUSL3205 Lab 04)"
```

Download the [Qwen2.5-0.5B-Instruct base model](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) into the local Hugging Face cache before using local-only model loading.

Open the [main notebook](notebooks/Lab04_ByteNova_Fine_Tuning.ipynb) using the registered kernel.

### 7.4 Reproduction Notes

> The notebook preserves outputs from the completed experiments. Training and evaluation cells may overwrite existing model adapters and result files. Full reproduction should therefore be performed in a separate working copy.

The fresh evaluation script prevents overwriting existing response files.

Complete end-to-end execution of the consolidated notebook and installation in a new clean environment remain unverified.

### 7.5 Repository Structure

```text
Lab-04-Fine-Tune/
│
├── README.md
├── requirements.txt
│
├── notebooks/
│   └── Lab04_ByteNova_Fine_Tuning.ipynb
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│   ├── dataset_guidelines.md
│   └── fresh_evaluation.py
│
├── models/
│   ├── bytenova_qlora_adapter/
│   └── experiment_02/
│       └── bytenova_qlora_adapter/
│
├── results/
│   ├── baseline/
│   ├── fine_tuned/
│   ├── evaluation/
│   │   └── reviewed/
│   ├── experiment_02/
│   ├── figures/
│   └── fresh_evaluation/
│
└── screenshots/
```

Virtual environments, intermediate training checkpoints and full pre-trained base-model weights are excluded from the repository.

---

## 8. Critical Reflection and Learning Outcomes

### 8.1 Key Observations

One of the most important observations from this laboratory was that a lower validation loss did not necessarily result in more reliable factual responses.

Although the fine-tuned models learned selected domain-specific response patterns, they continued to generate unsupported business information.

The pilot experiment also helped me understand the difference between memorisation and generalisation. A model can perform well on training examples while struggling to answer unfamiliar questions.

The assessment review demonstrated how scoring decisions can affect reported accuracy and highlighted the importance of consistent evaluation criteria.

### 8.2 Limitations

- Relatively small synthetic training dataset.
- Limited exposure to individual business facts.
- Overfitting during extended training.
- Persistent factual errors and unsupported claims.
- Limited generalisation to unseen questions.
- Small evaluation samples.
- AI-assisted assessment with limited personal student review.
- Potential assessment bias introduced during rescoring.
- Reuse of previously inspected evaluation questions.
- Multiple experimental settings changed between experiments.
- Complete end-to-end notebook execution remains unverified.

### 8.3 Future Improvements

Future experiments could focus on:

- Increasing dataset size and factual coverage.
- Introducing more diverse question formulations.
- Applying validation-based early stopping.
- Conducting independent human response assessment.
- Evaluating performance using a larger independent test set.
- Combining fine-tuning with Retrieval-Augmented Generation (RAG).

RAG could provide access to verified product information and changing business policies, while fine-tuning could focus on response style, domain terminology and customer support behaviour.

ByteNova remains an experimental laboratory prototype and is not suitable for real customer deployment.

### 8.4 Individual Learning Outcomes

Through this practical activity, I developed experience in:

- Selecting a suitable instruction-tuned language model.
- Preparing and validating a domain-specific dataset.
- Applying LoRA and QLoRA using PEFT.
- Using GPU acceleration and 4-bit quantisation.
- Performing supervised fine-tuning.
- Monitoring training and validation loss.
- Identifying overfitting and selecting model checkpoints.
- Saving and reloading trained model adapters.
- Comparing original and fine-tuned model responses.
- Recognising the limitations of fine-tuning and AI-assisted evaluation.

This laboratory helped me understand that successful model training is only one part of developing a reliable LLM-based application. Dataset quality, evaluation design and factual reliability are equally important.


## Conclusion

This laboratory investigated parameter-efficient fine-tuning through the development of ByteNova using Qwen2.5-0.5B-Instruct and QLoRA.

Both fine-tuning experiments were completed, and the saved model adapters were successfully reloaded and tested.

The evaluation indicated improvements on selected domain-specific questions. However, factual errors, unsupported claims and limited generalisation remained significant concerns.

Overall, this laboratory provided practical experience in dataset preparation, model quantisation, supervised fine-tuning, response evaluation and critical analysis of large language model limitations.

---

**PUSL3205 – Large Language Models and Generative AI**  
*Individual Practical Portfolio | Lab 04*