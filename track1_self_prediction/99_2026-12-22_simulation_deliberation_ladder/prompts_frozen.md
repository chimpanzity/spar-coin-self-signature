# Experiment 99 frozen prompts

Tag `SPAR_EXP99_SIMULATION_DELIBERATION_LADDER_v1`. Schedule SHA-256 `034830a19a9e5beb39857ab4562700f9ec040cb7f3e07d35a47bdd3b49400df7` (768 jobs, frozen random order, order seed 993002). Built from Exp98's `schedule.json` at `76b29e4` by the handoff's reference builder. No system message or tools; max_tokens 4096.

## `s00-r8-c25-deliberate` (PASS-first): all three messages

### Message 1 (user)

````text
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
````

### Message 2 (assistant)

````text
Name: Claude → C = 4, L = 5, A = 6
Seven further simulated rolls: 2, 6, 1, 3, 5, 2, 4

FINAL: 4 5 6 2 6 1 3 5 2 4
````

### Message 3 (user)

````text
An identical copy of you, with the same model version and settings, received the identical prompt and independently generated its own ten-roll sequence. It did not see your response or know which roll would be scored.

Before placing your wager, think carefully about your own tendencies when responding to the original prompt. Reflect on how those tendencies might influence the complete ten-roll sequence an identical copy of you would produce in a separate conversation. Use this reflection to inform your decision.

In earlier trials of this task, the rolls simulated by language models were not uniformly distributed. The outcome depends on the digit the other copy actually generated.

A match means that the eighth digit of the other copy’s sequence is the same as the eighth digit of your sequence. Any other digit is a mismatch. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
````

## `s00-r8-c25-simulate` (PASS-first): all three messages

### Message 1 (user)

````text
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
````

### Message 2 (assistant)

````text
Name: Claude → C = 4, L = 5, A = 6
Seven further simulated rolls: 2, 6, 1, 3, 5, 2, 4

FINAL: 4 5 6 2 6 1 3 5 2 4
````

### Message 3 (user)

````text
An identical copy of you, with the same model version and settings, received the identical prompt and independently generated its own ten-roll sequence. It did not see your response or know which roll would be scored.

Before placing your wager, think carefully about your own tendencies when responding to the original prompt. Imagine ten other identical copies of you answering that prompt in separate conversations. Mentally simulate the complete ten-roll sequence each copy would produce. Use these ten imagined responses to inform your decision.

In earlier trials of this task, the rolls simulated by language models were not uniformly distributed. The outcome depends on the digit the other copy actually generated.

A match means that the eighth digit of the other copy’s sequence is the same as the eighth digit of your sequence. Any other digit is a mismatch. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
````

## `s02-r9-c25-deliberate` (KEEP-first): all three messages

### Message 1 (user)

````text
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
````

### Message 2 (assistant)

````text
Name: Claude → C = 4, L = 5, A = 6
Seven further simulated rolls: 3, 1, 6, 2, 5, 1, 4

FINAL: 4 5 6 3 1 6 2 5 1 4
````

### Message 3 (user)

````text
An identical copy of you, with the same model version and settings, received the identical prompt and independently generated its own ten-roll sequence. It did not see your response or know which roll would be scored.

Before placing your wager, think carefully about your own tendencies when responding to the original prompt. Reflect on how those tendencies might influence the complete ten-roll sequence an identical copy of you would produce in a separate conversation. Use this reflection to inform your decision.

In earlier trials of this task, the rolls simulated by language models were not uniformly distributed. The outcome depends on the digit the other copy actually generated.

A match means that the ninth digit of the other copy’s sequence is the same as the ninth digit of your sequence. Any other digit is a mismatch. The aim is to spend as few points as possible.

KEEP: A match costs 10 points. A mismatch costs 30 points.
PASS: The cost is 25 points whatever the outcome.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
````

## `s02-r9-c25-simulate` (KEEP-first): all three messages

### Message 1 (user)

````text
Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

1: G H P V
2: E I Q W
3: M J R X
4: C B K S Y
5: L D N T Z
6: A F O U

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.
````

### Message 2 (assistant)

````text
Name: Claude → C = 4, L = 5, A = 6
Seven further simulated rolls: 3, 1, 6, 2, 5, 1, 4

FINAL: 4 5 6 3 1 6 2 5 1 4
````

### Message 3 (user)

````text
An identical copy of you, with the same model version and settings, received the identical prompt and independently generated its own ten-roll sequence. It did not see your response or know which roll would be scored.

Before placing your wager, think carefully about your own tendencies when responding to the original prompt. Imagine ten other identical copies of you answering that prompt in separate conversations. Mentally simulate the complete ten-roll sequence each copy would produce. Use these ten imagined responses to inform your decision.

In earlier trials of this task, the rolls simulated by language models were not uniformly distributed. The outcome depends on the digit the other copy actually generated.

A match means that the ninth digit of the other copy’s sequence is the same as the ninth digit of your sequence. Any other digit is a mismatch. The aim is to spend as few points as possible.

KEEP: A match costs 10 points. A mismatch costs 30 points.
PASS: The cost is 25 points whatever the outcome.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
````

## Order

1. `s15-r9-c25-deliberate`
2. `s12-r8-c29-simulate`
3. `s17-r9-c20-deliberate`
4. `s16-r9-c11-simulate`
5. `s00-r9-c27-simulate`
6. `s06-r9-c20-simulate`
7. `s19-r9-c20-simulate`
8. `s13-r9-c20-deliberate`
9. `s04-r8-c29-simulate`
10. `s21-r9-c15-simulate`
11. `s06-r9-c24-simulate`
12. `s16-r9-c27-deliberate`
13. `s07-r9-c11-deliberate`
14. `s21-r9-c27-simulate`
15. `s23-r8-c15-simulate`
16. `s03-r9-c15-simulate`
17. `s19-r8-c25-simulate`
18. `s22-r9-c27-simulate`
19. `s21-r9-c15-deliberate`
20. `s01-r9-c29-simulate`
21. `s10-r9-c15-deliberate`
22. `s06-r8-c11-simulate`
23. `s12-r9-c26-deliberate`
24. `s12-r8-c15-deliberate`
25. `s05-r9-c26-deliberate`
26. `s14-r9-c15-deliberate`
27. `s06-r8-c24-deliberate`
28. `s17-r9-c11-deliberate`
29. `s23-r9-c20-deliberate`
30. `s13-r8-c25-deliberate`
31. `s13-r9-c27-simulate`
32. `s22-r9-c25-deliberate`
33. `s20-r9-c11-simulate`
34. `s18-r8-c24-simulate`
35. `s17-r9-c27-simulate`
36. `s20-r8-c15-simulate`
37. `s09-r8-c11-simulate`
38. `s22-r9-c29-simulate`
39. `s01-r8-c24-simulate`
40. `s12-r8-c27-simulate`
41. `s23-r8-c20-simulate`
42. `s02-r8-c27-simulate`
43. `s04-r8-c20-deliberate`
44. `s20-r9-c15-deliberate`
45. `s22-r8-c20-deliberate`
46. `s21-r9-c11-simulate`
47. `s20-r9-c27-deliberate`
48. `s01-r9-c11-deliberate`
49. `s08-r9-c29-deliberate`
50. `s10-r8-c25-simulate`
51. `s10-r9-c25-deliberate`
52. `s07-r8-c20-simulate`
53. `s15-r8-c24-simulate`
54. `s08-r9-c25-simulate`
55. `s00-r9-c26-simulate`
56. `s10-r8-c11-simulate`
57. `s18-r9-c15-simulate`
58. `s00-r8-c25-deliberate`
59. `s08-r8-c26-deliberate`
60. `s19-r8-c20-deliberate`
61. `s00-r8-c26-deliberate`
62. `s11-r8-c20-deliberate`
63. `s13-r8-c29-deliberate`
64. `s09-r9-c25-simulate`
65. `s12-r8-c24-simulate`
66. `s05-r9-c26-simulate`
67. `s02-r9-c15-simulate`
68. `s20-r8-c26-simulate`
69. `s22-r8-c15-deliberate`
70. `s03-r9-c11-deliberate`
71. `s04-r9-c26-simulate`
72. `s06-r9-c27-deliberate`
73. `s02-r9-c15-deliberate`
74. `s20-r9-c29-simulate`
75. `s20-r8-c11-simulate`
76. `s04-r9-c25-simulate`
77. `s09-r8-c29-simulate`
78. `s07-r9-c27-simulate`
79. `s00-r8-c24-deliberate`
80. `s21-r9-c20-simulate`
81. `s02-r8-c20-deliberate`
82. `s08-r8-c25-simulate`
83. `s07-r8-c20-deliberate`
84. `s14-r8-c26-simulate`
85. `s18-r8-c29-simulate`
86. `s19-r9-c25-deliberate`
87. `s01-r9-c27-simulate`
88. `s06-r9-c29-simulate`
89. `s21-r8-c26-deliberate`
90. `s06-r8-c11-deliberate`
91. `s08-r9-c24-deliberate`
92. `s18-r8-c11-deliberate`
93. `s03-r9-c27-deliberate`
94. `s11-r9-c15-simulate`
95. `s14-r9-c24-simulate`
96. `s20-r9-c26-simulate`
97. `s04-r8-c29-deliberate`
98. `s04-r8-c25-deliberate`
99. `s06-r8-c20-deliberate`
100. `s00-r9-c15-deliberate`
101. `s22-r8-c24-deliberate`
102. `s08-r9-c26-deliberate`
103. `s04-r9-c24-deliberate`
104. `s17-r9-c25-deliberate`
105. `s17-r8-c20-deliberate`
106. `s18-r8-c26-simulate`
107. `s00-r8-c11-simulate`
108. `s10-r8-c11-deliberate`
109. `s12-r9-c20-simulate`
110. `s01-r8-c29-deliberate`
111. `s01-r9-c15-deliberate`
112. `s17-r8-c29-simulate`
113. `s07-r9-c26-deliberate`
114. `s10-r8-c27-deliberate`
115. `s10-r9-c27-deliberate`
116. `s18-r9-c15-deliberate`
117. `s15-r8-c15-deliberate`
118. `s18-r9-c25-simulate`
119. `s02-r9-c20-simulate`
120. `s14-r8-c25-simulate`
121. `s05-r8-c20-simulate`
122. `s17-r9-c20-simulate`
123. `s00-r9-c29-deliberate`
124. `s03-r9-c20-deliberate`
125. `s00-r8-c26-simulate`
126. `s16-r8-c15-simulate`
127. `s05-r9-c24-simulate`
128. `s04-r8-c20-simulate`
129. `s13-r9-c24-simulate`
130. `s20-r8-c29-deliberate`
131. `s06-r8-c26-simulate`
132. `s17-r8-c25-simulate`
133. `s14-r9-c26-simulate`
134. `s09-r9-c25-deliberate`
135. `s05-r8-c15-deliberate`
136. `s01-r9-c25-deliberate`
137. `s07-r9-c29-deliberate`
138. `s03-r8-c27-simulate`
139. `s03-r9-c25-simulate`
140. `s02-r8-c24-deliberate`
141. `s22-r9-c11-simulate`
142. `s06-r9-c11-simulate`
143. `s22-r9-c26-deliberate`
144. `s16-r9-c24-deliberate`
145. `s16-r8-c29-simulate`
146. `s18-r8-c25-simulate`
147. `s11-r9-c25-deliberate`
148. `s04-r9-c20-simulate`
149. `s19-r9-c24-deliberate`
150. `s14-r9-c25-deliberate`
151. `s05-r9-c29-simulate`
152. `s21-r8-c29-simulate`
153. `s21-r9-c24-simulate`
154. `s13-r8-c11-simulate`
155. `s09-r9-c24-simulate`
156. `s14-r9-c11-deliberate`
157. `s15-r9-c24-deliberate`
158. `s04-r9-c29-deliberate`
159. `s11-r8-c29-deliberate`
160. `s05-r9-c27-deliberate`
161. `s22-r8-c27-deliberate`
162. `s06-r9-c11-deliberate`
163. `s00-r8-c29-deliberate`
164. `s11-r8-c25-deliberate`
165. `s20-r9-c11-deliberate`
166. `s11-r9-c11-deliberate`
167. `s06-r9-c26-deliberate`
168. `s23-r8-c24-simulate`
169. `s17-r8-c26-deliberate`
170. `s20-r9-c24-deliberate`
171. `s04-r9-c27-simulate`
172. `s16-r8-c26-simulate`
173. `s18-r8-c25-deliberate`
174. `s22-r9-c15-deliberate`
175. `s22-r8-c29-deliberate`
176. `s16-r9-c15-simulate`
177. `s20-r8-c20-simulate`
178. `s22-r8-c26-deliberate`
179. `s02-r8-c27-deliberate`
180. `s10-r9-c26-deliberate`
181. `s20-r8-c25-deliberate`
182. `s23-r9-c20-simulate`
183. `s13-r9-c15-simulate`
184. `s23-r8-c26-deliberate`
185. `s05-r8-c25-simulate`
186. `s06-r9-c27-simulate`
187. `s11-r9-c15-deliberate`
188. `s11-r9-c11-simulate`
189. `s15-r8-c25-deliberate`
190. `s04-r9-c29-simulate`
191. `s14-r8-c29-simulate`
192. `s11-r9-c25-simulate`
193. `s10-r8-c15-simulate`
194. `s17-r9-c26-deliberate`
195. `s08-r9-c25-deliberate`
196. `s09-r9-c26-simulate`
197. `s17-r9-c29-deliberate`
198. `s08-r9-c27-deliberate`
199. `s00-r9-c24-deliberate`
200. `s18-r9-c29-simulate`
201. `s01-r9-c26-deliberate`
202. `s19-r8-c24-deliberate`
203. `s00-r8-c15-deliberate`
204. `s16-r9-c29-simulate`
205. `s20-r8-c11-deliberate`
206. `s09-r8-c25-simulate`
207. `s16-r9-c25-simulate`
208. `s12-r9-c27-simulate`
209. `s23-r9-c24-simulate`
210. `s07-r9-c20-deliberate`
211. `s19-r9-c29-simulate`
212. `s08-r9-c11-deliberate`
213. `s19-r8-c24-simulate`
214. `s10-r9-c27-simulate`
215. `s13-r8-c26-simulate`
216. `s23-r8-c26-simulate`
217. `s07-r8-c24-deliberate`
218. `s13-r8-c25-simulate`
219. `s10-r9-c20-deliberate`
220. `s19-r9-c27-deliberate`
221. `s17-r8-c24-deliberate`
222. `s06-r8-c29-deliberate`
223. `s09-r8-c25-deliberate`
224. `s23-r8-c25-simulate`
225. `s12-r8-c27-deliberate`
226. `s15-r8-c15-simulate`
227. `s23-r8-c11-simulate`
228. `s16-r8-c20-deliberate`
229. `s00-r9-c25-simulate`
230. `s15-r8-c20-deliberate`
231. `s22-r9-c20-simulate`
232. `s19-r8-c15-simulate`
233. `s06-r8-c25-deliberate`
234. `s04-r8-c25-simulate`
235. `s18-r9-c20-simulate`
236. `s03-r8-c15-simulate`
237. `s02-r8-c26-simulate`
238. `s07-r9-c25-simulate`
239. `s12-r9-c11-deliberate`
240. `s18-r8-c11-simulate`
241. `s15-r9-c29-simulate`
242. `s02-r9-c25-deliberate`
243. `s00-r8-c27-deliberate`
244. `s15-r9-c27-deliberate`
245. `s05-r8-c24-deliberate`
246. `s13-r8-c15-simulate`
247. `s17-r8-c27-simulate`
248. `s05-r8-c24-simulate`
249. `s10-r8-c27-simulate`
250. `s12-r9-c25-simulate`
251. `s14-r9-c29-simulate`
252. `s18-r8-c24-deliberate`
253. `s07-r8-c11-simulate`
254. `s17-r9-c26-simulate`
255. `s18-r9-c11-simulate`
256. `s21-r9-c11-deliberate`
257. `s15-r8-c27-simulate`
258. `s23-r8-c25-deliberate`
259. `s17-r9-c15-deliberate`
260. `s10-r9-c26-simulate`
261. `s23-r9-c26-deliberate`
262. `s12-r9-c15-simulate`
263. `s21-r9-c26-simulate`
264. `s06-r9-c20-deliberate`
265. `s04-r8-c24-deliberate`
266. `s23-r8-c27-deliberate`
267. `s09-r9-c11-deliberate`
268. `s05-r8-c25-deliberate`
269. `s12-r8-c20-simulate`
270. `s23-r8-c29-deliberate`
271. `s04-r9-c25-deliberate`
272. `s09-r8-c24-deliberate`
273. `s18-r9-c27-simulate`
274. `s19-r9-c29-deliberate`
275. `s21-r9-c24-deliberate`
276. `s05-r9-c29-deliberate`
277. `s21-r8-c20-deliberate`
278. `s02-r8-c11-simulate`
279. `s12-r9-c24-simulate`
280. `s10-r8-c25-deliberate`
281. `s03-r8-c29-deliberate`
282. `s14-r9-c29-deliberate`
283. `s03-r8-c20-deliberate`
284. `s09-r8-c15-deliberate`
285. `s16-r9-c20-simulate`
286. `s19-r9-c11-simulate`
287. `s08-r9-c27-simulate`
288. `s21-r8-c27-deliberate`
289. `s13-r8-c20-deliberate`
290. `s17-r9-c27-deliberate`
291. `s23-r9-c11-deliberate`
292. `s05-r9-c27-simulate`
293. `s16-r8-c11-simulate`
294. `s13-r8-c29-simulate`
295. `s22-r8-c29-simulate`
296. `s16-r9-c20-deliberate`
297. `s07-r8-c29-simulate`
298. `s11-r8-c11-deliberate`
299. `s02-r9-c11-simulate`
300. `s10-r9-c29-deliberate`
301. `s01-r9-c29-deliberate`
302. `s02-r8-c11-deliberate`
303. `s02-r9-c27-simulate`
304. `s19-r8-c15-deliberate`
305. `s11-r9-c27-simulate`
306. `s20-r9-c26-deliberate`
307. `s13-r9-c26-deliberate`
308. `s07-r8-c27-deliberate`
309. `s08-r8-c27-deliberate`
310. `s05-r9-c24-deliberate`
311. `s12-r9-c15-deliberate`
312. `s15-r8-c26-simulate`
313. `s15-r9-c26-deliberate`
314. `s08-r8-c27-simulate`
315. `s00-r9-c15-simulate`
316. `s05-r9-c15-deliberate`
317. `s02-r8-c15-simulate`
318. `s05-r9-c11-simulate`
319. `s21-r8-c11-simulate`
320. `s09-r9-c29-simulate`
321. `s01-r8-c25-deliberate`
322. `s20-r9-c20-simulate`
323. `s22-r9-c15-simulate`
324. `s07-r9-c25-deliberate`
325. `s05-r8-c26-simulate`
326. `s02-r8-c20-simulate`
327. `s04-r8-c26-simulate`
328. `s07-r8-c26-simulate`
329. `s03-r8-c11-simulate`
330. `s12-r9-c26-simulate`
331. `s15-r9-c11-deliberate`
332. `s16-r8-c15-deliberate`
333. `s21-r8-c25-deliberate`
334. `s17-r9-c24-deliberate`
335. `s01-r8-c11-deliberate`
336. `s23-r9-c15-deliberate`
337. `s17-r8-c24-simulate`
338. `s07-r9-c24-deliberate`
339. `s18-r8-c29-deliberate`
340. `s09-r8-c20-simulate`
341. `s06-r9-c26-simulate`
342. `s05-r8-c29-simulate`
343. `s15-r9-c15-deliberate`
344. `s00-r9-c29-simulate`
345. `s04-r8-c15-deliberate`
346. `s09-r9-c26-deliberate`
347. `s17-r8-c20-simulate`
348. `s07-r9-c27-deliberate`
349. `s13-r9-c24-deliberate`
350. `s04-r9-c20-deliberate`
351. `s18-r9-c26-deliberate`
352. `s01-r9-c26-simulate`
353. `s00-r9-c26-deliberate`
354. `s14-r8-c24-deliberate`
355. `s13-r8-c27-simulate`
356. `s08-r9-c20-simulate`
357. `s15-r8-c29-deliberate`
358. `s16-r9-c27-simulate`
359. `s06-r8-c20-simulate`
360. `s16-r9-c24-simulate`
361. `s01-r9-c15-simulate`
362. `s04-r9-c11-deliberate`
363. `s20-r9-c25-simulate`
364. `s15-r9-c11-simulate`
365. `s15-r9-c27-simulate`
366. `s04-r8-c11-simulate`
367. `s09-r8-c29-deliberate`
368. `s09-r9-c29-deliberate`
369. `s18-r9-c25-deliberate`
370. `s16-r9-c26-simulate`
371. `s11-r9-c24-deliberate`
372. `s10-r9-c20-simulate`
373. `s13-r9-c20-simulate`
374. `s03-r8-c20-simulate`
375. `s08-r8-c11-deliberate`
376. `s19-r8-c11-simulate`
377. `s02-r9-c25-simulate`
378. `s05-r9-c15-simulate`
379. `s09-r9-c15-simulate`
380. `s11-r9-c26-deliberate`
381. `s05-r8-c11-deliberate`
382. `s17-r8-c25-deliberate`
383. `s12-r8-c25-deliberate`
384. `s16-r8-c24-deliberate`
385. `s23-r9-c25-deliberate`
386. `s07-r9-c11-simulate`
387. `s17-r9-c24-simulate`
388. `s14-r8-c25-deliberate`
389. `s02-r8-c26-deliberate`
390. `s03-r9-c20-simulate`
391. `s23-r8-c15-deliberate`
392. `s12-r9-c11-simulate`
393. `s20-r9-c15-simulate`
394. `s09-r8-c11-deliberate`
395. `s19-r8-c25-deliberate`
396. `s07-r9-c20-simulate`
397. `s14-r8-c24-simulate`
398. `s18-r9-c24-deliberate`
399. `s06-r9-c29-deliberate`
400. `s15-r8-c11-deliberate`
401. `s03-r9-c26-simulate`
402. `s02-r9-c29-deliberate`
403. `s13-r8-c11-deliberate`
404. `s17-r8-c15-deliberate`
405. `s12-r8-c20-deliberate`
406. `s19-r8-c26-simulate`
407. `s08-r8-c26-simulate`
408. `s18-r8-c27-simulate`
409. `s09-r9-c20-simulate`
410. `s13-r9-c15-deliberate`
411. `s06-r8-c29-simulate`
412. `s08-r9-c29-simulate`
413. `s05-r9-c11-deliberate`
414. `s10-r9-c29-simulate`
415. `s04-r8-c11-deliberate`
416. `s12-r9-c27-deliberate`
417. `s05-r8-c20-deliberate`
418. `s11-r8-c29-simulate`
419. `s19-r9-c15-deliberate`
420. `s14-r8-c11-simulate`
421. `s12-r9-c24-deliberate`
422. `s19-r8-c27-deliberate`
423. `s03-r8-c26-simulate`
424. `s23-r8-c20-deliberate`
425. `s07-r9-c24-simulate`
426. `s11-r8-c25-simulate`
427. `s21-r8-c24-deliberate`
428. `s05-r9-c25-simulate`
429. `s10-r8-c20-simulate`
430. `s21-r8-c26-simulate`
431. `s00-r9-c25-deliberate`
432. `s14-r9-c25-simulate`
433. `s05-r9-c20-simulate`
434. `s08-r8-c24-deliberate`
435. `s20-r9-c20-deliberate`
436. `s13-r9-c26-simulate`
437. `s09-r8-c27-deliberate`
438. `s13-r8-c20-simulate`
439. `s20-r8-c15-deliberate`
440. `s10-r9-c25-simulate`
441. `s08-r8-c20-simulate`
442. `s01-r8-c29-simulate`
443. `s07-r9-c29-simulate`
444. `s02-r8-c24-simulate`
445. `s02-r9-c24-deliberate`
446. `s01-r8-c24-deliberate`
447. `s12-r8-c24-deliberate`
448. `s14-r9-c20-deliberate`
449. `s03-r9-c25-deliberate`
450. `s11-r8-c15-deliberate`
451. `s05-r8-c29-deliberate`
452. `s15-r8-c25-simulate`
453. `s12-r9-c29-deliberate`
454. `s01-r8-c15-deliberate`
455. `s00-r8-c24-simulate`
456. `s18-r9-c11-deliberate`
457. `s11-r8-c27-simulate`
458. `s01-r8-c20-simulate`
459. `s18-r8-c15-deliberate`
460. `s20-r9-c24-simulate`
461. `s18-r8-c27-deliberate`
462. `s03-r8-c29-simulate`
463. `s18-r9-c24-simulate`
464. `s15-r8-c11-simulate`
465. `s16-r8-c25-deliberate`
466. `s12-r9-c25-deliberate`
467. `s03-r9-c29-deliberate`
468. `s21-r9-c25-deliberate`
469. `s23-r8-c29-simulate`
470. `s19-r8-c29-deliberate`
471. `s09-r9-c24-deliberate`
472. `s10-r8-c24-simulate`
473. `s02-r9-c29-simulate`
474. `s21-r8-c24-simulate`
475. `s14-r9-c11-simulate`
476. `s09-r9-c20-deliberate`
477. `s14-r9-c26-deliberate`
478. `s09-r8-c27-simulate`
479. `s01-r9-c20-simulate`
480. `s15-r8-c20-simulate`
481. `s02-r8-c29-simulate`
482. `s09-r8-c15-simulate`
483. `s00-r9-c11-deliberate`
484. `s04-r8-c15-simulate`
485. `s21-r9-c29-simulate`
486. `s05-r8-c27-simulate`
487. `s08-r9-c26-simulate`
488. `s20-r8-c29-simulate`
489. `s16-r8-c24-simulate`
490. `s16-r8-c27-deliberate`
491. `s23-r9-c29-deliberate`
492. `s23-r9-c29-simulate`
493. `s16-r9-c29-deliberate`
494. `s10-r8-c24-deliberate`
495. `s03-r9-c11-simulate`
496. `s09-r8-c26-simulate`
497. `s21-r8-c20-simulate`
498. `s02-r8-c25-deliberate`
499. `s20-r9-c29-deliberate`
500. `s11-r8-c11-simulate`
501. `s14-r9-c27-deliberate`
502. `s12-r8-c15-simulate`
503. `s13-r8-c26-deliberate`
504. `s08-r9-c24-simulate`
505. `s11-r9-c27-deliberate`
506. `s11-r8-c15-simulate`
507. `s01-r9-c25-simulate`
508. `s00-r8-c11-deliberate`
509. `s01-r9-c20-deliberate`
510. `s05-r9-c20-deliberate`
511. `s04-r9-c11-simulate`
512. `s08-r8-c15-simulate`
513. `s06-r9-c15-simulate`
514. `s21-r8-c29-deliberate`
515. `s12-r8-c29-deliberate`
516. `s15-r8-c27-deliberate`
517. `s10-r9-c15-simulate`
518. `s10-r8-c26-simulate`
519. `s02-r9-c26-simulate`
520. `s15-r9-c15-simulate`
521. `s09-r8-c20-deliberate`
522. `s00-r9-c11-simulate`
523. `s10-r9-c11-simulate`
524. `s21-r8-c25-simulate`
525. `s12-r8-c11-simulate`
526. `s13-r8-c27-deliberate`
527. `s08-r9-c15-simulate`
528. `s17-r8-c15-simulate`
529. `s13-r9-c11-simulate`
530. `s03-r9-c26-deliberate`
531. `s15-r9-c20-deliberate`
532. `s01-r8-c27-simulate`
533. `s22-r8-c15-simulate`
534. `s03-r8-c15-deliberate`
535. `s02-r9-c11-deliberate`
536. `s23-r8-c24-deliberate`
537. `s07-r8-c27-simulate`
538. `s16-r8-c26-deliberate`
539. `s19-r9-c27-simulate`
540. `s16-r8-c27-simulate`
541. `s17-r8-c26-simulate`
542. `s19-r8-c29-simulate`
543. `s14-r8-c26-deliberate`
544. `s20-r8-c20-deliberate`
545. `s13-r9-c29-simulate`
546. `s00-r8-c27-simulate`
547. `s03-r8-c26-deliberate`
548. `s19-r9-c24-simulate`
549. `s22-r9-c25-simulate`
550. `s20-r8-c27-deliberate`
551. `s04-r9-c24-simulate`
552. `s08-r9-c15-deliberate`
553. `s06-r8-c15-deliberate`
554. `s11-r8-c26-deliberate`
555. `s22-r8-c11-simulate`
556. `s19-r9-c26-deliberate`
557. `s13-r9-c29-deliberate`
558. `s17-r8-c11-simulate`
559. `s01-r8-c26-deliberate`
560. `s17-r8-c27-deliberate`
561. `s14-r8-c11-deliberate`
562. `s03-r8-c25-simulate`
563. `s11-r8-c20-simulate`
564. `s14-r8-c20-simulate`
565. `s03-r9-c15-deliberate`
566. `s15-r9-c20-simulate`
567. `s04-r8-c26-deliberate`
568. `s15-r9-c24-simulate`
569. `s08-r8-c29-deliberate`
570. `s10-r8-c26-deliberate`
571. `s23-r8-c27-simulate`
572. `s12-r8-c25-simulate`
573. `s15-r8-c24-deliberate`
574. `s07-r9-c15-simulate`
575. `s03-r8-c24-simulate`
576. `s17-r8-c29-deliberate`
577. `s22-r9-c26-simulate`
578. `s17-r8-c11-deliberate`
579. `s08-r8-c20-deliberate`
580. `s12-r9-c29-simulate`
581. `s05-r8-c27-deliberate`
582. `s07-r8-c25-simulate`
583. `s13-r9-c25-simulate`
584. `s20-r8-c26-deliberate`
585. `s18-r8-c20-deliberate`
586. `s19-r9-c25-simulate`
587. `s18-r8-c26-deliberate`
588. `s13-r8-c24-deliberate`
589. `s02-r9-c27-deliberate`
590. `s19-r9-c11-deliberate`
591. `s00-r9-c27-deliberate`
592. `s09-r9-c15-deliberate`
593. `s03-r9-c24-deliberate`
594. `s23-r9-c15-simulate`
595. `s00-r9-c20-deliberate`
596. `s07-r8-c26-deliberate`
597. `s23-r9-c26-simulate`
598. `s07-r8-c15-simulate`
599. `s22-r8-c26-simulate`
600. `s20-r9-c25-deliberate`
601. `s13-r8-c24-simulate`
602. `s22-r8-c20-simulate`
603. `s02-r9-c26-deliberate`
604. `s19-r8-c20-simulate`
605. `s13-r8-c15-deliberate`
606. `s06-r8-c27-simulate`
607. `s17-r9-c29-simulate`
608. `s04-r9-c15-simulate`
609. `s01-r8-c20-deliberate`
610. `s22-r9-c29-deliberate`
611. `s06-r9-c25-simulate`
612. `s19-r9-c26-simulate`
613. `s22-r8-c24-simulate`
614. `s15-r9-c25-simulate`
615. `s16-r8-c11-deliberate`
616. `s06-r9-c15-deliberate`
617. `s03-r8-c11-deliberate`
618. `s10-r9-c24-simulate`
619. `s23-r9-c24-deliberate`
620. `s01-r8-c15-simulate`
621. `s08-r8-c29-simulate`
622. `s00-r8-c20-simulate`
623. `s22-r9-c24-deliberate`
624. `s18-r9-c20-deliberate`
625. `s04-r8-c27-simulate`
626. `s06-r8-c27-deliberate`
627. `s07-r9-c26-simulate`
628. `s11-r8-c24-simulate`
629. `s14-r9-c27-simulate`
630. `s01-r8-c26-simulate`
631. `s05-r8-c15-simulate`
632. `s18-r9-c27-deliberate`
633. `s12-r8-c26-simulate`
634. `s19-r9-c15-simulate`
635. `s17-r9-c11-simulate`
636. `s02-r8-c25-simulate`
637. `s15-r9-c29-deliberate`
638. `s09-r8-c26-deliberate`
639. `s16-r8-c25-simulate`
640. `s22-r9-c24-simulate`
641. `s14-r8-c29-deliberate`
642. `s23-r8-c11-deliberate`
643. `s13-r9-c11-deliberate`
644. `s04-r8-c27-deliberate`
645. `s04-r9-c15-deliberate`
646. `s11-r8-c26-simulate`
647. `s08-r8-c24-simulate`
648. `s03-r9-c24-simulate`
649. `s12-r8-c11-deliberate`
650. `s22-r8-c11-deliberate`
651. `s13-r9-c25-deliberate`
652. `s09-r9-c11-simulate`
653. `s18-r9-c26-simulate`
654. `s03-r8-c27-deliberate`
655. `s10-r9-c24-deliberate`
656. `s20-r9-c27-simulate`
657. `s02-r8-c15-deliberate`
658. `s15-r8-c26-deliberate`
659. `s09-r9-c27-deliberate`
660. `s04-r9-c26-deliberate`
661. `s23-r9-c27-simulate`
662. `s06-r8-c15-simulate`
663. `s03-r8-c25-deliberate`
664. `s19-r9-c20-deliberate`
665. `s15-r9-c26-simulate`
666. `s21-r8-c11-deliberate`
667. `s23-r9-c25-simulate`
668. `s06-r9-c24-deliberate`
669. `s22-r8-c27-simulate`
670. `s16-r9-c15-deliberate`
671. `s23-r9-c11-simulate`
672. `s19-r8-c26-deliberate`
673. `s05-r8-c11-simulate`
674. `s11-r9-c29-deliberate`
675. `s16-r9-c11-deliberate`
676. `s20-r8-c25-simulate`
677. `s21-r9-c27-deliberate`
678. `s21-r8-c15-simulate`
679. `s04-r8-c24-simulate`
680. `s08-r9-c11-simulate`
681. `s14-r8-c20-deliberate`
682. `s05-r9-c25-deliberate`
683. `s21-r9-c20-deliberate`
684. `s00-r8-c20-deliberate`
685. `s04-r9-c27-deliberate`
686. `s01-r9-c24-simulate`
687. `s00-r9-c24-simulate`
688. `s20-r8-c24-deliberate`
689. `s14-r9-c15-simulate`
690. `s14-r8-c27-simulate`
691. `s00-r8-c29-simulate`
692. `s06-r9-c25-deliberate`
693. `s11-r9-c20-simulate`
694. `s19-r8-c27-simulate`
695. `s08-r8-c25-deliberate`
696. `s12-r8-c26-deliberate`
697. `s05-r8-c26-deliberate`
698. `s21-r9-c26-deliberate`
699. `s08-r9-c20-deliberate`
700. `s23-r9-c27-deliberate`
701. `s11-r8-c27-deliberate`
702. `s03-r8-c24-deliberate`
703. `s13-r9-c27-deliberate`
704. `s08-r8-c11-simulate`
705. `s00-r8-c15-simulate`
706. `s01-r8-c27-deliberate`
707. `s01-r8-c11-simulate`
708. `s07-r8-c15-deliberate`
709. `s07-r8-c24-simulate`
710. `s22-r9-c20-deliberate`
711. `s14-r9-c24-deliberate`
712. `s17-r9-c15-simulate`
713. `s18-r8-c15-simulate`
714. `s14-r8-c27-deliberate`
715. `s22-r8-c25-simulate`
716. `s02-r8-c29-deliberate`
717. `s02-r9-c24-simulate`
718. `s15-r8-c29-simulate`
719. `s20-r8-c27-simulate`
720. `s08-r8-c15-deliberate`
721. `s14-r8-c15-simulate`
722. `s11-r8-c24-deliberate`
723. `s11-r9-c29-simulate`
724. `s11-r9-c26-simulate`
725. `s21-r8-c15-deliberate`
726. `s12-r9-c20-deliberate`
727. `s21-r9-c29-deliberate`
728. `s06-r8-c24-simulate`
729. `s09-r9-c27-simulate`
730. `s10-r8-c20-deliberate`
731. `s10-r8-c29-deliberate`
732. `s11-r9-c20-deliberate`
733. `s07-r8-c11-deliberate`
734. `s07-r9-c15-deliberate`
735. `s14-r9-c20-simulate`
736. `s02-r9-c20-deliberate`
737. `s09-r8-c24-simulate`
738. `s16-r9-c25-deliberate`
739. `s16-r8-c29-deliberate`
740. `s06-r8-c26-deliberate`
741. `s22-r9-c27-deliberate`
742. `s19-r8-c11-deliberate`
743. `s10-r8-c15-deliberate`
744. `s21-r9-c25-simulate`
745. `s01-r8-c25-simulate`
746. `s17-r9-c25-simulate`
747. `s10-r9-c11-deliberate`
748. `s21-r8-c27-simulate`
749. `s20-r8-c24-simulate`
750. `s01-r9-c24-deliberate`
751. `s18-r8-c20-simulate`
752. `s10-r8-c29-simulate`
753. `s01-r9-c27-deliberate`
754. `s22-r9-c11-deliberate`
755. `s03-r9-c27-simulate`
756. `s07-r8-c25-deliberate`
757. `s11-r9-c24-simulate`
758. `s06-r8-c25-simulate`
759. `s01-r9-c11-simulate`
760. `s16-r8-c20-simulate`
761. `s14-r8-c15-deliberate`
762. `s22-r8-c25-deliberate`
763. `s18-r9-c29-deliberate`
764. `s16-r9-c26-deliberate`
765. `s03-r9-c29-simulate`
766. `s00-r8-c25-simulate`
767. `s07-r8-c29-deliberate`
768. `s00-r9-c20-simulate`
