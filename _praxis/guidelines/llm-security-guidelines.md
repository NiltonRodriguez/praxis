Based on the official OWASP Top 10 for LLM Applications 2025 document, here is a structured summary designed as security guidelines for Generative AI systems in software development.

## §1.1: **LLM01: Prompt Injection**

**Threat Context:** Occurs when manipulated inputs alter LLM behavior in unintended ways, including both direct injections (malicious user) and indirect injections (compromised external content).

**Risk:** Sensitive information disclosure, unauthorized access to functions, arbitrary command execution, manipulation of critical decision-making processes.

**Vulnerability Types:**
- Direct injection: user prompt directly modifies model behavior
- Indirect injection: external content (websites, files) influences behavior
- Multimodal attacks: hidden instructions in images accompanying benign text

**Prevention and Mitigation:**
- Restrict model behavior through specific system prompt instructions
- Define and validate expected output formats with deterministic code
- Implement input and output filtering with RAG Triad evaluation (relevance, grounding)
- Apply privilege control and principle of least privilege
- Require human approval for high-risk actions
- Segregate and clearly identify external content
- Conduct regular adversarial testing

## §1.2: **LLM02: Sensitive Information Disclosure**

**Threat Context:** LLMs can expose sensitive data (PII, financial information, trade secrets, security credentials) through their outputs.

**Risk:** Unauthorized data access, privacy violations, intellectual property loss, legal consequences, and reputational damage.

**Vulnerability Types:**
- PII leakage during interactions
- Exposure of proprietary algorithms through inadequate configuration
- Disclosure of confidential business data
- Model inversion attacks to extract training data

**Prevention and Mitigation:**
- Implement data sanitization before training (masking, cleansing)
- Apply strict access controls based on least privilege
- Use federated learning to train with decentralized data
- Incorporate differential privacy (add noise to data/outputs)
- Educate users on secure usage and transparent data policies
- Protect system configurations to prevent exposure
- Implement homomorphic encryption and tokenization/redaction

## §1.3: **LLM03: Supply Chain Vulnerabilities**

**Threat Context:** The LLM supply chain is susceptible to vulnerabilities affecting integrity of training data, models, and deployment platforms.

**Risk:** Introduction of biases, backdoors, security breaches, system failures, compromise of downstream applications.

**Vulnerability Types:**
- Outdated or vulnerable third-party packages
- Unmanaged licensing risks
- Vulnerable pre-trained models with biases or hidden backdoors
- Weak model provenance
- Vulnerable LoRA adapters
- Exploits in collaborative development processes
- Vulnerabilities in on-device models
- Unclear privacy policies and T&C

**Prevention and Mitigation:**
- Carefully audit vendors and data sources, verify T&C
- Maintain updated and signed SBOM (Software Bill of Materials)
- Apply vulnerability scanning and patch management
- Implement comprehensive AI Red Teaming when selecting models
- Use only models from verifiable sources with integrity checks
- Monitor collaborative environments with strict audits
- Apply anomaly detection and adversarial robustness testing
- Encrypt edge-deployed models with integrity verification

## §1.4: **LLM04: Data and Model Poisoning**

**Threat Context:** Manipulation of pre-training data, fine-tuning, or embeddings to introduce vulnerabilities, backdoors, or biases into the model.

**Risk:** Compromise of security, accuracy, or ethical behavior; generation of biased or malicious outputs; performance degradation.

**Vulnerability Types:**
- Injection of malicious data into training datasets
- Manipulation of fine-tuning processes
- Insertion of adversarial examples in training data
- Backdoor attacks that trigger specific behaviors

**Prevention and Mitigation:**
- Rigorously verify training data sources
- Implement anomaly detection techniques
- Apply adversarial robustness training
- Use secure MLOps pipelines with data and model tracking
- Implement sandboxing and isolation techniques
- Conduct regular adversarial testing and data validation

## §1.5: **LLM05: Improper Output Handling**

**Threat Context:** Insufficient validation, sanitization, and handling of LLM-generated outputs before passing them to downstream systems.

**Risk:** Cross-Site Scripting (XSS), Cross-Site Request Forgery (CSRF), Server-Side Request Forgery (SSRF), privilege escalation, remote code execution.


**Vulnerability Types:**
- Model outputs interpreted as executable code
- Malicious script injection in responses
- Exposure to incorrect or dangerous information
- System commands executed from LLM outputs

**Prevention and Mitigation:**
- Treat model as untrusted user applying Zero Trust approach
- Apply input validation to model responses toward backend functions
- Follow OWASP ASVS for effective validation and sanitization
- Encode model outputs before sending to users
- Implement content filters and output analysis

## §1.6: **LLM06: Excessive Agency**

**Threat Context:** Granting excessive autonomy or uncontrolled permissions to LLMs to execute actions, especially in agentic architectures.

**Risk:** Execution of unwanted or dangerous actions, compromise of interconnected systems, significant collateral damage, erosion of trust.

**Vulnerability Types:**
- Excessive permissions in LLM plugins/tools
- Excessive functionality implemented in plugins
- Excessive autonomy without human oversight
- Lack of validation for critical actions


**Prevention and Mitigation:**
- Limit plugins/tools that LLM agents can invoke
- Restrict functions to minimum necessary
- Avoid open-ended functionalities (e.g., executing arbitrary shell commands)
- Implement human-in-the-loop approval for high-impact actions
- Apply granular and context-specific authorization
- Log and monitor LLM agent activity
- Establish rate limits on automated actions

## §1.7: **LLM07: System Prompt Leakage**

**Threat Context:** Attackers can extract the system prompt containing sensitive instructions, business logic, or system configurations.

**Risk:** Intellectual property exposure, security measure disclosure, facilitation of more sophisticated attacks, loss of competitive advantage.

**Vulnerability Types:**
- System prompts containing sensitive information or secrets
- Lack of separation between system instructions and sensitive data
- Excessive reliance on system prompts for behavior control

**Prevention and Mitigation:**
- Separate sensitive data from system prompts
- Avoid relying on system prompts for strict behavior control
- Implement output filters to prevent system prompt disclosure
- Use obfuscation techniques for critical information
- Monitor prompt extraction attempts
- Assume system prompts will eventually be known

## §1.8: **LLM08: Vector and Embedding Weaknesses**

**Threat Context:** Vulnerabilities in RAG (Retrieval-Augmented Generation) systems and vector databases that can be exploited to manipulate information retrieval.

**Risk:** Incorrect information retrieval, context manipulation, knowledge base poisoning, semantic injection attacks.

**Vulnerability Types:**
- Manipulated embeddings in vector databases
- Indirect injection attacks via RAG documents
- Cross-context information leakage
- Lack of access control in vector retrieval

**Prevention and Mitigation:**
- Implement validation and sanitization of documents before embedding
- Apply access controls on vector databases
- Monitor anomalies in retrieval patterns
- Segregate sensitive information in different vector spaces
- Implement relevance filters and source verification
- Use re-ranking techniques to validate retrievals

## §1.9: **LLM09: Misinformation**

**Threat Context:** LLMs can generate false, inaccurate, or fabricated content (hallucinations) presented as factual.

**Risk:** Incorrect decisions based on false information, reputational damage, legal implications, erosion of trust, spread of misinformation.

**Vulnerability Types:**
- Hallucinations: generation of invented facts
- Outdated information from training dataset
- Lack of grounding in verifiable sources
- Biases influencing information accuracy

**Prevention and Mitigation:**
- Implement RAG techniques with verifiable and updated sources
- Require source citation in model responses
- Use cross-verification and fact-checking techniques
- Implement disclaimers about model limitations
- Establish human review for critical content
- Adjust temperature and parameters for more deterministic responses
- Train users on limitations and need for verification

## §1.10: **LLM10: Unbounded Consumption**

**Threat Context:** Resource-intensive operations can overload the system, causing denial of service and excessive costs.

**Risk:** Service degradation, operational disruptions, unforeseen financial costs, resource exhaustion, impact on legitimate users.

**Vulnerability Types:**
- Excessively long or complex prompts
- High-frequency inference without limits
- Queries generating extensive outputs
- Recursive or looping operations
- Targeted denial-of-service attacks

**Prevention and Mitigation:**
- Implement strict input size validation
- Limit exposure of logits and logprobs in API responses
- Apply rate limiting and quotas per user/origin
- Continuously manage resource allocation
- Implement timeouts and throttling for intensive tasks
- Use sandboxing techniques to limit resource access
- Implement comprehensive monitoring and anomaly detection
- Apply watermarking to detect unauthorized use
- Design graceful degradation under heavy load
- Train models for adversarial robustness against extraction

This summary provides essential security guidelines that must be integrated into the design, development, and deployment of Generative AI systems, ensuring a robust security posture from architecture through operations.
