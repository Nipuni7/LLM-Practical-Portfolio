# Large Language Models and Generative AI
### Individual Practical Portfolio

| Academic Information | Details |
|---|---|
| Student | P G N Theekshana |
| Student ID | 10965309 |
| Module | PUSL3205 - Large Language Models and Generative AI |
| Assessment | P1 - Individual Practical Portfolio |
| Degree | BSc (Hons) Data Science |
| Institution | NSBM Green University / University of Plymouth |

---

## 1. Portfolio Overview

This portfolio documents my practical work completed throughout the Large Language Models and Generative AI module. It presents a progression from traditional machine learning for natural language processing to transformer-based language modelling, parameter-efficient fine-tuning, retrieval-augmented generation and AI agent development.

The laboratory activities combine theoretical concepts with practical implementation, experimentation and evaluation. Each laboratory is documented separately, with relevant notebooks, source code, experimental results, practical evidence and critical reflections.

Rather than focusing solely on successful implementation, I have also examined the limitations of each approach, the reliability of experimental findings and the challenges involved in developing responsible AI applications.

## 2. Learning Progression

The laboratory activities follow a structured progression from machine learning foundations to advanced generative AI systems and intelligent automation.

```mermaid
flowchart TD
    A["01 · Machine Learning Foundations<br/>Text Classification & Evaluation"]
    B["02 · AI Application Design<br/>User-Centred AI Solutions"]
    C["03 · Language Model Development<br/>Transformer Architecture"]
    D["04 · Model Adaptation<br/>LoRA & QLoRA Fine-Tuning"]
    E["05 · Knowledge-Grounded Generation<br/>Retrieval-Augmented Generation"]
    F["06 · Agentic AI & Automation<br/>Tool Integration & Human Oversight"]

    A --> B --> C --> D --> E --> F

    classDef stage fill:#f1f5f9,stroke:#64748b,color:#1e293b,stroke-width:1px;
    class A,B,C,D,E,F stage;
```

This progression connects theoretical understanding with practical implementation, critical evaluation and responsible AI development.

## 3. Laboratory Portfolio

| Lab | Topic | Project or Activity | Documentation |
|---|---|---|---|
| 01 | Traditional Machine Learning | Sentiment Analysis | [View Lab 01](Lab-01-Machine-Learning/README.md) |
| 02 | LLMs in Everyday Life | FocusMate | [View Lab 02](Lab-02-LLM-Everyday-Life/README.md) |
| 03 | Tiny Transformer | StoryForge AI | [View Lab 03](Lab-03-Tiny-Transformer/README.md) |
| 04 | LoRA and QLoRA Fine-Tuning | ByteNova | [View Lab 04](Lab-04-Fine-Tune/README.md) |
| 05 | Retrieval-Augmented Generation | UniGuide AI | [View Lab 05](Lab-05-RAG-Pipeline/README.md) |
| 06 | AI Agents and Automation | Cognivex AI | [View Lab 06](Lab-06-AI-Agents/README.md) |

### Lab 01 - Sentiment Analysis Using Traditional Machine Learning

This laboratory established the foundations of natural language processing through binary sentiment classification using the UCI Sentiment Labelled Sentences dataset.

I implemented four classification pipelines by combining Bag of Words and TF-IDF with Logistic Regression and Linear Support Vector Machines.

The implementation included dataset validation, duplicate removal, text preprocessing, exploratory analysis, stratified splitting, cross-validation and independent test evaluation.

**Key results**

| Metric | Result |
|---|---:|
| Original dataset | 3,000 reviews |
| Cleaned dataset | 2,970 reviews |
| Training samples | 2,376 |
| Test samples | 594 |
| Selected model | TF-IDF + Linear SVM |
| Mean cross-validation macro F1 | 80.67% |
| Selected model test accuracy | 85.02% |
| Selected model test macro F1 | 85.02% |

Although Bag of Words with Logistic Regression achieved a slightly higher test accuracy of 85.19%, TF-IDF with Linear SVM was retained because model selection was based on cross-validation performance rather than the test results.

<p align="center">
  <img src="Lab-01-Machine-Learning/results/lab01_model_comparison.png" alt="Sentiment classification model comparison" width="720">
</p>

The experiment highlighted the importance of preventing data leakage and using appropriate model selection procedures. Incorrect predictions involving contextual negation also demonstrated the limitations of traditional text representations.

**Resources:** [Laboratory report](Lab-01-Machine-Learning/README.md) | [Notebook](Lab-01-Machine-Learning/notebook/Lab01_Sentiment_Analysis.ipynb) | [Experimental results](Lab-01-Machine-Learning/results/)

---

### Lab 02 - LLMs in Everyday Life

#### FocusMate: AI-Powered Student Productivity Concept

FocusMate was developed as a collaborative product design concept addressing distractions and productivity challenges experienced by students.

The proposed system combines mobile application features, computer vision, natural language processing, machine learning, personalised recommendations and an optional LLM-based study assistant.

The activity involved identifying user needs, collaborative brainstorming, system design and consideration of privacy, accessibility, affordability and technical feasibility.

<p align="center">
  <img src="Lab-02-LLM-Everyday-Life/screenshots/focusmate-system-overview.png" alt="FocusMate proposed system overview" width="720">
</p>

An important design consideration was that eye movement and application usage cannot directly establish a student's level of understanding or mental concentration.

FocusMate represents a proposed AI product concept rather than a fully implemented application.

**Resources:** [Laboratory report](Lab-02-LLM-Everyday-Life/README.md) | [Group activity](Lab-02-LLM-Everyday-Life/group-activity/) | [System architecture](Lab-02-LLM-Everyday-Life/screenshots/focusmate-system-architecture.png)

---

### Lab 03 - Developing a Tiny Transformer

#### StoryForge AI: Character-Level Story Generation

In this laboratory, I implemented and trained a small autoregressive Transformer language model using subsets of the TinyStories dataset.

The architecture incorporates token embeddings, positional embeddings, masked multi-head self-attention, feed-forward networks, residual connections and layer normalisation.

Three model versions were developed to investigate model configuration, sequence preparation, training strategies and evaluation protocols. The final revised model was integrated into a Gradio application for interactive story generation.

**Final revised model**

| Metric | Result |
|---|---:|
| Training stories | 15,000 |
| Trainable parameters | 3,271,772 |
| Transformer layers | 4 |
| Attention heads | 8 |
| Context length | 256 |
| Completed epochs | 30 |
| Final validation loss | 0.658917 |
| Final validation perplexity | 1.932699 |
| Training-target coverage | 100% |

<p align="center">
  <img src="Lab-03-Tiny-Transformer/results/revised_training_performance.png" alt="Revised Transformer training and validation performance" width="720">
</p>

The revised model retained all eligible training targets and introduced explicit story-boundary modelling. However, the improved model achieved slightly lower loss under both common test protocols.

The revised model was selected for StoryForge AI because of its sequence coverage and EOS-based generation capabilities rather than claiming that it achieved the best performance under every evaluation condition.

All three saved model checkpoints passed strict loading, vocabulary consistency and inference verification.

**Resources:** [Laboratory report](Lab-03-Tiny-Transformer/README.md) | [Notebook](Lab-03-Tiny-Transformer/notebooks/Lab03_Tiny_Transformer.ipynb) | [Experimental results](Lab-03-Tiny-Transformer/results/) | [Application interface](Lab-03-Tiny-Transformer/results/storyforge_revised_interface.png)

---

### Lab 04 - Parameter-Efficient Fine-Tuning

#### ByteNova: Computer Shop Customer Support Assistant

ByteNova investigates the use of parameter-efficient fine-tuning to adapt a small instruction-tuned language model to a fictional computer shop's customer support requirements.

I prepared a domain-specific dataset containing 120 question-answer pairs across ten categories and conducted two QLoRA experiments using Qwen2.5-0.5B-Instruct with 4-bit NF4 quantisation.

The implementation included group-aware dataset partitioning, supervised fine-tuning, validation-based checkpoint selection, response evaluation and adapter verification.

**Experimental comparison**

| Metric | Original | Experiment 01 | Experiment 02 |
|---|---:|---:|---:|
| Best validation loss | - | 1.5580 | 1.4339 |
| Strict factual accuracy (28 questions) | 7.14% | 10.71% | 14.29% |
| Held-out accuracy (18 questions) | 0.00% | 5.56% | 5.56% |
| Fresh evaluation accuracy (12 questions) | 16.67% | 41.67% | 41.67% |

The response assessments were AI-assisted, with limited personal student review of selected factual correctness scores in the main evaluation. Consequently, the results should not be interpreted as an independent human evaluation.

Both fine-tuned models demonstrated improvements on selected questions, but factual errors, unsupported claims and limited generalisation remained significant concerns.

The experiment demonstrated that lower validation loss does not necessarily translate into reliable factual responses. It also motivated the investigation of retrieval-augmented generation in the following laboratory.

**Resources:** [Laboratory report](Lab-04-Fine-Tune/README.md) | [Notebook](Lab-04-Fine-Tune/notebooks/Lab04_ByteNova_Fine_Tuning.ipynb) | [Final evaluation](Lab-04-Fine-Tune/results/evaluation/reviewed/final_model_metrics.csv) | [Fresh evaluation](Lab-04-Fine-Tune/results/fresh_evaluation/fresh_model_metrics.csv)

---

### Lab 05 - Retrieval-Augmented Generation

#### UniGuide AI: Intelligent University Knowledge Assistant

UniGuide AI is a locally executed RAG application designed to answer university-related questions using information retrieved from university PDF documents.

The system integrates Llama 3.2 3B, Qwen3 embeddings, LangChain, ChromaDB and Streamlit.

The implementation includes document ingestion, metadata-aware chunking, semantic retrieval, evidence-grounded generation, source references, abstention, document management and response logging.

The original pipeline was compared with alternative generation approaches using a 20-question development benchmark. A separate eight-question held-out evaluation was subsequently conducted.

**Evaluation summary**

| Metric | Development | Held-out |
|---|---:|---:|
| Evaluation questions | 20 | 8 |
| Retrieval page recall | 100.00% | 100.00% |
| Citation page recall | 68.75% | 91.67% |
| Abstention decision accuracy | 75.00% | 100.00% |
| Unsupported question rejection | 100.00% | 100.00% |
| Mean factual correctness | 64.58% | 100.00% |
| Mean response time | 1.66 s | 1.53 s |

<p align="center">
  <img src="Lab-05-RAG-Pipeline/results/figures/03_rag_approach_comparison.png" alt="Comparison of original and structured RAG approaches" width="720">
</p>

The original pipeline was retained because the alternative generation approaches did not consistently improve aggregate development results.

Although the held-out evaluation achieved strong results, its small sample size, shared source documents and lack of independent assessment limit the conclusions that can be drawn. A citation mismatch also demonstrated that factual correctness and citation reliability must be evaluated separately.

**Resources:** [Laboratory report](Lab-05-RAG-Pipeline/README.md) | [Notebook](Lab-05-RAG-Pipeline/notebooks/Lab05_RAG_Pipeline.ipynb) | [System architecture](Lab-05-RAG-Pipeline/docs/system_architecture.md) | [Evaluation results](Lab-05-RAG-Pipeline/results/evaluation/)

---

### Lab 06 - AI Agents and Workflow Automation

#### Cognivex AI: Intelligent University Assistant

Cognivex AI extends language model capabilities through tool calling, persistent memory, document retrieval and external service integration.

The project was developed progressively using Python-based agents and an n8n automation workflow supported by a locally executed Ollama language model.

| Component | Implementation |
|---|---|
| Part A | Calculator and multi-tool agents, including Windows desktop automation |
| Part B | SQLite-based persistent conversation memory |
| Part C | Integration with the Lab 05 university RAG pipeline |
| Part D | Google Calendar retrieval, availability checking and approved event creation |
| Part E | n8n workflow automation and Google Workspace integration |

The final n8n workflow contains 14 nodes and demonstrates calendar operations, student record retrieval and updates, document creation and email notifications.

Human approval was incorporated before selected external actions, while the Python calendar implementation includes explicit conflict checking.

The Python and n8n components were evaluated through separate demonstrations. The final n8n workflow does not directly integrate the Python RAG pipeline or its explicit calendar conflict-checking logic.

This laboratory demonstrated that reliable agent development requires more than connecting a language model to tools. Input validation, appropriate permissions, memory management, error handling and human oversight are equally important.

**Resources:** [Laboratory report](Lab-06-AI-Agents/README.md) | [Final exercise](Lab-06-AI-Agents/docs/final_exercise.md) | [Workflow exports](Lab-06-AI-Agents/workflows/) | [Verification results](Lab-06-AI-Agents/results/)

## 4. Technical Competencies

The practical activities provided experience across several areas of machine learning and generative AI development.

| Area | Practical competencies | Laboratory |
|---|---|---|
| Data preparation | Dataset validation, preprocessing, duplicate detection and partitioning | 01, 03, 04 |
| Traditional NLP | Bag of Words, TF-IDF and sentiment classification | 01 |
| AI product design | User-centred design, system architecture and feasibility analysis | 02 |
| Deep learning | Causal attention, Transformer architecture and autoregressive generation | 03 |
| Model adaptation | LoRA, QLoRA, quantisation and supervised fine-tuning | 04 |
| Knowledge retrieval | Document processing, embeddings, vector databases and semantic search | 05, 06 |
| AI application development | Gradio, Streamlit and local model integration | 03, 05 |
| Agent development | Tool calling, persistent memory and external API integration | 06 |
| Workflow automation | Docker, n8n and Google Workspace integration | 06 |
| Experimental evaluation | Cross-validation, loss, perplexity, factual correctness and functional testing | 01, 03, 04, 05, 06 |

## 5. Critical Evaluation Across the Portfolio

Several important observations emerged across the laboratory activities.

### Evaluation and Model Selection

The sentiment classification experiments demonstrated the importance of selecting models using validation performance rather than the highest observed test accuracy. The Transformer experiments further showed how differences in evaluation protocols can influence the interpretation of model performance.

### Fine-Tuning and Factual Reliability

The ByteNova experiments demonstrated that successful fine-tuning and reduced validation loss do not guarantee reliable factual knowledge. Limited generalisation and unsupported claims remained important challenges despite improvements on selected questions.

### Retrieval and Answer Generation

UniGuide AI demonstrated that successful retrieval does not necessarily lead to complete, correct or appropriately cited answers. Retrieval quality, generation quality and citation reliability therefore require separate evaluation.

### Agent Reliability and Human Oversight

Cognivex AI highlighted the additional risks introduced when language models interact with external tools and services. Approval mechanisms, validation and restricted permissions are necessary safeguards, but they do not eliminate every possible failure.

Together, these observations demonstrate the importance of evaluating AI systems according to their intended tasks, available evidence and practical limitations rather than relying on a single performance measure.

## 6. Technologies and Development Environment

| Category | Technologies |
|---|---|
| Programming | Python, PowerShell |
| Development | Jupyter Notebook, Visual Studio Code |
| Data analysis | Pandas, NumPy |
| Visualisation | Matplotlib, Seaborn |
| Machine learning | Scikit-learn |
| Deep learning | PyTorch, CUDA |
| Language models | Hugging Face Transformers, Qwen2.5, Llama 3.2 |
| Fine-tuning | PEFT, TRL, BitsAndBytes, Accelerate |
| Retrieval | LangChain, Qwen3 Embeddings, ChromaDB |
| Application interfaces | Gradio, Streamlit |
| Agent tools | SQLite, PyAutoGUI, PyGetWindow |
| Automation | Docker, n8n, Google Workspace APIs |
| Version control | Git, GitHub |

GPU-based model training and fine-tuning were conducted using an NVIDIA RTX 4060 Laptop GPU. Dedicated Python environments were used to manage laboratory-specific dependencies.

## 7. Repository Organisation

```text
LLM-Practical-Portfolio/
|
|-- README.md
|-- Final-Reflection.md
|
|-- Lab-01-Machine-Learning/
|-- Lab-02-LLM-Everyday-Life/
|-- Lab-03-Tiny-Transformer/
|-- Lab-04-Fine-Tune/
|-- Lab-05-RAG-Pipeline/
|-- Lab-06-AI-Agents/
|
|-- requirements/
`-- .gitignore
```

Each laboratory contains its own README and relevant implementation materials. Depending on the activity, these include notebooks, source code, datasets, saved models, experimental results, screenshots and supporting documentation.

## 8. Reproducibility

The repository can be cloned using:

```bash
git clone https://github.com/Nipuni7/LLM-Practical-Portfolio.git
cd LLM-Practical-Portfolio
```

Each laboratory README provides the relevant environment requirements, execution instructions and supporting evidence.

Separate environments are recommended because the laboratory activities use different Python versions and dependencies.

The saved experimental results document the completed work. Re-running training or generation experiments may produce different results because of model configuration, hardware, sampling and software dependencies.

Fresh installation and complete end-to-end reproduction have not been independently verified for every laboratory.

## 9. Responsible AI and Professional Practice

Responsible AI considerations were incorporated throughout the practical activities.

These included reducing data leakage, recognising potential evaluation bias, documenting model limitations, distinguishing proposed features from implemented functionality, protecting private configuration and introducing human approval for selected external actions.

The laboratory applications remain experimental prototypes. Their results do not establish production-level reliability, security or generalisation.

Further independent evaluation, privacy review and deployment-specific safeguards would be necessary before using these systems in real-world settings.

## 10. Final Reflection

The practical activities provided experience in the complete development process of machine learning and generative AI systems, from dataset preparation and model training to application development, evaluation and responsible use.

My overall learning outcomes, technical challenges, critical observations and future development priorities are discussed in the [Final Individual Reflection](Final-Reflection.md).

---

**PUSL3205 - Large Language Models and Generative AI**

*Individual Practical Portfolio*