**whiteteachi** · Windows development & web apps

I build software for everyday use and study where it spends CPU time and memory.

My current project is **Cipher**, a Windows browser built with Rust, Win32 and WebView2. I’m working on how much memory a background tab can give back without making the next tab switch feel slow.

I compare builds using frame times and private working set across the entire process tree. A smaller number in Task Manager only counts if the next click still feels fast.

*Schrödinger’s intelligence* — every optimization is brilliant until the second benchmark.
