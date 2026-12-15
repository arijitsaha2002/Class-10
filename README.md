# Class-10 study pages

Madhyamik (WBBSE, Class 10) revision pages in Bengali, hosted with GitHub Pages:
**https://arijitsaha2002.github.io/Class-10/**

Start at the home page (`index.html`). Every subject has four pages:

| Subject | Tree | Short Q&A (with answers) | 2–3 marks | Broad |
|---|---|---|---|---|
| বাংলা | [tree](bangla-tree.html) | [short](bangla-short.html) | [saq](bangla-saq.html) | [broad](bangla-broad.html) |
| English | [tree](english-tree.html) | [short](english-short.html) | [saq](english-saq.html) | [broad](english-broad.html) |
| গণিত | [tree](ganit-tree.html) | [short](ganit-short.html) | [saq](ganit-saq.html) | [broad](ganit-broad.html) |
| ভৌত বিজ্ঞান | [tree](bhouto-bigyan-tree.html) | [short](bhouto-bigyan-short.html) | [saq](bhouto-bigyan-saq.html) | [broad](bhouto-bigyan-broad.html) |
| জীবন বিজ্ঞান | [tree](jibon-bigyan-tree.html) | [short](jibon-bigyan-short.html) | [saq](jibon-bigyan-saq.html) | [broad](jibon-bigyan-broad.html) |
| ইতিহাস | [tree](itihas-tree.html) | [short](itihas-short.html) | [saq](itihas-saq.html) | [broad](itihas-broad.html) |
| ভূগোল | [tree](bhugol-tree.html) | [short](bhugol-short.html) | [saq](bhugol-saq.html) | [broad](bhugol-broad.html) |

- **Tree** — last-minute revision map; click a branch to hide/show it.
- **Short Q&A** — answers start hidden for practice (tap to reveal one, or a whole chapter).
- **2–3 marks / Broad** — questions only; tick the box when prepared (saved in the browser).
- Every page has a **“⤓ PDF সেভ করো”** button (print → *Save as PDF*); printed pages always show answers.

## Editing questions

Question pages and the home page are generated from `source/`:

```
source/qa/<subject>.txt      # @short / @saq / @broad sections, "## chapter", "question | answer"
python3 source/merge_dupes.py <subject>   # merge source/qa/add-<subject>.txt and check for repeats
python3 source/qa_build.py .              # rebuild the question pages
python3 source/home_build.py .            # rebuild index.html
```

Trees (`*-tree.html`) are edited directly in the `DATA` block near the bottom of each file.
