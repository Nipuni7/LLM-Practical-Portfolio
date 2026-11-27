# Lab 03 – Developing a Tiny Transformer Language Model

**Module:** PUSL3205 – Large Language Models and Generative AI  
**Project:** StoryForge AI  
**Dataset:** TinyStories

## 1. Overview

In this lab, I developed a small Transformer language model using the TinyStories dataset. The main objective was to understand how a language model learns to predict the next character and generates text based on a given prompt.

I started with a basic Transformer model and gradually improved the implementation by experimenting with different model configurations, larger training subsets, sequence preparation methods and optimisation techniques.

The final model was integrated into a Gradio application called StoryForge AI, where users can enter a prompt and generate a short story.

## 2. Learning Objectives

- Understand the main components of a Transformer.
- Prepare text data for next-token prediction.
- Implement character-level tokenisation and masked self-attention.
- Train and evaluate a small language model.
- Explore the effects of different model configurations.
- Generate stories using a trained model.
- Save and reload model checkpoints.
- Develop an interactive interface for text generation.

## 3. Tools and Technologies

| Tool | Purpose |
|---|---|
| Python 3.11.9 | Programming |
| PyTorch | Model development and training |
| Hugging Face Datasets | Loading TinyStories |
| NumPy and Pandas | Data processing and analysis |
| Matplotlib | Visualising training results |
| ftfy | Correcting text encoding issues |
| Gradio | Building the story generation interface |
| Jupyter Notebook | Implementation and experimentation |
| NVIDIA RTX 4060 Laptop GPU | GPU-accelerated training |
| Git and GitHub | Version control |

The package versions used in this lab are available in [requirements.txt](requirements.txt).

## 4. Lab Tasks and Implementation

| Task | Work Completed |
|---|---|
| 1. Dataset loading | Loaded and explored the TinyStories dataset |
| 2. Text preprocessing | Constructed a character-level vocabulary and encoded stories |
| 3. Training data preparation | Created input and target sequences |
| 4. Transformer architecture | Implemented embeddings, masked attention, feed-forward layers, residual connections and layer normalisation |
| 5. Model initialisation | Configured model parameters, loss function and optimiser |
| 6. Model training | Trained the model using next-token prediction |
| 7. Training monitoring | Recorded and plotted training and validation losses |
| 8. Model evaluation | Calculated validation loss and perplexity |
| 9. Story generation | Generated stories from different prompts |
| 10. Model experiments | Tested different layers, attention heads and training durations |
| 11. Model saving | Saved and verified checkpoints, configurations and vocabularies |
| Optional task | Developed a Gradio story generation application |

All required laboratory tasks and the optional application were completed. The notebook also includes a discussion of the mechanisms used to improve model performance.

**Implementation:** [Lab03_Tiny_Transformer.ipynb](notebooks/Lab03_Tiny_Transformer.ipynb)

## 5. Dataset and Preprocessing

I used the [TinyStories dataset](https://huggingface.co/datasets/roneneldan/TinyStories), which contains short stories written using relatively simple English.

Rather than training on the entire dataset, I selected smaller subsets that were manageable with the available computing resources.

| Setting | Original | Improved | Revised |
|---|---:|---:|---:|
| Training stories | 1,500 | 15,000 | 15,000 |
| Validation stories | 200 | 1,000 | 947 |
| Vocabulary size | 76 | 89 | 92 |
| Context length | 128 | 256 | 256 |
| Batch size | 64 | 32 | 32 |

During preprocessing, I examined story lengths, corrected text encoding issues and checked for potential overlap between training and validation stories.

One issue I identified was that the initial sequence preparation method discarded incomplete sequences at the end of stories. To address this, I introduced overlapping windows, padding and masked targets in the revised implementation.

### Sequence Coverage

| Metric | Improved | Revised |
|---|---:|---:|
| Training-target coverage | 85.67% | 100% |
| Discarded training targets | 1,911,975 | 0 |

The revised model also includes UNK, BOS, EOS and PAD tokens. This allows the model to learn story boundaries and retain all eligible training targets, including EOS targets.

The target definitions differ slightly between the two versions because the revised implementation includes special tokens.

**Supporting results:**

- [Sequence Coverage Audit](results/sequence_coverage_audit.csv)
- [Cross-Split Similarity Audit](results/cross_split_similarity_audit.csv)
- [Validation Screening Summary](results/validation_screening_summary.csv)
- [Revised Sequence Coverage](results/revised_sequence_coverage.csv)

## 6. Transformer Architecture

The model was implemented using PyTorch. It includes token embeddings, learned positional embeddings, masked multi-head self-attention, feed-forward networks, residual connections and layer normalisation.

The causal attention mask prevents the model from accessing future tokens when predicting the next character.

### Final Model Configuration

| Parameter | Value |
|---|---:|
| Vocabulary size | 92 |
| Context length | 256 |
| Embedding dimension | 256 |
| Attention heads | 8 |
| Transformer layers | 4 |
| Feed-forward dimension | 1,024 |
| Dropout | 0.1 |
| Trainable parameters | 3,271,772 |
| Optimiser | AdamW |
| Peak learning rate | 0.0003 |
| Weight decay | 0.01 |
| Gradient clipping | 1.0 |
| Batch size | 32 |
| Training epochs | 30 |
| Random seed | 42 |

The revised model was trained using mixed precision, learning rate warm-up, cosine decay and padding-aware cross-entropy loss.

[Final Model Configuration](models/revised_model_config.json)

## 7. Experimental Results

### 7.1 Initial Model Experiments

I experimented with different numbers of Transformer layers, attention heads and training epochs to understand how these settings affect validation performance.

| Configuration | Layers | Heads | Epochs | Validation Loss | Perplexity |
|---|---:|---:|---:|---:|---:|
| Baseline | 3 | 4 | 10 | 1.478127 | 4.384725 |
| Experiment A | 4 | 4 | 10 | 1.406838 | 4.083026 |
| Experiment B | 3 | 8 | 10 | 1.507077 | 4.513520 |
| Experiment C | 3 | 4 | 20 | 1.260460 | 3.527043 |

Experiment C produced the lowest validation loss among the initial configurations. Increasing the training duration was more effective than increasing the number of attention heads under the tested settings.

![Initial Model Experiment Comparison](results/experiment_validation_loss.png)

[Experiment Comparison Results](results/experiment_comparison.csv)

### 7.2 Common Test Comparison

To compare the three model versions, I evaluated them using the same 200 stories, a context length of 128 and 183,264 character prediction targets.

| Model | Parameters | Test Loss | Test Perplexity |
|---|---:|---:|---:|
| Original | 630,732 | 1.269313 | 3.558408 |
| Improved | 3,270,233 | 0.764807 | 2.148579 |
| Revised | 3,271,772 | 0.950494 | 2.586988 |

The improved model achieved the lowest loss and perplexity in this experiment.

However, the revised model was trained using overlapping windows with a context length of 256. This raised a question about whether the initial test protocol was suitable for comparing the models.

[Three-Model Common Test Results](results/three_model_common_test_comparison.csv)

### 7.3 Context-Aware Evaluation

I conducted an additional evaluation using a context window of 256 and a stride of 128.

Each condition evaluated the same 157,864 character targets across the original 200 test stories. Only targets with at least 128 preceding characters were included.

| Model / Input Format | Test Loss | Test Perplexity |
|---|---:|---:|
| Improved (no BOS) | 0.695439 | 2.004589 |
| Revised (with BOS) | 0.696470 | 2.006656 |
| Revised (no BOS) | 0.698502 | 2.010737 |

An interesting observation was that the relative loss difference between the improved and revised models decreased from approximately 24.28% to 0.15% when using the context-aware protocol with BOS.

This suggests that evaluation conditions can have a considerable influence on model comparisons. However, the effects of context length, vocabulary, target selection and window construction cannot be separated using these results alone.

[Context-Aware Evaluation Results](results/context_aware_comparison.csv)

### 7.4 Final Model Performance

I selected the revised model for the final application because it retains all eligible training targets and supports explicit story-ending prediction.

| Metric | Result |
|---|---:|
| Trainable parameters | 3,271,772 |
| Completed epochs | 30 |
| Best epoch | 30 |
| Initial validation loss | 4.658977 |
| Final validation loss | 0.658917 |
| Final validation perplexity | 1.932699 |
| Training-target coverage | 100% |
| Successful optimiser updates | 90,864 |
| Skipped optimiser updates | 36 |
| Training duration | 80.69 minutes |

These validation results were obtained using the revised model's own evaluation protocol and are not directly comparable with validation metrics from the other versions.

![Revised Model Training Performance](results/revised_training_performance.png)

**Supporting results:**

- [Training History](results/revised_training_history.csv)
- [Model Evaluation](results/revised_model_evaluation.csv)
- [Screened Validation Evaluation](results/screened_validation_evaluation.csv)

## 8. StoryForge AI Application

As part of the optional laboratory task, I developed a local Gradio application for generating stories.

The application allows users to enter a starting prompt and adjust the generation settings without interacting directly with the model code.

### Application Features

- Custom story prompts
- Adjustable generation length
- Temperature and top-k sampling
- Configurable random seed
- EOS-based generation termination
- Generation time and speed information
- Generate and clear controls

### Application Interface

![StoryForge AI Interface](results/storyforge_revised_interface.png)

### Story Generation Example

![StoryForge AI Story Generation](results/storyforge_revised_generation.png)

### Generation Results

I tested the revised model using five different prompts with fixed generation settings.

| Prompt Theme | Generated Characters | Stop Reason |
|---|---:|---|
| Lily | 799 | EOS |
| Magic box | 461 | EOS |
| Rabbit | 726 | EOS |
| Beach | 1,195 | EOS |
| Dog | 711 | EOS |

All five selected stories terminated using EOS.

The generated stories were generally recognisable as short narratives, although some contained repeated phrases, grammatical errors and inconsistencies. This showed that successful EOS prediction does not necessarily mean that a story is coherent.

[Generated Story Results](results/revised_story_generation.csv)

## 9. Model Saving and Verification

I saved all three trained models together with their architecture configurations and vocabularies.

To check whether the saved models could be reused, I reconstructed each model and performed strict checkpoint loading, vocabulary consistency checks and inference tests.

| Model | Parameters | Vocabulary | Strict Loading | Inference |
|---|---:|---|---|---|
| Original | 630,732 | PASS | PASS | PASS |
| Improved | 3,270,233 | PASS | PASS | PASS |
| Revised | 3,271,772 | PASS | PASS | PASS |

[Checkpoint Verification Results](results/final_checkpoint_verification.csv)

### Saved Models

| Model | Checkpoint | Configuration | Vocabulary |
|---|---|---|---|
| Original | [Checkpoint](models/tiny_transformer_best.pt) | [Config](models/model_config.json) | [Vocabulary](models/vocabulary.json) |
| Improved | [Checkpoint](models/tiny_transformer_improved_best.pt) | [Config](models/improved_model_config.json) | [Vocabulary](models/improved_vocabulary.json) |
| Revised | [Checkpoint](models/tiny_transformer_revised_best.pt) | [Config](models/revised_model_config.json) | [Vocabulary](models/revised_vocabulary.json) |

## 10. Observations and Challenges

### Sequence Preparation

One of the main challenges was identifying how many character targets were discarded during sequence preparation. Introducing overlapping windows and masked targets allowed the revised model to retain story endings without counting the same target multiple times.

### Model Training

Increasing the training duration improved the initial model's performance. However, increasing the number of attention heads did not produce better results in the tested configuration.

The revised model also had approximately 2.17 times as many planned optimiser updates as the improved model. Therefore, it is difficult to determine how much each individual training modification contributed to the results.

### Model Evaluation

The common test and context-aware experiments helped me understand the importance of evaluation design. A model that performs well under one protocol may not show the same relative performance under another.

### Story Generation

Although the final model generated longer stories and learned to terminate generation using EOS, maintaining grammatical accuracy and consistency throughout a story remained challenging.

## 11. Repository Structure

```text
Lab-03-Tiny-Transformer/
├── README.md
├── requirements.txt
├── notebooks/
│   └── Lab03_Tiny_Transformer.ipynb
├── models/
│   ├── model_config.json
│   ├── vocabulary.json
│   ├── tiny_transformer_best.pt
│   ├── improved_model_config.json
│   ├── improved_vocabulary.json
│   ├── tiny_transformer_improved_best.pt
│   ├── revised_model_config.json
│   ├── revised_vocabulary.json
│   └── tiny_transformer_revised_best.pt
└── results/
    ├── Dataset and sequence audits
    ├── Training histories
    ├── Evaluation results
    ├── Training visualisations
    ├── Generated stories
    └── Application screenshots
```

## 12. Running the Notebook

The notebook was developed using Python 3.11.9 and CUDA-enabled PyTorch.

From the repository root, create a dedicated Python environment:

```powershell
py -3.11 -m venv .venv-lab03
```

Install the required packages:

```powershell
& ".\.venv-lab03\Scripts\python.exe" -m pip install -r ".\Lab-03-Tiny-Transformer\requirements.txt"
```

Register the Jupyter kernel:

```powershell
& ".\.venv-lab03\Scripts\python.exe" -m ipykernel install --user --name lab03-transformer --display-name "Python 3.11 (Lab 03 - CUDA)"
```

Open the notebook in VS Code and select the registered kernel.

The training sections require access to the TinyStories dataset and a compatible CUDA environment. Training time will vary depending on the available hardware.

Individual training stages, evaluation results, application tests and checkpoint restoration were verified. A fresh dependency installation and complete end-to-end notebook execution have not been independently confirmed.

## 13. Limitations and Future Improvements

- Only subsets of the full TinyStories dataset were used.
- Character-level tokenisation requires relatively long input sequences.
- Exact-text and prefix screening cannot identify every possible near-duplicate story.
- Differences in vocabulary and test protocols limit direct model comparisons.
- Shared-character test filtering may introduce selection bias.
- Multiple training modifications were introduced together.
- Experiments were conducted using a single random seed.
- The story generation tests were limited to five selected prompts.

In future experiments, I would like to investigate subword tokenisation, controlled ablation studies, multiple random seeds and larger independent test sets. Human evaluation would also help assess story coherence and grammatical quality more effectively.

## 14. Learning Outcomes and Reflection

This lab helped me understand how the different components of a Transformer work together to predict the next token.

Before implementing the model, my understanding of attention mechanisms was mainly theoretical. Building and training the model provided practical experience with causal attention, positional embeddings, loss calculation and autoregressive generation.

The preprocessing and evaluation experiments were particularly useful because they showed how data preparation and testing decisions can influence the interpretation of model performance.

Developing the Gradio application also gave me experience in connecting a trained language model to a practical user interface.

## 15. Conclusion

This lab covered the complete workflow of developing a small Transformer language model, from loading the dataset to generating stories through an interactive application.

The improved model achieved the lowest loss under both common test protocols, while the revised model achieved nearly equivalent performance in the context-aware evaluation.

I selected the revised model for StoryForge AI because of its complete training-target coverage and explicit story-boundary modelling.

Overall, this practical helped me understand that developing a language model involves more than achieving a low training loss. Data quality, evaluation methods, model limitations and the intended application are equally important.

## 16. References

- Vaswani et al. (2017). [Attention Is All You Need](https://arxiv.org/abs/1706.03762).
- Eldan and Li (2023). [TinyStories: How Small Can Language Models Be and Still Speak Coherent English?](https://arxiv.org/abs/2305.07759).
- [TinyStories Dataset](https://huggingface.co/datasets/roneneldan/TinyStories).
- [PyTorch Documentation](https://docs.pytorch.org/docs/stable/index.html).
- [Gradio Documentation](https://www.gradio.app/docs).
- PUSL3205 Lab 03 laboratory instructions and lecture materials.