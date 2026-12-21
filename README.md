# Demetrius Leonardo

**Senior Software Engineer** · Backend & Full Stack · Ceará, Brazil

<picture>
  <source media="(max-width: 680px) and (prefers-color-scheme: dark)" srcset="./assets/svg/terminal-compact-dark.svg">
  <source media="(max-width: 680px)" srcset="./assets/svg/terminal-compact-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/svg/terminal-dark.svg">
  <img width="100%" src="./assets/svg/terminal-light.svg" alt="An ASCII rendering of my illustrated GitHub avatar alongside my engineering focus, Linux workspace and public repository totals. A text version follows in GitHub activity.">
</picture>

I build backend services and the web applications that use them. My work centers on distributed systems, event-driven processing, authentication and APIs. I care about what happens when a message arrives twice, a dependency goes offline or a transaction fails halfway through.

I’m deepening my work in cloud security and DevSecOps, and studying how to evaluate AI systems before integrating them into applications.

[Selected projects](#selected-projects) · [Engineering](#engineering) · [Technology](#technology) · [Activity](#github-activity) · [Connect](#connect)

## Selected projects

> ### [Video encoding worker](https://github.com/demetriusvasconcelosdev/video-encoding)
>
> **Go · RabbitMQ · Google Cloud Storage · MPEG-DASH**
>
> Video transcoding can outlast an HTTP request. A worker takes jobs from a queue, packages the output, and routes failures to a dead-letter exchange for investigation.
>
> *Service implementation*
>
> [Architecture and local setup](https://github.com/demetriusvasconcelosdev/video-encoding#readme)

> ### [Survey API](https://github.com/demetriusvasconcelosdev/clean-node-api)
>
> **TypeScript · Node.js · REST · GraphQL · MongoDB**
>
> A survey needs consistent access rules across two API styles. Both interfaces call the same use cases, with separate adapters for authentication and persistence.
>
> *Architecture study*
>
> [API and test guide](https://github.com/demetriusvasconcelosdev/clean-node-api#readme)

> ### [Transfer simulator](https://github.com/demetriusvasconcelosdev/go-bank)
>
> **Go · PostgreSQL · HTTP**
>
> A debit must roll back if the destination account cannot receive the funds. The service validates commands before executing both balance updates in one transaction.
>
> *Local simulation with fictitious accounts*
>
> [Transaction adapter](https://github.com/demetriusvasconcelosdev/go-bank/tree/main/internal/postgres)

> ### [AI-assisted publishing](https://github.com/demetriusvasconcelosdev/ai-blog-api)
>
> **Node.js · PostgreSQL · Ollama**
>
> A generated draft needs human review. An editorial service keeps generation separate from approval, and a conditional database update prevents a draft from skipping review.
>
> *Local prototype*
>
> [Run in demo mode](https://github.com/demetriusvasconcelosdev/ai-blog-api#readme)

## Engineering

**Software engineering and system design**  
I put business rules behind small interfaces, so I can test decisions independently of a database, a message broker or a web framework.

**Backend and full-stack development**  
I design APIs and build the interfaces that consume them. I pay particular attention to input validation, accessible forms and recovery when a request fails.

**Distributed systems and reliability**  
I use transactions for changes that must succeed together and queues for work that can finish later. I’m interested in observability that helps an engineer follow a failure across service boundaries.

**Cloud, DevOps and DevSecOps**  
I use infrastructure as code and CI checks to make deployments repeatable. My current security focus is limiting what applications and automation can access.

**Cybersecurity and AI engineering**  
I’m studying identity boundaries, secure model integration and evaluation. I’m particularly interested in deciding when a person needs to review a model’s output.

## Technology

Examples from my public projects, development environment and current studies.

| Area | Tools and practice |
| --- | --- |
| <img src="./assets/icons/typescript.svg" width="20" alt=""> Languages | Java, Kotlin, TypeScript, Go, JavaScript, Python |
| <img src="./assets/icons/spring.svg" width="20" alt=""> Backend | Spring Boot, Node.js, REST APIs, GraphQL, microservices |
| <img src="./assets/icons/react.svg" width="20" alt=""> Frontend | React, Next.js, Angular, HTML5, CSS, web accessibility |
| <img src="./assets/icons/postgresql.svg" width="20" alt=""> Databases | PostgreSQL, MongoDB, Redis, SQLite |
| <img src="./assets/icons/rabbitmq.svg" width="20" alt=""> Messaging | RabbitMQ, event-driven workers, failure handling |
| <img src="./assets/icons/docker.svg" width="20" alt=""> Cloud and delivery | AWS, Docker, Terraform, Linux, GitHub Actions |
| <img src="./assets/icons/oauth.svg" width="20" alt=""> Security | API authorization, JWT, secure development, least privilege |
| <img src="./assets/icons/python.svg" width="20" alt=""> AI projects | Python, data analysis, machine learning, local language models |
| <img src="./assets/icons/grafana.svg" width="20" alt=""> Observability | Health checks, structured logs, incident analysis |
| <img src="./assets/icons/playwright.svg" width="20" alt=""> Quality | TDD, unit and integration tests, Playwright, concurrency testing |
| <img src="./assets/icons/neovim.svg" width="20" alt=""> Workspace | Arch Linux, Hyprland, Zsh, Neovim, VS Code |

<details>
<summary><strong>Specialization and further study</strong></summary>

These are topics I’m exploring or plan to explore. The project links above show what I’ve implemented publicly.

- **Backend and architecture** · Spring WebFlux, NestJS, distributed systems, domain-driven design, SOLID, design patterns, clean and hexagonal architecture.
- **Frontend** · Vue.js, micro frontends, Module Federation, design systems, Storybook and accessibility testing.
- **Cloud and delivery** · Kubernetes, cloud architecture, GitLab CI/CD, infrastructure automation and delivery pipelines.
- **Data and messaging** · MySQL, Apache Kafka, Amazon SQS, Amazon SNS, event streaming and database performance.
- **Cybersecurity** · Application and cloud security, IAM, OAuth 2.0, OpenID Connect, Keycloak, MFA, one-time passwords, OWASP and security automation.
- **AI engineering** · FastAPI, Pydantic, OpenAI API, LLMs, AI agents, retrieval-augmented generation (RAG), embeddings, vector databases, data science, MLOps and evaluation.
- **Observability and reliability** · OpenTelemetry, Prometheus, Grafana, Datadog, AWS CloudWatch, distributed tracing, monitoring, alerting, scalability and high availability.
- **Quality** · Code review, end-to-end testing, performance engineering and load testing.

</details>

## GitHub activity

<picture>
  <source media="(max-width: 680px) and (prefers-color-scheme: dark)" srcset="./assets/svg/activity-compact-dark.svg">
  <source media="(max-width: 680px)" srcset="./assets/svg/activity-compact-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/svg/activity-dark.svg">
  <img width="100%" src="./assets/svg/activity-light.svg" alt="Public GitHub activity, contribution streaks and language share. Exact figures and a daily breakdown are linked below.">
</picture>

[Text version and daily counts](assets/activity.md) · [How I calculate these numbers](CONTRIBUTING.md#metrics)

These totals include learning projects, one-file commits and generated files. They describe repository activity.

## Education and certifications

**Currently studying** · AI engineering, data science and machine learning, cloud-native architecture, cybersecurity and information security.

<details>
<summary>Learning roadmap</summary>

- **Computer science and software engineering** · Algorithms, system design and Java.
- **Cloud computing** · Kubernetes workloads, operations and deployment strategies.
- **Cybersecurity and governance** · Identity, security controls and risk.
- **Data science** · Model evaluation, reproducibility and monitoring.

This is a self-directed study plan. I list formal degrees and certifications only with a verifiable credential.

</details>

## Beyond code

My interests outside software include Brazilian Jiu-Jitsu and basketball. Mathematics and physics keep me curious, particularly when they connect to a problem in AI or cybersecurity.

## Connect

[GitHub profile](https://github.com/demetriusvasconcelosdev) · [Public repositories](https://github.com/demetriusvasconcelosdev?tab=repositories) · [Suggest a profile improvement](https://github.com/demetriusvasconcelosdev/demetriusvasconcelosdev/issues/new)

I speak Portuguese and English.
