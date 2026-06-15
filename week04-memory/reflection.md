##Reflection

Q7. Which of the five demo queries benefited most from memory retrieval? Why?
Memory retrieval was most beneficial for Query 1, Query 3 and Query 5. Query 1 was about the ReAct paper. The memory retrieval was helpful as the agent found the document stored about Yao et al. and used it to answer the year of publication and key contributions. Query 3 was also improved, the agent found information about BERT and GPT-3, which helped to compare their architecture and training approach. Query 5 did a good job, since it was about prompting techniques and the agent found related papers like Chain-of-Thought, Self-Consistency and ReAct.

Q8. Did any query see incorrect or unhelpful retrieval? What was retrieved and why was it irrelevant?

I did not find any large retrieval errors in my final demo output. The agent used memory for research questions and did not use memory for simple general or coding questions. Query 2 the capital of France, did not call up memory because it was common knowledge. Query 4 was to write a Python function to read a JSON file, this also did not use memory which was correct as the stored research documents were not needed. However, broad queries can still retrieve partially related documents, therefore retrieval quality still depends on query specificity.

Q9. Did the agent always call recall_memory when it should have? Did it ever miss an obvious case?
In my test tthe agent mostly called recall_memory when it should needed. It used memory for questions about ReAct, BERT, GPT-3 and prompting. It was fitting that it did not call up the memory of the capital of France or the Python JSON function. I didn’t see the agent miss an obvious memory case. In general, the tool usage seemed reasonable, as the agent used retrieval only when the stored documents would improve the answer.

Q10. How did cross-session persistence feel in Part 4? Did the agent correctly recall the fact on restart?
Cross-session persistence worked well. I first asked the agent to remember the user’s name and specialization. The agent then saved the name as Alex and the specialization as NLP research. After restarting the script and asking, “What do you know about me?”, the agent correctly recalled both facts. This confirmed that the information was saved to disk and loaded again in the next session.

Q11. For a production research assistant, what would you add to improve retrieval quality?
For a production research assistant, I would improve retrieval quality by adding better chunking, re-ranking, and query rewriting. Chunking would break long documents into smaller focused sections, making retrieval more accurate. Re-ranking would help sort the best results after the first search. Query rewriting would improve vague or unclear questions before searching memory. I would also add confidence thresholds and clearer source citations so that the assistant only uses memory when the retrieved information is actually relevant or required.