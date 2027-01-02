# whiteteachi

I build Windows tools and web apps. My favorite part is finding out why a small feature costs so much CPU time or memory, then working out how to keep the feature and lose the overhead.

### What I’m working on

**Browser performance**  
I’m building a browser in Rust and WebView2. I’m interested in what a tab should keep in memory when it’s out of sight, how quickly it can wake up, and what happens to the rest of the browser when a video starts playing.

**Tools for everyday use**  
I like turning the little things I do every day into small, fast tools. A good shortcut should work on the thing I’m looking at. A tab switch shouldn’t cost me what I just typed.

### How I measure a change

| Question | What I check |
| --- | --- |
| Where did the RAM go? | Private working set across the app and its child processes |
| Why did it feel slow? | Frame times, long frames and the delay between input and response |
| Was the trade worth it? | The same workload on both builds, including the first interaction after idle |

I’m especially interested in the cases where saving memory makes the next click slower. That’s usually where the interesting work starts.
