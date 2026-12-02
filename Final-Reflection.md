# Final Individual Reflection

**Module:** PUSL3205 - Large Language Models and Generative AI  
**Assessment:** P1 - Individual Practical Portfolio  
**Student:** P G N Theekshana  
**Student ID:** 10965309  
**Academic Year:** 2026/2027  

## 1. Overall Learning Experience

Completing the six laboratory activities helped me develop a practical understanding of machine learning, large language models and generative AI systems. The module provided a gradual progression from traditional text classification to transformer development, parameter-efficient fine-tuning, retrieval-augmented generation and AI agent development.

One of the most valuable aspects of this experience was learning to investigate why a system behaves in a particular way rather than simply focusing on whether it produces an output. The experiments helped me recognise the importance of data quality, appropriate evaluation methods, reproducibility and responsible AI development.

## 2. Learning Across the Laboratory Activities

### Lab 01 - Traditional Machine Learning

The sentiment analysis practical strengthened my understanding of text preprocessing, feature extraction and classification. Removing duplicate reviews before dataset splitting and fitting vectorisers using training data helped me understand how data leakage can affect evaluation.

Although Bag of Words with Logistic Regression achieved the highest observed test accuracy, I retained TF-IDF with Linear SVM because it performed best during cross-validation. This taught me the importance of separating model selection from final test evaluation.

### Lab 02 - LLMs in Everyday Life

Developing the FocusMate concept through group discussion helped me approach AI development from a user-centred perspective. Instead of selecting technologies first, the activity encouraged me to identify a practical problem and consider suitable technical solutions.

I also recognised that behavioural indicators, such as eye movement and application usage, cannot directly establish a person's mental concentration. This highlighted the importance of realistic design assumptions, privacy and accessibility.

### Lab 03 - Tiny Transformer Language Model

Developing StoryForge AI provided practical experience with causal attention, embeddings, autoregressive generation and model training.

One of the most important challenges involved sequence preparation. The revised implementation retained eligible training targets that were previously discarded and introduced explicit story-boundary tokens.

The evaluation experiments also demonstrated that model comparisons depend on the testing protocol. Although the revised model supported improved sequence coverage and story termination, it did not achieve the lowest loss under every evaluation condition. This helped me understand the importance of selecting a model according to its intended application.

### Lab 04 - Parameter-Efficient Fine-Tuning

The ByteNova experiments introduced me to QLoRA, model quantisation, supervised fine-tuning and adapter-based model adaptation.

A significant observation was that lower validation loss did not necessarily produce more factually reliable responses. Both fine-tuned models continued to generate unsupported information and demonstrated limited generalisation to held-out questions.

The response assessment process also showed how scoring revisions and limited independent review can influence reported performance. In future evaluations, I would prioritise consistent assessment criteria and independent human review.

### Lab 05 - Retrieval-Augmented Generation

Developing UniGuide AI helped me understand how external knowledge can support language model responses without modifying the model's parameters.

The evaluation demonstrated that retrieving relevant information does not guarantee a correct or appropriately cited answer. Even when the expected source pages were retrieved, the model sometimes produced incomplete answers or incorrect citations.

Comparing alternative generation approaches taught me that additional complexity does not necessarily improve overall performance. I retained the original pipeline based on the available development evidence rather than assuming that a more structured approach would always be better.

### Lab 06 - AI Agents and Workflow Automation

Cognivex AI extended my understanding of language models through tool calling, persistent memory, document retrieval and external service integration.

Developing Python agents and n8n workflows demonstrated the challenges involved in connecting language models to real actions. Tool selection, input validation, calendar conflicts and approval mechanisms required careful consideration.

I learned that successful individual component demonstrations do not establish complete end-to-end system reliability. Further integration and testing would be necessary before deploying such an assistant in a real university environment.

## 3. Technical Challenges and Problem-Solving

Throughout the module, I encountered challenges involving dependency compatibility, GPU-based training, dataset preparation, model behaviour and external service configuration.

Managing separate Python environments helped reduce dependency conflicts between laboratory activities. Saving experimental results, model configurations and supporting evidence also made it easier to investigate problems and review previous decisions.

These experiences strengthened my ability to approach technical problems systematically through inspection, testing and verification.

## 4. Critical Understanding and Responsible AI

The practical activities changed my understanding of what makes an AI system reliable.

Classification accuracy, validation loss, perplexity, retrieval recall and successful tool execution measure different aspects of system behaviour. None of these measures alone establishes overall reliability.

The module also highlighted the importance of protecting private information, acknowledging uncertainty, documenting evaluation limitations and maintaining human oversight when AI systems interact with external services.

I recognise that the applications developed during these laboratories remain experimental prototypes rather than production-ready systems.

## 5. Future Development

Based on the limitations identified throughout the portfolio, my future development priorities include:

- Conducting controlled experiments with larger and more independent evaluation datasets.
- Improving reproducibility through clean-environment installation and complete execution testing.
- Applying independent human assessment to generated responses.
- Investigating stronger citation verification and evidence-grounding techniques.
- Improving agent tool selection, permission management and failure handling.
- Conducting further privacy and security assessments before real-world deployment.

These improvements would help strengthen both the technical quality and reliability of future AI applications.

## 6. Conclusion

This module provided practical experience across several stages of AI development, from preparing textual datasets to training language models and integrating them with external tools.

My most important learning outcome was recognising that successful implementation is not sufficient on its own. Reliable AI development requires appropriate evaluation, transparent reporting, critical analysis and an understanding of the limitations of the underlying methods.

The knowledge and experience gained through these laboratory activities provide a foundation for my continued development in data science, machine learning and generative AI.

---

[Return to the main portfolio](README.md)