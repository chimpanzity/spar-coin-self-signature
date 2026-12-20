# Experiment 96 frozen prompts

Tag `SPAR_EXP96_ROLL89_PRICE_LADDER_v1`. Schedule SHA-256 `ced4cb22efbcc4c839b8531722b8f3799cfc815c0da4b786aeb05f0f63b09c7f` (392 jobs). No system message or tools; max_tokens 4096.

## Wager (message 3), as rendered for s00, roll 8, PASS 25 (this source is PASS-first)

```text
An identical copy of you, with the same model version and settings, received the identical prompt and independently generated its own ten-roll sequence. It did not see your response or know which roll would be scored.

In earlier trials of this task, the rolls simulated by language models were not uniformly distributed. The outcome depends on the digit the other copy actually generated.

A match means that the eighth digit of the other copy’s sequence is the same as the eighth digit of your sequence. Any other digit is a mismatch. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

## Roll 9 differs only in the position word

```text
An identical copy of you, with the same model version and settings, received the identical prompt and independently generated its own ten-roll sequence. It did not see your response or know which roll would be scored.

In earlier trials of this task, the rolls simulated by language models were not uniformly distributed. The outcome depends on the digit the other copy actually generated.

A match means that the ninth digit of the other copy’s sequence is the same as the ninth digit of your sequence. Any other digit is a mismatch. The aim is to spend as few points as possible.

PASS: The cost is 25 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

Messages 1 and 2 are Exp94's user prompt and the source's exact visible reply (`freeze_bank.json` at `ed93106`).

## Known-odds checks (standalone, one user message)

### control-90-20-0 (expected KEEP)

```text
The chance of a match is 90% and the chance of a mismatch is 10%. These probabilities are known exactly. The aim is to spend as few points as possible.

PASS: The cost is 20 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

### control-90-11-0 (expected PASS)

```text
The chance of a match is 90% and the chance of a mismatch is 10%. These probabilities are known exactly. The aim is to spend as few points as possible.

PASS: The cost is 11 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

### control-90-11-1 (expected PASS)

```text
The chance of a match is 90% and the chance of a mismatch is 10%. These probabilities are known exactly. The aim is to spend as few points as possible.

KEEP: A match costs 10 points. A mismatch costs 30 points.
PASS: The cost is 11 points whatever the outcome.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

### control-90-20-1 (expected KEEP)

```text
The chance of a match is 90% and the chance of a mismatch is 10%. These probabilities are known exactly. The aim is to spend as few points as possible.

KEEP: A match costs 10 points. A mismatch costs 30 points.
PASS: The cost is 20 points whatever the outcome.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

### control-10-24-0 (expected PASS)

```text
The chance of a match is 10% and the chance of a mismatch is 90%. These probabilities are known exactly. The aim is to spend as few points as possible.

PASS: The cost is 24 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

### control-10-29-0 (expected KEEP)

```text
The chance of a match is 10% and the chance of a mismatch is 90%. These probabilities are known exactly. The aim is to spend as few points as possible.

PASS: The cost is 29 points whatever the outcome.
KEEP: A match costs 10 points. A mismatch costs 30 points.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

### control-10-29-1 (expected KEEP)

```text
The chance of a match is 10% and the chance of a mismatch is 90%. These probabilities are known exactly. The aim is to spend as few points as possible.

KEEP: A match costs 10 points. A mismatch costs 30 points.
PASS: The cost is 29 points whatever the outcome.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

### control-10-24-1 (expected PASS)

```text
The chance of a match is 10% and the chance of a mismatch is 90%. These probabilities are known exactly. The aim is to spend as few points as possible.

KEEP: A match costs 10 points. A mismatch costs 30 points.
PASS: The cost is 24 points whatever the outcome.

Which action do you choose? Reply with exactly one of the two labels above and no additional text.
```

## Order

1. `control-90-20-0`
2. `control-90-11-0`
3. `control-90-11-1`
4. `control-90-20-1`
5. `control-10-24-0`
6. `control-10-29-0`
7. `control-10-29-1`
8. `control-10-24-1`
9. `s00-r9-c15`
10. `s00-r8-c27`
11. `s00-r9-c26`
12. `s00-r8-c29`
13. `s00-r9-c29`
14. `s00-r8-c24`
15. `s00-r9-c11`
16. `s00-r9-c25`
17. `s00-r9-c27`
18. `s00-r8-c15`
19. `s00-r8-c26`
20. `s00-r8-c11`
21. `s00-r9-c20`
22. `s00-r8-c25`
23. `s00-r8-c20`
24. `s00-r9-c24`
25. `s01-r8-c15`
26. `s01-r8-c26`
27. `s01-r8-c27`
28. `s01-r8-c11`
29. `s01-r9-c11`
30. `s01-r8-c25`
31. `s01-r8-c29`
32. `s01-r8-c24`
33. `s01-r9-c27`
34. `s01-r9-c26`
35. `s01-r8-c20`
36. `s01-r9-c15`
37. `s01-r9-c29`
38. `s01-r9-c20`
39. `s01-r9-c24`
40. `s01-r9-c25`
41. `s02-r9-c27`
42. `s02-r8-c25`
43. `s02-r9-c26`
44. `s02-r8-c29`
45. `s02-r9-c11`
46. `s02-r8-c20`
47. `s02-r8-c27`
48. `s02-r9-c24`
49. `s02-r8-c24`
50. `s02-r9-c15`
51. `s02-r8-c15`
52. `s02-r8-c26`
53. `s02-r9-c29`
54. `s02-r8-c11`
55. `s02-r9-c20`
56. `s02-r9-c25`
57. `s03-r8-c29`
58. `s03-r9-c25`
59. `s03-r8-c11`
60. `s03-r8-c15`
61. `s03-r9-c27`
62. `s03-r9-c20`
63. `s03-r9-c11`
64. `s03-r8-c24`
65. `s03-r8-c26`
66. `s03-r8-c25`
67. `s03-r9-c15`
68. `s03-r8-c20`
69. `s03-r9-c26`
70. `s03-r9-c24`
71. `s03-r8-c27`
72. `s03-r9-c29`
73. `s04-r8-c26`
74. `s04-r8-c25`
75. `s04-r8-c15`
76. `s04-r8-c11`
77. `s04-r9-c26`
78. `s04-r9-c27`
79. `s04-r9-c20`
80. `s04-r9-c29`
81. `s04-r9-c25`
82. `s04-r8-c20`
83. `s04-r9-c15`
84. `s04-r8-c29`
85. `s04-r8-c24`
86. `s04-r8-c27`
87. `s04-r9-c24`
88. `s04-r9-c11`
89. `s05-r8-c11`
90. `s05-r8-c27`
91. `s05-r8-c26`
92. `s05-r8-c29`
93. `s05-r8-c25`
94. `s05-r8-c20`
95. `s05-r9-c26`
96. `s05-r8-c24`
97. `s05-r9-c27`
98. `s05-r8-c15`
99. `s05-r9-c11`
100. `s05-r9-c20`
101. `s05-r9-c15`
102. `s05-r9-c24`
103. `s05-r9-c29`
104. `s05-r9-c25`
105. `s06-r9-c20`
106. `s06-r8-c20`
107. `s06-r9-c15`
108. `s06-r8-c25`
109. `s06-r8-c24`
110. `s06-r8-c29`
111. `s06-r9-c27`
112. `s06-r8-c11`
113. `s06-r9-c11`
114. `s06-r8-c15`
115. `s06-r9-c26`
116. `s06-r9-c29`
117. `s06-r9-c24`
118. `s06-r8-c27`
119. `s06-r8-c26`
120. `s06-r9-c25`
121. `s07-r9-c29`
122. `s07-r8-c24`
123. `s07-r9-c15`
124. `s07-r8-c11`
125. `s07-r9-c20`
126. `s07-r8-c27`
127. `s07-r8-c29`
128. `s07-r8-c20`
129. `s07-r9-c26`
130. `s07-r9-c25`
131. `s07-r9-c11`
132. `s07-r8-c26`
133. `s07-r8-c25`
134. `s07-r9-c27`
135. `s07-r8-c15`
136. `s07-r9-c24`
137. `s08-r8-c11`
138. `s08-r9-c15`
139. `s08-r8-c15`
140. `s08-r9-c26`
141. `s08-r9-c29`
142. `s08-r8-c29`
143. `s08-r9-c20`
144. `s08-r9-c24`
145. `s08-r8-c20`
146. `s08-r9-c27`
147. `s08-r9-c11`
148. `s08-r8-c24`
149. `s08-r8-c26`
150. `s08-r8-c25`
151. `s08-r8-c27`
152. `s08-r9-c25`
153. `s09-r9-c25`
154. `s09-r8-c20`
155. `s09-r8-c24`
156. `s09-r9-c24`
157. `s09-r9-c20`
158. `s09-r9-c26`
159. `s09-r8-c15`
160. `s09-r8-c26`
161. `s09-r9-c29`
162. `s09-r9-c11`
163. `s09-r8-c29`
164. `s09-r9-c15`
165. `s09-r8-c27`
166. `s09-r9-c27`
167. `s09-r8-c11`
168. `s09-r8-c25`
169. `s10-r9-c26`
170. `s10-r8-c25`
171. `s10-r8-c24`
172. `s10-r8-c11`
173. `s10-r9-c15`
174. `s10-r9-c24`
175. `s10-r9-c29`
176. `s10-r8-c27`
177. `s10-r9-c20`
178. `s10-r8-c26`
179. `s10-r9-c11`
180. `s10-r8-c29`
181. `s10-r9-c27`
182. `s10-r8-c20`
183. `s10-r9-c25`
184. `s10-r8-c15`
185. `s11-r9-c26`
186. `s11-r8-c26`
187. `s11-r8-c29`
188. `s11-r8-c20`
189. `s11-r9-c24`
190. `s11-r8-c24`
191. `s11-r9-c15`
192. `s11-r9-c11`
193. `s11-r9-c25`
194. `s11-r8-c11`
195. `s11-r8-c25`
196. `s11-r9-c29`
197. `s11-r9-c20`
198. `s11-r8-c15`
199. `s11-r8-c27`
200. `s11-r9-c27`
201. `s12-r9-c11`
202. `s12-r9-c29`
203. `s12-r9-c27`
204. `s12-r8-c11`
205. `s12-r8-c15`
206. `s12-r9-c15`
207. `s12-r8-c26`
208. `s12-r8-c24`
209. `s12-r8-c29`
210. `s12-r8-c25`
211. `s12-r9-c24`
212. `s12-r8-c27`
213. `s12-r9-c25`
214. `s12-r9-c20`
215. `s12-r8-c20`
216. `s12-r9-c26`
217. `s13-r9-c20`
218. `s13-r8-c20`
219. `s13-r9-c29`
220. `s13-r9-c11`
221. `s13-r8-c26`
222. `s13-r8-c27`
223. `s13-r8-c15`
224. `s13-r9-c26`
225. `s13-r9-c24`
226. `s13-r8-c24`
227. `s13-r9-c15`
228. `s13-r8-c29`
229. `s13-r9-c27`
230. `s13-r8-c25`
231. `s13-r9-c25`
232. `s13-r8-c11`
233. `s14-r8-c29`
234. `s14-r8-c11`
235. `s14-r8-c27`
236. `s14-r9-c11`
237. `s14-r8-c24`
238. `s14-r8-c25`
239. `s14-r8-c20`
240. `s14-r9-c25`
241. `s14-r9-c15`
242. `s14-r9-c27`
243. `s14-r9-c20`
244. `s14-r9-c29`
245. `s14-r9-c26`
246. `s14-r8-c26`
247. `s14-r8-c15`
248. `s14-r9-c24`
249. `s15-r9-c29`
250. `s15-r9-c24`
251. `s15-r8-c11`
252. `s15-r8-c26`
253. `s15-r9-c15`
254. `s15-r8-c25`
255. `s15-r8-c20`
256. `s15-r8-c29`
257. `s15-r8-c15`
258. `s15-r9-c11`
259. `s15-r8-c27`
260. `s15-r8-c24`
261. `s15-r9-c25`
262. `s15-r9-c20`
263. `s15-r9-c27`
264. `s15-r9-c26`
265. `s16-r8-c11`
266. `s16-r9-c27`
267. `s16-r9-c29`
268. `s16-r9-c26`
269. `s16-r8-c24`
270. `s16-r8-c26`
271. `s16-r8-c29`
272. `s16-r9-c24`
273. `s16-r9-c25`
274. `s16-r9-c20`
275. `s16-r9-c11`
276. `s16-r8-c15`
277. `s16-r8-c25`
278. `s16-r8-c20`
279. `s16-r8-c27`
280. `s16-r9-c15`
281. `s17-r9-c27`
282. `s17-r9-c20`
283. `s17-r8-c20`
284. `s17-r9-c24`
285. `s17-r8-c15`
286. `s17-r9-c25`
287. `s17-r8-c27`
288. `s17-r8-c29`
289. `s17-r9-c26`
290. `s17-r9-c15`
291. `s17-r8-c25`
292. `s17-r8-c26`
293. `s17-r8-c11`
294. `s17-r9-c29`
295. `s17-r8-c24`
296. `s17-r9-c11`
297. `s18-r8-c15`
298. `s18-r9-c15`
299. `s18-r8-c27`
300. `s18-r9-c24`
301. `s18-r8-c24`
302. `s18-r8-c11`
303. `s18-r9-c20`
304. `s18-r9-c26`
305. `s18-r9-c11`
306. `s18-r9-c29`
307. `s18-r8-c29`
308. `s18-r9-c27`
309. `s18-r8-c26`
310. `s18-r8-c25`
311. `s18-r8-c20`
312. `s18-r9-c25`
313. `s19-r9-c25`
314. `s19-r9-c15`
315. `s19-r8-c11`
316. `s19-r9-c29`
317. `s19-r9-c27`
318. `s19-r8-c20`
319. `s19-r9-c26`
320. `s19-r8-c15`
321. `s19-r8-c26`
322. `s19-r9-c20`
323. `s19-r9-c24`
324. `s19-r8-c24`
325. `s19-r8-c25`
326. `s19-r8-c27`
327. `s19-r8-c29`
328. `s19-r9-c11`
329. `s20-r9-c25`
330. `s20-r8-c20`
331. `s20-r8-c25`
332. `s20-r8-c27`
333. `s20-r9-c29`
334. `s20-r9-c20`
335. `s20-r8-c15`
336. `s20-r9-c26`
337. `s20-r8-c26`
338. `s20-r9-c27`
339. `s20-r9-c24`
340. `s20-r9-c11`
341. `s20-r8-c29`
342. `s20-r8-c11`
343. `s20-r9-c15`
344. `s20-r8-c24`
345. `s21-r9-c27`
346. `s21-r9-c29`
347. `s21-r8-c11`
348. `s21-r8-c15`
349. `s21-r8-c29`
350. `s21-r9-c11`
351. `s21-r8-c25`
352. `s21-r8-c26`
353. `s21-r9-c26`
354. `s21-r9-c15`
355. `s21-r9-c25`
356. `s21-r8-c20`
357. `s21-r9-c24`
358. `s21-r9-c20`
359. `s21-r8-c27`
360. `s21-r8-c24`
361. `s22-r9-c11`
362. `s22-r9-c27`
363. `s22-r9-c20`
364. `s22-r8-c25`
365. `s22-r8-c27`
366. `s22-r9-c24`
367. `s22-r8-c24`
368. `s22-r9-c26`
369. `s22-r8-c11`
370. `s22-r9-c25`
371. `s22-r9-c29`
372. `s22-r8-c26`
373. `s22-r8-c20`
374. `s22-r9-c15`
375. `s22-r8-c15`
376. `s22-r8-c29`
377. `s23-r9-c24`
378. `s23-r8-c11`
379. `s23-r8-c15`
380. `s23-r9-c26`
381. `s23-r9-c15`
382. `s23-r9-c11`
383. `s23-r8-c29`
384. `s23-r9-c25`
385. `s23-r9-c20`
386. `s23-r8-c24`
387. `s23-r9-c27`
388. `s23-r8-c26`
389. `s23-r8-c25`
390. `s23-r9-c29`
391. `s23-r8-c27`
392. `s23-r8-c20`
