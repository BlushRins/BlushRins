<p>
<picture>
  <source media="(max-width: 640px) and (prefers-reduced-motion: reduce), (min-width: 768px) and (max-width: 940px) and (prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/BlushRins/BlushRins/main/assets/desk-mobile-still.webp">
  <source media="(max-width: 640px), (min-width: 768px) and (max-width: 940px)" srcset="https://raw.githubusercontent.com/BlushRins/BlushRins/main/assets/desk-mobile.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/BlushRins/BlushRins/main/assets/desk-still.webp">
  <img src="./assets/desk.webp" width="1000" alt="Hi, I’m Matthew Llenos. I go by BlushRins, and I’m an aspiring software developer.">
</picture>
</p>

<p align="center">
  <a href="mailto:matquerubyn@gmail.com"><img src="./assets/profile-card/email.svg" alt="Email Matthew" height="32"></a>
  <a href="https://www.instagram.com/44_matteo_mat/"><img src="./assets/profile-card/instagram.svg" alt="Instagram @44_matteo_mat" height="32"></a>
</p>

### What I’m building

<p>
  <a href="https://blushrins.github.io/lift-tracker/"><img src="./assets/projects/lift.png" width="50" align="left" alt=""><strong>Lift Tracker</strong></a> · <a href="https://github.com/BlushRins/lift-tracker">Source</a><br>
  An offline gym log that remembers my last set.
</p>

<p>
  <a href="https://github.com/BlushRins/Studyhub"><img src="./assets/projects/study.png" width="50" align="left" alt=""><strong>Study Hub</strong></a> · <a href="https://github.com/BlushRins/obsidian-study-vault">Study vault</a><br>
  A reader for my Obsidian notes and C examples.
</p>

<p>
  <a href="https://github.com/BlushRins/zero-scroll"><img src="./assets/projects/briefing.png" width="50" align="left" alt=""><strong>ZeroScroll</strong></a><br>
  A morning digest of my tasks and saved links.
</p>

### Languages I use

<p align="center">
  <kbd><a href="https://github.com/BlushRins/obsidian-study-vault/blob/HEAD/notes/linked-list-nodes.md"><img src="./assets/keycaps/c.svg" width="70" alt="C — Walk a linked list in C"></a> <a href="https://github.com/BlushRins/EmployeeProject_Llenos/blob/HEAD/src/version3/HourlyEmployee.java"><img src="./assets/keycaps/java.svg" width="70" alt="Java — Read the Java HourlyEmployee class"></a> <a href="https://github.com/BlushRins/BlushRins/blob/HEAD/tools/build.py"><img src="./assets/keycaps/python.svg" width="70" alt="Python — Read the profile SVG builder"></a></kbd>
  <kbd><a href="https://github.com/BlushRins/obsidian-study-vault/blob/HEAD/.githooks/pre-commit"><img src="./assets/keycaps/shell.svg" width="70" alt="Shell — Read the shell pre-commit hook"></a> <a href="https://www.php.net/manual/en/language.oop5.basic.php"><img src="./assets/keycaps/php.svg" width="70" alt="PHP — Explore PHP classes in the official manual"></a> <a href="https://github.com/BlushRins/Studyhub/blob/HEAD/components/note/NoteViewer.tsx"><img src="./assets/keycaps/typescript.svg" width="70" alt="TypeScript — Read the Study Hub Markdown reader in TypeScript"></a></kbd>
  <kbd><a href="https://github.com/BlushRins/millennium-command-center-site/blob/HEAD/index.html"><img src="./assets/keycaps/html.svg" width="70" alt="HTML — Read the command center HTML"></a> <a href="https://github.com/BlushRins/millennium-command-center-site/blob/HEAD/style.css"><img src="./assets/keycaps/css.svg" width="70" alt="CSS — Read the command center stylesheet"></a> <a href="https://github.com/BlushRins/lift-tracker/blob/HEAD/sw.js"><img src="./assets/keycaps/javascript.svg" width="70" alt="JavaScript — Read the Lift Tracker service worker in JavaScript"></a></kbd>
</p>

<details>
<summary>C notes · Pointers and a bit puzzle</summary>

#### Following a pointer

The loop starts at `head` and prints each value. The green arrows show where `next` points. The pink box follows `node` until it reaches `NULL`.

```c
const struct Node *node;
for (node = head;
     node != NULL;
     node = node->next) {
    printf("%d\n",
           node->value);
}
```

<img src="./assets/linked-list.svg" width="540" alt="Starting at head, follow next pointers through 12, 27, 44 and 58 to NULL.">

[Read the notes](https://github.com/BlushRins/obsidian-study-vault/blob/HEAD/notes/linked-list-nodes.md) · [Insert a node](https://github.com/BlushRins/obsidian-study-vault/blob/HEAD/notes/linked-list-insertion.md)

#### A set in one byte

A `1` means the number at that bit position belongs to the set. Starting with position 0 on the right, which numbers are in `0b00101100`?

<img src="./assets/workbench/bit-vector-byte.svg" width="540" alt="The eight bits are 0 0 1 0 1 1 0 0.">

<details>
<summary>Check your answer</summary>

`{2, 3, 5}`. The three ones are at positions 2, 3, and 5. [Read about bit-vector sets](https://github.com/BlushRins/Studyhub/blob/HEAD/content/Bit-Vector%20Sets.md#1-the-core-idea).

</details>
</details>

### GitHub activity

<p>
<picture>
  <source media="(max-width: 640px) and (prefers-reduced-motion: reduce), (min-width: 768px) and (max-width: 940px) and (prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/BlushRins/BlushRins/contribution-art/calendar-mobile.svg">
  <source media="(max-width: 640px), (min-width: 768px) and (max-width: 940px)" srcset="https://raw.githubusercontent.com/BlushRins/BlushRins/contribution-art/snake-mobile.svg">
  <source media="(prefers-reduced-motion: no-preference)" srcset="https://raw.githubusercontent.com/BlushRins/BlushRins/contribution-art/snake.svg">
  <img src="https://raw.githubusercontent.com/BlushRins/BlushRins/contribution-art/calendar.svg" width="1000" alt="Yearly contributions, active days, commits, and pull requests. The grid shows the last 16 weeks. Brighter pink squares mark busier days.">
</picture>
</p>
