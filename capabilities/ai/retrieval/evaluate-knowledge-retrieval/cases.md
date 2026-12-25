# Cases: Evaluate knowledge retrieval (RAG)

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| The result changes when reordering the collections | A defect in the fusion |
| Recall rises when doubling k | Also looks at the context sent and the final answer |
| The question has no answer in the corpus | It must stay silent, not return the least bad |
