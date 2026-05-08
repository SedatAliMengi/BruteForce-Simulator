# Brute Force Simulator

A real, working brute force password cracking simulator built with Python and Streamlit. Not a fake progress bar — it actually hashes every candidate and compares it to the target. Built for learning how brute force attacks and password hashing work.

![Python](https://img.shields.io/badge/Python-3.10+-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.45+-red) ![License](https://img.shields.io/badge/License-MIT-green)

---

## What it does

You enter a password. The app hashes it immediately using your chosen algorithm (MD5 or SHA-256) and stores that hash as the target. The brute force engine then generates every possible character combination and hashes each one, comparing it to the target hash until it finds a match.

This is exactly how real brute force attacks work — the attacker never reverses the hash, they just keep guessing until one guess produces the same hash.

---

## Features

- **Real brute force engine** — exhaustive search via `itertools.product`, not simulated
- **Real hashing** — MD5 and SHA-256 via Python's `hashlib`
- **Live dashboard** — hash rate, elapsed time, attempt count, coverage %, ETA
- **Auto charset detection** — detects which character sets your password uses and locks them in automatically
- **Keyspace heatmap** — visualizes where in the character space the engine currently is
- **Live attempt stream** — scrolling ticker and terminal log of attempts in real time
- **Threaded engine** — runs in a background thread so the UI never freezes
- **Speed sparkline** — rolling hash rate graph

---

## How to run

**1. Clone the repo**
```bash
git clone https://github.com/SedatAliMengi/BruteForce-Simulator.git
cd brute-force-simulator
```

**2. Install dependencies**
```bash
pip install streamlit
```

**3. Run**
```bash
streamlit run app.py
```

---

## Usage

1. Enter a target password in the sidebar (max 6 characters)
2. Choose an algorithm — MD5 or SHA-256
3. The app auto-detects which character sets your password uses and enables them
4. Hit **▶ START** to begin the attack
5. Watch the dashboard update live as the engine works through the search space

**Tip:** Short passwords with fewer character types crack much faster. Try `abc` vs `aB3!` to see the difference in search space size.

---

## Why some passwords take longer

The search space grows exponentially:

| Password | Charset | Combinations |
|----------|---------|-------------|
| `ab` | lowercase (26) | 702 |
| `abc` | lowercase (26) | 18,278 |
| `abcd` | lowercase (26) | 475,254 |
| `abc1` | lowercase + digits (36) | 1,727,604 |
| `abc1!` | + special (49) | ~282 million |
| `Abc1!z` | all charsets (75) | ~17 billion |

Each extra character multiplies the search space by the charset size. This is why password length matters far more than which hashing algorithm is used.

---

## Project structure

```
├── app.py          # Streamlit UI and live dashboard
├── backend.py      # Brute force engine and hashing logic
├── styles.py       # CSS theme and custom components
└── README.md
```

---

## Tech stack

- **Python 3.10+**
- **Streamlit** — UI and live fragment polling
- **hashlib** — MD5 and SHA-256 hashing
- **itertools** — combination generation
- **threading + queue** — non-blocking background engine

---

## Educational purpose

This project is for learning and demonstration only. It shows:

- How password hashing works (one-way, irreversible)
- Why brute force attacks are slow against long/complex passwords
- Why fast hash functions (MD5, SHA-256) are not suitable for password storage in production — real systems use slow functions like **bcrypt**, **scrypt**, or **Argon2** specifically to make brute forcing impractical

---

## License

MIT
