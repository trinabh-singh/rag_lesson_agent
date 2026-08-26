# Reference knowledge: Introduction to RAG

Use these facts as the grounding source for the lesson and evaluator.

- RAG stands for Retrieval-Augmented Generation.
- RAG combines information retrieval with a generative language model.
- A typical RAG flow is: user question → retrieve relevant information → put the retrieved information into the model's context → generate an answer.
- Retrieval can use keyword search, vector/semantic search, or a hybrid approach.
- Vector search represents text as numerical vectors so semantically similar text can be found even when the exact words differ.
- RAG is useful when answers should use external or changing information that is not reliably contained in the model's training data.
- Retrieved context can help reduce unsupported answers, but RAG does not guarantee that every answer is correct.
- A basic RAG system often has a document ingestion step where documents are split into chunks and indexed for later retrieval.
- At query time, relevant chunks are retrieved and supplied to the language model as context.
- RAG is different from fine-tuning: RAG supplies information at inference time, while fine-tuning changes model parameters using training examples.
- RAG has limitations including poor retrieval, irrelevant context, missing source information, context limits, and incorrect generation.
