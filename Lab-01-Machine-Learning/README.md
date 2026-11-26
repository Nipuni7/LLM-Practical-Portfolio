
# Lab 01 – Sentiment Analysis Using Traditional Machine Learning

**Module:** PUSL3205 – Large Language Models and Generative AI  
**Academic Year:** 2026/2027  
**Assessment:** P1 – Individual Practical Portfolio  
**Laboratory Number:** Lab 01  
**Programming Language:** Python  
**Development Environment:** Jupyter Notebook  
**Dataset:** UCI Sentiment Labelled Sentences  

---

## 1. Introduction

Sentiment analysis is a Natural Language Processing (NLP) technique used to identify opinions and classify the sentiment expressed in textual data.

This practical explores traditional machine learning methods for classifying English reviews as positive or negative. The implementation covers dataset validation, text preprocessing, exploratory analysis, feature extraction, model training and performance evaluation.

Bag of Words and TF-IDF were combined with Logistic Regression and Linear Support Vector Machine (SVM) classifiers to investigate how different feature representations influence classification performance.

**Implementation:** [Jupyter Notebook](notebook/Lab01_Sentiment_Analysis.ipynb)

## 2. Laboratory Objectives

- Load and validate a real-world sentiment-labelled dataset.
- Apply text preprocessing techniques to prepare raw reviews.
- Explore vocabulary patterns in positive and negative reviews.
- Convert textual data into numerical feature representations.
- Train and compare traditional machine learning classifiers.
- Evaluate model performance using appropriate classification metrics.
- Predict sentiment labels for previously unseen sentences.
- Identify the limitations of traditional sentiment classification methods.

## 3. Dataset Description

The Sentiment Labelled Sentences dataset was obtained from the UCI Machine Learning Repository. It contains short English reviews collected from Amazon, IMDb and Yelp.

**Dataset source:** [UCI Sentiment Labelled Sentences](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences)

The original dataset contains 3,000 reviews, with 1,000 reviews from each source. Sentiment labels are represented as `0` for negative and `1` for positive.

### 3.1 Dataset Validation

| Quality Check | Result |
|---|---:|
| Original reviews | 3,000 |
| Missing values | 0 |
| Empty reviews | 0 |
| Invalid sentiment labels | 0 |
| Original duplicate reviews | 17 |
| Additional duplicates after cleaning | 13 |
| Conflicting sentiment groups | 0 |
| Total duplicates removed | 30 |
| **Final dataset size** | **2,970** |

Duplicate reviews were removed before dataset splitting to reduce the risk of identical samples appearing in both training and testing subsets.

### 3.2 Final Dataset Distribution

| Source | Negative | Positive | Total |
|---|---:|---:|---:|
| Amazon | 493 | 489 | 982 |
| IMDb | 496 | 498 | 994 |
| Yelp | 495 | 499 | 994 |
| **Total** | **1,484** | **1,486** | **2,970** |

The final dataset remained approximately balanced, with 49.97% negative reviews and 50.03% positive reviews. Therefore, class resampling was not required.

**Processed dataset:** [lab01_cleaned_dataset.csv](data/processed/lab01_cleaned_dataset.csv)

**Dataset licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The processed dataset was adapted from the original dataset through text normalisation and duplicate removal.

## 4. Tools and Technologies

| Technology | Purpose |
|---|---|
| Python | Programming and implementation |
| Jupyter Notebook | Interactive experimentation |
| Pandas | Data loading, manipulation and validation |
| Regular Expressions | Text preprocessing |
| Collections | Word frequency analysis |
| Scikit-learn | Feature extraction, classification and evaluation |
| Matplotlib | Data visualisation |
| Seaborn | Statistical visualisation |
| Pillow | Exported image verification |
| Git and GitHub | Version control and portfolio management |

NumPy and NLTK were included in the laboratory environment but were not directly imported in the final implementation.

## 5. Tasks and Implementation

### 5.1 Dataset Loading

The dataset was manually downloaded and extracted into the raw data directory. The three review files were loaded using Pandas and combined into a single DataFrame.

Tab-separated parsing with `csv.QUOTE_NONE` preserved quotation marks within reviews and allowed all 3,000 records to be loaded.

The original review text, numerical label, review source and readable sentiment category were retained.

### 5.2 Text Preprocessing

A custom preprocessing function was implemented using Python regular expressions.

The main operations included:

- Converting text to lowercase.
- Normalising apostrophes and common negated contractions.
- Removing punctuation and unnecessary characters.
- Normalising whitespace.
- Creating a separate `clean_text` column.
- Removing duplicate reviews.

Negated contractions such as `won't` and `can't` were expanded before punctuation removal to preserve sentiment-related information.

Original and cleaned reviews were displayed side by side to examine the preprocessing transformations.

### 5.3 Exploratory Data Analysis

Exploratory analysis was performed to examine sentiment distribution, review examples, word frequencies and review lengths.

#### Sentiment Distribution

<p align="center">
  <img src="results/lab01_sentiment_distribution.png" alt="Sentiment distribution" width="550">
</p>

The cleaned dataset contained nearly equal numbers of positive and negative reviews.

#### Word Frequency Analysis

<p align="center">
  <img src="results/lab01_word_frequency.png" alt="Positive and negative word frequencies" width="750">
</p>

Words such as `great`, `good` and `excellent` frequently appeared in positive reviews, while `bad` and `not` were common in negative reviews.

The word `not` occurred 454 times in negative reviews and 119 times in positive reviews.

Common stop words were excluded during word frequency analysis, while important negation words were retained. This filtering was not applied to the model input.

Five examples from each sentiment category were also examined to understand how context influences sentiment.

#### Review Length Analysis

<p align="center">
  <img src="results/lab01_review_length.png" alt="Review length comparison" width="650">
</p>

| Sentiment | Mean Word Count | Median |
|---|---:|---:|
| Negative | 12.31 | 11 |
| Positive | 12.12 | 10 |

The similar review lengths suggest that sentence length alone is unlikely to distinguish positive and negative sentiment effectively.

### 5.4 Training and Testing Split

The cleaned dataset was divided into training and testing subsets using a stratified 80:20 split with a random state of 42.

| Sentiment | Training | Testing |
|---|---:|---:|
| Negative | 1,187 | 297 |
| Positive | 1,189 | 297 |
| **Total** | **2,376** | **594** |

Stratification maintained similar class proportions across both subsets. An additional validation check confirmed that no identical cleaned reviews appeared in both subsets.

### 5.5 Feature Extraction

Two feature extraction techniques were implemented:

| Technique | Implementation | Representation |
|---|---|---|
| Bag of Words | CountVectorizer | Term occurrence counts |
| TF-IDF | TfidfVectorizer | Weighted term importance |

Both techniques used unigrams and bigrams with a minimum document frequency of two.

| Feature Matrix | Dimensions |
|---|---|
| Training | 2,376 × 4,514 |
| Testing | 594 × 4,514 |
| Vocabulary size | 4,514 |

Vectorizers were fitted using training data only to prevent information leakage from the testing dataset.

### 5.6 Machine Learning Model Development

Four classification pipelines were implemented to compare the two feature representations and classifiers.

| Model | Feature Representation | Classifier |
|---|---|---|
| Model 1 | Bag of Words | Logistic Regression |
| Model 2 | Bag of Words | Linear SVM |
| Model 3 | TF-IDF | Logistic Regression |
| Model 4 | TF-IDF | Linear SVM |

Logistic Regression used a maximum of 1,000 iterations. Both classifiers used a regularisation parameter of `C=1.0` and a random state of 42.

Scikit-learn pipelines combined feature extraction and classification, ensuring that vectorizers were fitted separately within each cross-validation training fold.

### 5.7 Cross-Validation and Model Selection

Stratified five-fold cross-validation was performed using the training dataset.

Accuracy, macro precision, macro recall and macro F1-score were calculated for each pipeline. The model with the highest mean cross-validation macro F1-score was selected before evaluating the independent testing dataset.

## 6. Results and Evaluation

### 6.1 Cross-Validation Results

| Model | Accuracy | Precision | Recall | Macro F1 |
|---|---:|---:|---:|---:|
| TF-IDF + Linear SVM | 0.8068 | 0.8074 | 0.8069 | **0.8067** |
| BoW + Logistic Regression | 0.8022 | 0.8025 | 0.8022 | 0.8021 |
| TF-IDF + Logistic Regression | 0.8001 | 0.8007 | 0.8001 | 0.8000 |
| BoW + Linear SVM | 0.7959 | 0.7963 | 0.7959 | 0.7958 |

<p align="center">
  <img src="results/lab01_cross_validation.png" alt="Cross-validation performance comparison" width="700">
</p>

TF-IDF with Linear SVM achieved the highest mean cross-validation macro F1-score of 80.67% and was selected for the final prediction demonstration.

TF-IDF with Logistic Regression showed the lowest variation across the cross-validation folds, with an F1-score standard deviation of 0.0047.

**Evidence:** [Cross-validation results](results/lab01_cross_validation_results.csv)

### 6.2 Test Performance Comparison

| Model | Accuracy | Precision | Recall | Macro F1 |
|---|---:|---:|---:|---:|
| BoW + Logistic Regression | **0.8519** | 0.8519 | 0.8519 | 0.8518 |
| BoW + Linear SVM | 0.8350 | 0.8351 | 0.8350 | 0.8350 |
| TF-IDF + Logistic Regression | 0.8384 | 0.8384 | 0.8384 | 0.8384 |
| TF-IDF + Linear SVM | 0.8502 | 0.8502 | 0.8502 | 0.8502 |

<p align="center">
  <img src="results/lab01_model_comparison.png" alt="Test performance comparison" width="750">
</p>

Bag of Words with Logistic Regression achieved the highest observed test accuracy of 85.19%, followed by TF-IDF with Linear SVM at 85.02%.

The difference corresponds to only one correctly classified review. TF-IDF with Linear SVM was retained as the selected model because model selection was based on cross-validation rather than test performance.

Precision, recall and F1-score were calculated using macro averaging to give equal importance to both sentiment classes.

**Evidence:** [Test performance results](results/lab01_test_results.csv)

### 6.3 Confusion Matrix Analysis

<p align="center">
  <img src="results/lab01_confusion_matrices.png" alt="Confusion matrices of the four classification models" width="750">
</p>

| Model | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| BoW + Logistic Regression | 255 | 42 | 46 | 251 |
| BoW + Linear SVM | 250 | 47 | 51 | 246 |
| TF-IDF + Logistic Regression | 251 | 46 | 50 | 247 |
| TF-IDF + Linear SVM | 251 | 46 | 43 | 254 |

The selected model correctly classified 251 negative reviews and 254 positive reviews. Its 46 false positives and 43 false negatives indicate a relatively balanced error distribution.

### 6.4 Classification Report

**Selected model:** TF-IDF + Linear SVM

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Negative | 0.8537 | 0.8451 | 0.8494 | 297 |
| Positive | 0.8467 | 0.8552 | 0.8509 | 297 |
| Macro average | 0.8502 | 0.8502 | 0.8502 | 594 |
| Weighted average | 0.8502 | 0.8502 | 0.8502 | 594 |

**Overall accuracy: 85.02%**

The similar class-level F1-scores indicate that the selected model performed comparably across positive and negative reviews.

**Evidence:** [Classification report](results/lab01_classification_report.csv)

## 7. Testing with New Sentences

The selected model was tested using six manually created sentences that were absent from the cleaned dataset. The same preprocessing function was applied before prediction.

| Sentence | Expected | Predicted |
|---|---|---|
| The food was delicious and the service was excellent. | Positive | Positive |
| The product stopped working after two days. | Negative | Negative |
| I really enjoyed watching this movie. | Positive | Positive |
| The staff were rude and unhelpful. | Negative | Negative |
| I would not recommend this product. | Negative | Negative |
| The movie was not bad at all. | Positive | Negative |

**Correct predictions: 5 out of 6**

The incorrect prediction of the final sentence demonstrates a limitation in interpreting contextual negation. These examples provide a qualitative demonstration of model behaviour rather than a reliable estimate of generalisation performance.

**Evidence:** [New sentence predictions](results/lab01_new_sentence_predictions.csv)

## 8. Observations and Critical Discussion

- Dataset validation identified 30 duplicate reviews, which were removed before splitting to reduce the risk of data leakage.
- Word frequency analysis showed that some terms appeared in both sentiment categories, demonstrating the importance of context.
- TF-IDF with Linear SVM achieved the highest mean cross-validation macro F1-score, while Bag of Words with Logistic Regression achieved a slightly higher test accuracy.
- The difference between the two leading models was only one correctly classified test review. Therefore, the results do not establish that one model is consistently superior.
- The selected model's test macro F1-score was 4.35 percentage points higher than its mean cross-validation score. This may reflect differences in training set size and sample difficulty.
- The incorrect prediction of a sentence containing contextual negation highlighted the limitations of traditional feature representations.

The experiment demonstrates why model evaluation should consider classification errors, validation performance and data quality rather than accuracy alone.

## 9. Limitations and Future Improvements

| Limitation | Potential Improvement |
|---|---|
| Binary sentiment categories | Include neutral and mixed sentiment |
| Limited contextual understanding | Explore contextual language models |
| Difficulty interpreting negation | Investigate context-aware preprocessing |
| Removal of meaningful punctuation | Preserve relevant numerical and punctuation patterns |
| ASCII-based text cleaning | Apply Unicode-aware normalisation |
| Limited review domains | Evaluate additional datasets |
| Fixed model configurations | Explore hyperparameter optimisation |

Further experiments using repeated data splits and source-based evaluation could provide a more comprehensive understanding of model generalisation.

## 10. Learning Outcomes

Through this practical session, I developed an understanding of how traditional machine learning techniques can be applied to text classification.

The main learning outcomes included:

- Preparing and validating real-world textual datasets.
- Applying text preprocessing and exploratory analysis.
- Understanding the differences between Bag of Words and TF-IDF.
- Training Logistic Regression and Linear SVM classifiers.
- Applying cross-validation and independent test evaluation.
- Interpreting classification reports and confusion matrices.
- Recognising the importance of preventing data leakage.
- Identifying model limitations through incorrect predictions.

An important learning outcome was understanding that model selection should be based on validation performance rather than the highest observed test accuracy.

This practical provides a foundation for subsequent laboratory activities involving transformer architectures and large language models.

## 11. Conclusion

All eight tasks specified in the laboratory sheet were completed, covering dataset loading, text preprocessing, exploratory analysis, dataset splitting, feature extraction, model training, evaluation and prediction on new sentences.

Four classification pipelines were compared using stratified five-fold cross-validation and an independent testing dataset.

TF-IDF with Linear SVM was selected based on its mean cross-validation macro F1-score of 80.67% and achieved a test accuracy of 85.02%.

The experiment demonstrated the effectiveness of traditional machine learning as a baseline for sentiment classification while highlighting its limitations in understanding contextual language.

## 12. Reproducibility and Supporting Evidence

### Repository Organisation

```text
Lab-01-Machine-Learning/
├── README.md
├── notebook/
│   └── Lab01_Sentiment_Analysis.ipynb
├── data/
│   ├── raw/
│   └── processed/
├── results/
│   ├── CSV result files
│   └── PNG visualisations
└── screenshots/
    ├── 01_dataset_validation.png
    ├── 02_text_preprocessing.png
    ├── 03_model_evaluation.png
    └── 04_evidence_verification.png
```

### Environment Setup

The experiment was conducted using Python 3.11.9.

- [Laboratory requirements](../requirements/lab01.txt)
- [Environment lock file](../requirements/lab01-lock.txt)

Run the following commands from the repository root using Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements\lab01-lock.txt
.\.venv\Scripts\python.exe -m notebook
```

Open the laboratory notebook, select the Python 3.11 virtual environment kernel and run all cells sequentially.

The recorded dependencies were verified in the existing experimental environment. Installation in a fresh environment was not independently tested.

### Evidence Verification

The experimental results were exported as five CSV files and six PNG figures at 300 DPI.

CSV contents, image integrity, dimensions and resolution were verified during notebook execution.

```text
Total evidence files verified: 11
Overall evidence verification: PASS
```

### Execution Screenshots

The following screenshots provide supporting evidence of the notebook implementation and experimental outputs.

| Evidence | Screenshot |
|---|---|
| Dataset loading and validation | [View screenshot](screenshots/01_dataset_validation.png) |
| Original and cleaned text comparison | [View screenshot](screenshots/02_text_preprocessing.png) |
| Model performance evaluation | [View screenshot](screenshots/03_model_evaluation.png) |
| Exported evidence verification | [View screenshot](screenshots/04_evidence_verification.png) |

## 13. References

- Kotzias, D. (2015). *Sentiment Labelled Sentences* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C57604
- Scikit-learn. [Feature Extraction](https://scikit-learn.org/stable/modules/feature_extraction.html).
- Scikit-learn. [Logistic Regression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html).
- Scikit-learn. [Linear Support Vector Classification](https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html).
- Scikit-learn. [Cross-Validation](https://scikit-learn.org/stable/modules/cross_validation.html).
- Scikit-learn. [Model Evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html).

---

[Return to the main portfolio](../README.md)
