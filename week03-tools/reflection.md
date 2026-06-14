
## REFLECTION

1#.  Which Week 2 failures became trivial with tools? Were any still hard?
The greatest improvement was in arithmetic and counting questions. In Week 2 the model had difficulkty in big calculations and counting letters correctly, as it could only rely on reasoning. With adding additional tools these problems became very easer to solve. The calculator tool correctly solved math expressions.The count_letters tool correctly counted characters in words such as strawberry and mississippi.
Questions about the current date and real-world information also became easier, becoz the agent could use dedicated tools instead of just guessing . The only thing that still needed some thinking was what tool to use and in what order when a question had multiple steps. Most of the previous failures have been fixed by these tools.

2#. In your stress tests, what was the most surprising agent behavior, good or bad?
I think the most surprising is how efficiently agent picked the correct required tool, even when it wasn't asked what to do. During the stress test it was able to switch between calculations, letter counting, population searching and date retrieve withot any guidance. It felt more like a problem solving assistant rather than just a chatbot.
I also noticed that the agent sometimes gave more explanations than it doesn't needed to. The answers were correct but sometimes added extra details not specifically required.

3#. How many tool calls did the longest query take? What does that imply about cost in production?
The longest query made by three tool calls. This was because the agent had to pull in data from different places to put together the final answer. Each tools call represented another interaction in the reasoning process.
In a production setting this would add to both response time and cost as each additional step consumes more tokens and processing. This taught me the importance of building efficient tools and encouraging the agent to use only the tools needed to scale try to make less calls is ideal.

4#. Looking at your DEFAULT_SYSTEM prompt, what would you change to improve agent behavior?
I will use the instructions for the prompt to keep answers short and precise. Only required when user requwsted. I also encourage agent to choose simplest tool possible to avoid unnecesary calls.This can improve response time and less cost.

5#. Pick one of your tools. If you were to add a SECOND tool that complements it, what would it be?
I would most likely be choosing calcualtor tool beocz it was used frequently in lab. As a sceond tool , i would choose unit conversion tool(temperature,distance,currencies) as it compliments the calcualtor tool. Most of real issues require calcualtions and conversions, so combining both would be useful as well as practical.