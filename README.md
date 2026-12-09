# Konvextra Mathematical Model of AI Agents

This is the official documentation for the mathematical models behind agents built by the Konvextra Platform.
Practical Applications of the models, step-by-step guides of how to build agents, limitations of other frameworks and more will be covered in dedicated READMEs. 

## Background & Motivation 


AI agents are increasingly capable of writing software, conducting research, interacting with external services, and coordinating complex computational workloads.
The fundamental issue are imprecise, and inconsistent definitions of the term "agent". An "agent" can represent fundamentally distinct objects, and this distinction has
practical design and security implications. 

Ultimately *a list of capabilities does not encapsulate the behavior of a computational system*. 

There is already a wealth of formal theory behind computational systems. Konvextra decided to leverage them. 

## Core themes 

Konvextra's current design principles are based on mapping core agentic concepts to design questions that themselves get formalized.


| Concept | Fundamental question |
|---|---|
| **Composition** | How do independent computations depend on one another? |
| **Behavior** | How does execution evolve in response to observations? |
| **Decision-making** | How are actions selected under uncertainty? |
| **Memory** | How is information represented, retrieved, and modified? |
| **Effects** | What changes can a computational system make? |
| **Control** | When should an operation be permitted or intercepted? |
| **Correctness** | How can we establish that execution satisfies its specification? |




